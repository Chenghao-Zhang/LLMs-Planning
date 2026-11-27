"""Container entry point matching Harbor 0.27.0's basic Codex invocation."""

import json
import os
from pathlib import Path
import sys

home = Path("/installed-agent/codex-home")
home.mkdir(parents=True, exist_ok=True)
os.environ["CODEX_HOME"] = str(home)
os.environ["CODEX_API_KEY"] = ""
auth = home / "auth.json"
auth.write_text(json.dumps({"OPENAI_API_KEY": os.environ["OPENAI_API_KEY"]}))
auth.chmod(0o600)
base_url = os.environ.get("OPENAI_BASE_URL")
(home / "config.toml").write_text(
    "openai_base_url = " + json.dumps(base_url) + "\n" if base_url else ""
)
model, effort, search = sys.argv[1:]
os.execvp("codex", ["codex", "exec", "--dangerously-bypass-approvals-and-sandbox",
                    "--skip-git-repo-check", "--model", model, "--json",
                    "--enable", "unified_exec", "-c", f"model_reasoning_effort={effort}",
                    "-c", f"web_search={search}", "--",
                    Path("/instruction.md").read_text()])
