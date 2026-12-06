"""Host-only SP1 packet preparation; no inference transport is claimed."""
import hashlib
import json
import random
import sys
from pathlib import Path
from age_runtime.mythos import mythos, creative_exchange, semantic_primes


def blob(raw):
    return hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()


def replay_prefix(cfg, history, count):
    s = mythos.initial(cfg['profile'], cfg['checkpoint_seed'])
    for op in history[:count]:
        if isinstance(op, str):
            s = mythos.step(s, op)
        elif 'establish' in op:
            s = mythos.establish_step(s, op['establish'])
        elif 'narrative' in op:
            s = mythos.narrative_step(s, op['narrative'])
        elif 'proposal' in op:
            s = mythos.step(s, op['proposal']['action'], op['proposal'])
        else:
            raise ValueError('unsupported frozen history operation')
    mythos.verify(s)
    assert not s['ending'] and s['history'] == history[:count]
    return s


def main(case_file, history_file, out):
    cfg = json.loads(case_file.read_text())
    raw = history_file.read_bytes()
    assert blob(raw) == cfg['source_history_blob'], 'source history mismatch'
    history = json.loads(raw)
    out.mkdir(parents=True, exist_ok=True)
    schedule = [(i, arm) for i in range(len(cfg['cases'])) for arm in ('C','P')]
    random.Random(cfg['ordering_seed']).shuffle(schedule)
    receipts = []
    pairs = {}
    for i, arm in schedule:
        case = cfg['cases'][i]
        state = replay_prefix(cfg, history, case['history_prefix'])
        path = out / (case['id'] + '.checkpoint.json')
        path.write_text(json.dumps(state, ensure_ascii=False))
        baseline = [{'role':'system','content':cfg['common_system']}, {'role':'user','content':case['opening']}]
        address = {'seed': cfg['prime_seed'], 'family':'negotiation','ordinal':i} if arm == 'P' else None
        captured = []
        def capture(messages):
            captured.append(messages)
            return 'CAPTURE ONLY — no inference'
        before = path.read_bytes()
        receipt = creative_exchange.dispatch(path, baseline, capture, semantic_prime=address)
        assert path.read_bytes() == before, 'state changed during delivery'
        assert len(captured) == 1
        packet = captured[0]
        assert packet[0] == baseline[0] and packet[-1] == baseline[-1]
        if arm == 'C':
            assert packet == baseline and 'semantic_prime' not in receipt
        else:
            prime = receipt['semantic_prime']
            assert len(packet) == 3 and packet[1] == {'role':'system','content':semantic_primes.contribution(prime)}
            for text in semantic_primes.DECK['negotiation']:
                if text != prime['text']:
                    assert text not in json.dumps(packet)
        # Separate model-facing packets from the host-only receipt manifest.
        name = f'packet-{len(receipts)+1:02d}.json'
        (out / name).write_text(json.dumps(packet, ensure_ascii=False, indent=2) + '\n')
        record = {'packet':name,'case':case['id'],'arm':arm,'history_prefix':case['history_prefix'],
                  'checkpoint_digest':mythos.digest(state),'prompt_digest':receipt['prompt_digest'],
                  'offer_id':receipt['offer_id'],'prime':receipt.get('semantic_prime'),'transport':'capture_only'}
        receipts.append(record)
        pairs.setdefault(case['id'],{})[arm] = record
    for k, pair in pairs.items():
        assert pair['C']['checkpoint_digest'] == pair['P']['checkpoint_digest']
    (out / 'host-manifest.json').write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n')
    print('Verified pairs:', len(pairs), 'packets:', len(receipts), 'native state changes: 0')
    for case in cfg['cases']:
        print(case['id'], pairs[case['id']]['P']['prime']['text'])


if __name__ == '__main__':
    main(*(Path(a) for a in sys.argv[1:]))
