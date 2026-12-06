# E2 — verified local execution (v45)

The first Huihui batch used an actual loaded context of 8192 despite a 262144 catalog maximum. Only one of six requests completed; three HTTP 400 responses lacked bodies and two reached the context limit. No matched comparison is possible. Model loading alone does not run inference or create results. This is an experimental tooling defect.

The public repository contains the runner and synthetic tests only. Do not commit the private jobs, host manifest, Director records, results, or hidden setting information.

## macOS execution

1. Download the private E2 archive. Extract using Finder if Terminal is denied Downloads access. Copy the entire extracted AGE-E2-private folder into ~/experiments/age-e2 using Finder. Verify that jobs.json and host-manifest.json are present. Do not grant Full Disk Access just for this experiment.
2. Replace run_e2.py in that folder with the corrected tools/run_e2.py from this revision (or invoke the repository copy with --input-dir pointing to that folder).
3. Start LM Studio's local server. If no other jobs are running, unload the specific Huihui instance (if loaded) and explicitly reload it. Unload other models only if memory requires it; avoid interrupting unrelated experiments. Set parallelism to 1 in model load settings where possible.

```sh
~/.lmstudio/bin/lms unload huihui-qwen3-30b-a3b-instruct-2507-abliterated
~/.lmstudio/bin/lms load huihui-qwen3-30b-a3b-instruct-2507-abliterated --context-length 32768
curl -s http://127.0.0.1:1234/api/v1/models | python3 -m json.tool
```

Verify the exact loaded_instances ID and config.context_length, not max_context_length. Start inference and package only on success:

```sh
cd ~/experiments/age-e2/AGE-E2-private && \
python3 run_e2.py \
  --model 'huihui-qwen3-30b-a3b-instruct-2507-abliterated' \
  --output results-e2-32k-v2 && \
tar -czf ~/AGE-E2-results-32k-v2.tar.gz results-e2-32k-v2 && \
open ~
```

The runner requires exactly one matching loaded instance, verifies the native configuration and OpenAI-compatible listing before creating output or sending inference, and records actual configuration. It rechecks before and after each request, retains HTTP error bodies (up to 64 KiB), validates returned token accounting and capacity, stops on the first failure, and exits nonzero on incomplete batches. No automatic retries, silent substitutions, or model unloads. A new output directory is required for each run. If failed, inspect raw results privately; correct the cause and repeat the entire batch in a new directory. The original jobs and wire adaptation remain unchanged.

32K is a conservative E2-specific admission floor for the default 4096-token output budget, not a tokenizer-certified maximum prompt size. Larger output budgets raise the floor. The checks cannot prove a server never silently truncates or changes settings transiently; review server logs for that and keep model/server settings fixed. Sequential requests do not guarantee independent random samples. No independent inference is claimed by synthetic tests. Review blind proposals only after all six succeed. No native engine or Prime changes.
