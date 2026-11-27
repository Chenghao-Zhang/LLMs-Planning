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

No model experiments have run yet. Agent, model, and run configuration await team
coordination. These preparation and scoring scripts are not yet a complete model
runner.
