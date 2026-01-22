import os

HOME = os.path.expanduser("~")
ROOT = os.path.join(HOME, ".claude")
SKILLS = os.path.join(ROOT, "skills")
AGENTS = os.path.join(ROOT, "agents")

def create_dummy_data():
    os.makedirs(SKILLS, exist_ok=True)
    os.makedirs(AGENTS, exist_ok=True)

    # Skill 1
    with open(os.path.join(SKILLS, "python_expert.md"), "w", encoding="utf-8") as f:
        f.write("""---
name: Python Expert
description: Helps with Python coding # Important skill
version: 1.0
---
# Python Expert

This agent helps you write clean Python code.

## Capabilities
- Refactoring
- Debugging
""")

    # Skill 2
    with open(os.path.join(SKILLS, "git_helper.md"), "w", encoding="utf-8") as f:
        f.write("""---
name: Git Helper
description: "Handles git commands"
---
# Git Helper

Just a simple git assistant.
""")

    # Agent 1
    with open(os.path.join(AGENTS, "senior_dev.md"), "w", encoding="utf-8") as f:
        f.write("""---
name: Senior Dev
role: Architect
---
You are a senior developer.
""")

    print(f"Dummy data created at {ROOT}")

if __name__ == "__main__":
    create_dummy_data()