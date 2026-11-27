"""Prepare released Blocksworld Hard zero-shot PDDL prompts independently."""
import argparse
import ast
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, required=True)
    parser.add_argument('--split', choices=['full', 'parity'], default='parity')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1] / 'llm_planning_analysis'
    tree = ast.parse((root / 'back_prompting_parallel.py').read_text())
    function = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                    and n.name == 'per_instance_output_pddl')
    assignment = next(n for n in function.body if isinstance(n, ast.Assign)
                      and any(isinstance(t, ast.Name) and t.id == 'query' for t in n.targets))
    intro = ast.literal_eval(assignment.value)
    data = root / 'instances/blocksworld_hard'
    domain = (data / 'generated_domain.pddl').read_text()
    records = []
    for number in range(1, 111):
        if args.split == 'parity' and (number - 1) % 10:
            continue
        raw = (data / f'generated/instance-{number}.pddl').read_text()
        problem = '(define' + raw.split('(define')[1][:-1].strip() + '\n)'
        prompt = 'Save your answer to /app/plan.txt.\n\n' + intro
        prompt += '[DOMAIN]\n' + domain.strip() + '\n\n'
        prompt += '[QUERY PROBLEM]\n' + problem.strip() + '\n\n[PLAN]\n'
        records.append(dict(task_id=f'blocksworld-hard-{number:03d}', prompt=prompt,
                            domain=domain, problem=raw))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir/'inputs.json').write_text(json.dumps(records, indent=2)+'\n')
    print(f'Prepared {len(records)} original-side records')


if __name__ == '__main__':
    main()
