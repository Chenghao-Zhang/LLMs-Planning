"""Score original-side saved plans using the upstream VAL validity criterion."""

import argparse
import json
from pathlib import Path
import subprocess
import tempfile


def extract_plan(response):
    """Match save_gpt3_response at the pinned LLMs-Planning revision."""
    return "\n".join(
        line.lower().strip()
        for line in response.split("\n")
        if line.startswith("(") and "()" not in line and "no actions" not in line
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--answers-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--validate", default="validate")
    args = parser.parse_args()
    results = []
    for record in json.loads(args.inputs.read_text()):
        answer = args.answers_dir / record["task_id"] / "plan.txt"
        reward = 0
        stdout = stderr = ""
        if answer.is_file():
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / "domain.pddl").write_text(record["domain"])
                (root / "problem.pddl").write_text(record["problem"])
                (root / "plan.pddl").write_text(extract_plan(answer.read_text()))
                result = subprocess.run(
                    [args.validate, "-v", str(root / "domain.pddl"),
                     str(root / "problem.pddl"), str(root / "plan.pddl")],
                    capture_output=True, text=True, timeout=90, check=False,
                )
                stdout, stderr = result.stdout, result.stderr
                reward = int("Plan valid" in stdout)
        results.append(dict(task_id=record["task_id"], reward=reward,
                            stdout=stdout, stderr=stderr))
    if not results:
        raise ValueError("Input cohort is empty")
    output = dict(n_tasks=len(results),
                  mean=sum(r["reward"] for r in results) / len(results), results=results)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2) + "\n")
    print(f"{len(results)} tasks, mean reward {output['mean']:.6f}")


if __name__ == "__main__":
    main()
