"""Temporary diagnostic: name the read result in the stray-byte fault.

Patches the reference controller in the runner's checked-out materials copy so
the next reproduction prints the return value and errno. Delete this file with
the c125-ps1mac branch.
"""
import sys

path = sys.argv[1]
text = open(path, encoding="utf-8").read()

old = (
    '                    put(diag, "ps1: worker \'%s\' ran while it was stopped",\n'
    '                        wl->workers[running].name);\n'
)
new = (
    '                    put(diag, "ps1: worker \'%s\' ran while it was stopped"\n'
    '                        " (read %ld errno %d)",\n'
    '                        wl->workers[running].name,\n'
    '                        (long)stray_read, stray_error);\n'
)
if old not in text:
    raise SystemExit("controller probe point not found")
text = text.replace(old, new, 1)
open(path, "w", encoding="utf-8").write(text)
print("controller probe added")
