"""Build the files of one session tutor from its source files.

Usage (from the repository root):
    python book/tutors/_tools/build_tutor.py book/tutors/S08_moderated_reg

Reads, in the session folder:
    session.json          title, heading, subtitle, storage_key, artifact_url
    system_prompt.md      the tutor's instructions
    worked_solutions.md   the answer key, one "## STEP n" section per step
    steps.json            the steps shown in the web tutor (title, ex, task, open)
Writes:
    tutor.html                  the web tutor (step rail + chat that calls Claude)
    paste_into_any_chatbot.md   prompt + key in one block for any chatbot
"""
import html
import json
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
folder = Path(sys.argv[1])
meta = json.loads((folder / "session.json").read_text(encoding="utf-8"))
prompt = (folder / "system_prompt.md").read_text(encoding="utf-8")
key = (folder / "worked_solutions.md").read_text(encoding="utf-8")
steps = json.loads((folder / "steps.json").read_text(encoding="utf-8"))

data = json.dumps({"steps": steps, "prompt": prompt, "key": key}, ensure_ascii=False).replace("<", "\\u003c")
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
