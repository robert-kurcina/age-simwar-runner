#!/usr/bin/env python3
"""Execute frozen private E2 jobs against local LM Studio; fail closed on preflight."""
import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parent
MIN_CONTEXT = 32768
DEFAULT_OUTPUT_TOKENS = 4096


def canon(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def digest(obj):
    return hashlib.sha256(canon(obj).encode()).hexdigest()


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def validate_base(base):
    u = urlsplit(base)
    if (u.scheme != 'http' or u.hostname not in ('127.0.0.1', 'localhost', '::1')
            or u.username or u.password or u.query or u.fragment or u.path.rstrip('/') != '/v1'):
        raise ValueError('use a loopback HTTP /v1 endpoint only')
    return base.rstrip('/')


def load_jobs(root):
    jobs = json.loads((root / 'jobs.json').read_text(encoding='utf-8'))
    manifest = json.loads((root / 'host-manifest.json').read_text(encoding='utf-8'))
    expected = {case[t]['id']: case[t]['digest'] for case in manifest['cases'] for t in ('A', 'B')}
    ids = [j['id'] for j in jobs]
    if len(jobs) != 6 or ids != manifest['order'] or len(expected) != 6 or len(set(ids)) != 6:
        raise ValueError('unexpected job count/order')
    for j in jobs:
        if (set(j) != {'id', 'messages'} or not re.fullmatch(r'[0-9a-f]{12}', j['id'])
                or digest(j['messages']) != expected[j['id']]):
            raise ValueError('packet integrity mismatch')
    return jobs


def wire_messages(messages):
    if [m['role'] for m in messages] != ['system', 'system', 'system', 'user']:
        raise ValueError('unexpected role structure')
    return [{'role': 'system', 'content': '\n\n'.join(m['content'] for m in messages[:-1])}, messages[-1]]


def get_json(opener, url, timeout):
    with opener.open(url, timeout=timeout) as response:
        return json.load(response)


def preflight(opener, base, model, max_tokens, timeout):
    """Check the actual loaded instance, not the catalog maximum or an operator note."""
    native = get_json(opener, base[:-3] + '/api/v1/models', min(timeout, 30))
    matches = [(m, i) for m in native['models'] if m.get('type') == 'llm'
               for i in m.get('loaded_instances', []) if i.get('id') == model]
    if len(matches) != 1:
        raise ValueError('expected exactly one loaded instance with the requested ID; load it explicitly')
    m, instance = matches[0]
    config = instance.get('config')
    context = config.get('context_length') if isinstance(config, dict) else None
    required = MIN_CONTEXT + max(0, max_tokens - DEFAULT_OUTPUT_TOKENS)
    if type(context) is not int or context < required:
        raise ValueError(f'loaded context {context!r} below required {required}; reload with lms load MODEL --context-length {required}')
    compatible = get_json(opener, base + '/models', min(timeout, 30))
    if model not in {x.get('id') for x in compatible['data']}:
        raise ValueError('loaded instance is not advertised by /v1/models')
    # TTL is deliberately excluded: it changes between otherwise identical checks.
    return {'id': model, 'key': m.get('key'), 'engine': instance.get('engine'),
            'quantization': m.get('quantization'), 'format': m.get('format'),
            'config': config, 'max_context_length': m.get('max_context_length'),
            'capabilities': m.get('capabilities')}


def validate_response(raw, model, context, max_tokens):
    if raw.get('model') != model:
        raise ValueError('response model differs from requested exact ID')
    choice = raw['choices'][0]
    content = choice['message'].get('content')
    finish = choice.get('finish_reason')
    if finish != 'stop' or not isinstance(content, str) or not content.strip():
        raise ValueError(f'incomplete or empty response (finish={finish})')
    if choice['message'].get('tool_calls'):
        raise ValueError('unexpected tool calls')
    usage = raw.get('usage', {})
    p, c, total = (usage.get(k) for k in ('prompt_tokens', 'completion_tokens', 'total_tokens'))
    if any(type(x) is not int or x <= 0 for x in (p, c, total)) or p + c != total:
        raise ValueError('missing or inconsistent token accounting')
    if total >= context or p + max_tokens > context or c > max_tokens:
        raise ValueError('token usage exceeds or exhausts configured capacity/output allowance')
    return content


def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')


def run(args):
    base = validate_base(args.base_url)
    if not (math.isfinite(args.temperature) and 0 <= args.temperature <= 2
            and args.max_tokens > 0 and math.isfinite(args.timeout) and args.timeout > 0):
        raise ValueError('invalid inference parameters')
    jobs = load_jobs(Path(args.input_dir))
    # Validate every packet before contacting the server.
    packets = [(j['id'], wire_messages(j['messages'])) for j in jobs]
    out = Path(args.output)
    if out.exists():
        raise ValueError('output directory already exists; choose a fresh path')
    opener = build_opener(ProxyHandler({}), NoRedirect())
    loaded = preflight(opener, base, args.model, args.max_tokens, args.timeout)
    context = loaded['config']['context_length']
    print(f'Preflight passed: {args.model}, context={context}, parallel={loaded["config"].get("parallel", "unknown")}', flush=True)
    if loaded['config'].get('parallel', 1) != 1:
        print('Note: requests are sequential; parallel=1 is recommended for memory efficiency.', flush=True)
    out.mkdir(parents=True, exist_ok=False)
    write_json(out / 'configuration.json', {'base_url': base, 'model': args.model,
        'temperature': args.temperature, 'max_tokens': args.max_tokens, 'seed': args.seed,
        'packet_adapter': 'join adjacent systems v1', 'context_note': args.context_note,
        'verified_loaded_instance': loaded, 'runner_version': 2})
    blind = []
    failed = False
    for job_id, messages in packets:
        payload = {'model': args.model, 'messages': messages, 'temperature': args.temperature,
                   'max_tokens': args.max_tokens, 'stream': False}
        if args.seed is not None:
            payload['seed'] = args.seed
        row = {'id': job_id, 'request': payload, 'wire_digest': digest(payload)}
        try:
            if preflight(opener, base, args.model, args.max_tokens, args.timeout) != loaded:
                raise ValueError('loaded model configuration changed before request')
            req = Request(base + '/chat/completions', data=canon(payload).encode(),
                          headers={'Content-Type': 'application/json'}, method='POST')
            with opener.open(req, timeout=args.timeout) as response:
                raw = json.load(response)
            row['response'] = raw
            content = validate_response(raw, args.model, context, args.max_tokens)
            if preflight(opener, base, args.model, args.max_tokens, args.timeout) != loaded:
                raise ValueError('loaded model configuration changed after request')
            row['status'] = 'completed'
            blind.append({'id': job_id, 'proposal': content, 'word_count': len(content.split())})
        except HTTPError as exc:
            row.update(status='failed', error=str(exc), http_status=exc.code,
                       http_error_body=exc.read(65536).decode('utf-8', errors='replace'))
            failed = True
        except Exception as exc:
            row.update(status='failed', error=str(exc))
            failed = True
        write_json(out / (job_id + '.json'), row)
        print(job_id, row['status'], flush=True)
        # Do not consume more inference on an invalid matched batch.
        if failed:
            break
    write_json(out / 'blind-proposals.json', blind)
    write_json(out / 'summary.json', {'completed': len(blind), 'expected': len(jobs),
                                    'complete': not failed and len(blind) == len(jobs)})
    print(f'{len(blind)}/{len(jobs)} complete', flush=True)
    return 0 if not failed and len(blind) == len(jobs) else 1


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--model', required=True)
    p.add_argument('--base-url', default='http://127.0.0.1:1234/v1')
    p.add_argument('--input-dir', default=ROOT, type=Path)
    p.add_argument('--output', required=True)
    p.add_argument('--temperature', type=float, default=0.7)
    p.add_argument('--max-tokens', type=int, default=DEFAULT_OUTPUT_TOKENS)
    p.add_argument('--seed', type=int, default=None)
    p.add_argument('--timeout', type=float, default=900)
    p.add_argument('--context-note', default='', help='optional supplemental note; actual configuration is recorded automatically')
    args = p.parse_args()
    try:
        return run(args)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f'Experiment not started or aborted: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
