from __future__ import annotations

import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

if __package__ in (None, ""):
    project_root = Path(__file__).resolve().parent.parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

    from harness.agents.dev_agent import dev_agent
else:
    from .agents.dev_agent import dev_agent


if __name__ == "__main__":
    results = dev_agent.run("what files are in the current directory?")
    print(results)