# Harbor parity preparation

These scripts prepare the released 110 Blocksworld Hard PDDL instances directly
from this repository, without importing the Harbor adapter. They reproduce the
zero-shot PDDL prompt in `per_instance_output_pddl`, with the same file-output
instruction used by Harbor. They do not reproduce multi-round LLM-Modulo feedback.

Prepare all instances, or the proposed 11-instance parity cohort:

```bash
python harbor_parity/prepare.py --split full --output-dir /tmp/blocksworld-inputs
python harbor_parity/prepare.py --split parity --output-dir /tmp/blocksworld-parity
```

The parity cohort is instances 1, 11, ..., 101. Build the upstream VAL validator
with a C++ compiler and make:

```bash
cd planner_tools/VAL
make clean
make -j2 validate CXXFLAGS="-O2 -std=c++11 -Iinclude -Isrc/Parser"
cd ../..
```

Score saved answers at `<answers-dir>/<task-id>/plan.txt`:

```bash
python harbor_parity/score.py --inputs /tmp/blocksworld-inputs/inputs.json \
  --answers-dir /path/to/answers --validate "$PWD/planner_tools/VAL/validate" \
  --output /path/to/results.json
```

Scoring preserves upstream backtick stripping and the `Plan valid` criterion.
Missing answers score zero. Validator invocation errors and timeouts propagate;
they must be investigated rather than reported as model failures. Raw validator
output is retained per task.

Exploratory model pilots have completed. Agent, model, and run configuration for
formal parity still await team coordination.

## Codex runner

`run_codex.py` executes one container per prepared prompt, without mounting the
source data or gold labels. It preserves raw output, Codex sessions, answer files,
and timeout/exit status. Use a fresh output directory per attempt. Review agent
errors and artifact-copy errors before scoring; a missing artifact caused by
infrastructure must not silently become a model failure.

Build the proposed pinned CLI environment (no API calls):

```bash
docker build --build-arg CODEX_VERSION=0.118.0 -t planning-parity-codex:0.118.0 harbor_parity
```

After team configuration is confirmed, provide `OPENAI_API_KEY` through the
process environment and optionally `OPENAI_BASE_URL`. Run with the agreed model,
reasoning effort, and search setting explicitly; for example:

```bash
python harbor_parity/run_codex.py --inputs /path/to/inputs.json \
  --output-dir /path/to/new-run --image planning-parity-codex:0.118.0 \
  --codex-version 0.118.0 --model "$PARITY_MODEL" \
  --reasoning-effort "$PARITY_REASONING_EFFORT" --web-search "$PARITY_WEB_SEARCH" \
  --answer-file plan.txt --timeout 1800
```

The runner follows Harbor 0.27.0's Codex command flags and uses 1 CPU / 2048 MiB
per task. Before paid paired runs, verify the effective installed tools, Node
version, environment, and model settings match the Harbor side. The prepared
image uses Harbor's Node 22 / nvm installation approach; those download versions
are not immutable and must be recorded at experiment time. The exploratory pilots below exercise the real model connection; they do not
establish formal parity.

Offline container controls passed for a produced answer, a missing answer, and a timeout using a stub CLI (no model requests). The stub also checked prompt preservation and that the input records were not mounted. This validates orchestration only, not the real model connection.

For custom endpoints the runner explicitly uses a custom Responses provider with `supports_websockets = false`. Supply the same native provider configuration to Harbor with `--ak config=/path/to/config.toml`. The built-in OpenAI provider enables WebSockets and may route differently through third-party services. A first gpt-6-luna Blocksworld pilot failed with a provider channel error over WebSocket; the HTTP retry completed and passed VAL. Preserve both attempts; neither constitutes full parity.

## Exploratory pilot results

With Codex 0.118.0, gpt-6-luna, low reasoning effort, disabled web search, and
HTTP Responses transport, instance 1 produced a plan file and passed upstream
VAL on both the original and Harbor sides (1/1 each). This one-task pilot
confirms basic execution, but is insufficient to establish formal parity or
reliability across the proposed 11-task cohort.

## Matched formal experiment environment

The current experiment uses `planning-parity-codex:0.118.0-matched`, built from
this directory with `CODEX_VERSION=0.118.0`. System dependency installation now
includes the same recommended packages as Harbor's Codex installer. The recorded
package inventory contains 753 packages and matches the observed Harbor setup;
Codex is 0.118.0, Node is 22.23.5, and Python is 3.12.16.

Use this same image on both sides. For Harbor, an experiment-only copy of each
task adds `docker_image = "planning-parity-codex:0.118.0-matched"` under
`[environment]`. No other task content is changed. Harbor detects the pinned
Codex version and skips installation. Record the local image ID and package
inventory with the run artifacts; rebuilding later may resolve newer dependencies.

The contributor authorized the current formal settings: `gpt-6-luna`, low
reasoning effort, disabled web search, a 1,800-second task timeout, and three runs
per side. This is not a claim of maintainer approval. The provider model alias's
underlying dated snapshot is unverified. Earlier pilots used a different original
image dependency set and are not included in formal run arrays.
