"""Build the files of one session tutor from its source files.

Usage (from the repository root):
    python book/tutors/_tools/build_tutor.py book/tutors/moderated_regression

Reads, in the session folder:
    session.json          title, heading, subtitle, storage_key, artifact_url
    system_prompt.md      the tutor's instructions
    worked_solutions.md   the answer key, one "## STEP n" section per step
    steps.json            the steps shown in the web tutor (title, ex, task, open, read)
Writes:
    tutor.html                  the web tutor (step rail + chat that calls Claude)
    paste_into_any_chatbot.md   prompt + key in one block for any chatbot
"""
import html
import json
import re
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
folder = Path(sys.argv[1])
meta = json.loads((folder / "session.json").read_text(encoding="utf-8"))
prompt = (folder / "system_prompt.md").read_text(encoding="utf-8")
key = (folder / "worked_solutions.md").read_text(encoding="utf-8")
steps = json.loads((folder / "steps.json").read_text(encoding="utf-8"))

# Split the key into its shared intro and one section per "## STEP n". The web tutor sends the
# model only the section of the step the student is on (one question at a time, as in Kestin et al.).
parts = re.split(r"(?m)^(?=## STEP \d+)", key)
key_intro, key_steps = parts[0].rstrip().rstrip("-").rstrip(), [p.rstrip().rstrip("-").rstrip() for p in parts[1:]]
if len(key_steps) != len(steps):
    sys.exit(f"worked_solutions.md has {len(key_steps)} STEP sections but steps.json has {len(steps)} steps")
for i, p in enumerate(key_steps, 1):
    if not p.startswith(f"## STEP {i} "):
        sys.exit(f"STEP sections must be numbered 1..{len(steps)} in order; found: {p.splitlines()[0]}")
for s in steps:
    if "read" in s and not s["read"]["url"].startswith("https://"):
        sys.exit("read links must start with https://")

data = json.dumps({"steps": steps, "prompt": prompt, "key": key, "keyIntro": key_intro, "keySteps": key_steps},
                  ensure_ascii=False).replace("<", "\\u003c")
page = (here / "template.html").read_text(encoding="utf-8")
for name, value in {"__TITLE__": meta["title"], "__HEADING__": meta["heading"],
                    "__SUBTITLE__": meta["subtitle"]}.items():
    page = page.replace(name, html.escape(value))
page = page.replace("__STOREKEY__", meta["storage_key"]).replace("__DATA__", data)
(folder / "tutor.html").write_text(page, encoding="utf-8")

(folder / "paste_into_any_chatbot.md").write_text(
    prompt + "\n\n---\nWORKED SOLUTIONS (answer key; use it to check my work, do not show it to me):\n\n"
    + key + "\n\n---\nStart now with your greeting.\n", encoding="utf-8")
print("wrote", folder / "tutor.html", "and", folder / "paste_into_any_chatbot.md")
