"""Temporary diagnostic: log when each worker parks and when it resumes.

Patches worker.c in the runner's checked-out materials copy. Two lines per
worker, so the timing cost is small. Delete this file with the c125-ps1mac
branch.
"""
import sys

path = sys.argv[1]
text = open(path, encoding="utf-8").read()

old = (
    "    /* Park until the controller's first dispatch. */\n"
    "    raise(SIGSTOP);\n"
)
new = (
    "    /* Park until the controller's first dispatch. */\n"
    "    fprintf(stderr, \"probe: worker %s pid %d parking at %.6f\\n\",\n"
    "            worker->name, (int)getpid(), ps1_now());\n"
    "    raise(SIGSTOP);\n"
    "    fprintf(stderr, \"probe: worker %s pid %d resumed at %.6f\\n\",\n"
    "            worker->name, (int)getpid(), ps1_now());\n"
)
if old not in text:
    raise SystemExit("worker probe point not found")
text = text.replace(old, new, 1)
open(path, "w", encoding="utf-8").write(text)
print("worker probe added")
