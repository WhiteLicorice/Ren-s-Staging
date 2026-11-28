"""Temporary diagnostics for the c125-ps1mac loop.

Adds two prints to the case runner in the runner's checked-out copy:
the controller's stderr, and the tail of each trace file, for a failing case.
Delete this file with the c125-ps1mac branch.
"""
import sys

path = sys.argv[1]
text = open(path, encoding="utf-8").read()

old = (
    '        if code != spec["exit"]:\n'
    '            problems.append(f"exit code: expected {spec[\'exit\']}, got {code}")\n'
)
new = old + (
    '        if problems and stderr.strip():\n'
    '            problems.append(f"diagnostic stderr: {stderr.strip()}")\n'
)
if old not in text:
    raise SystemExit("diagnostic patch point 1 not found")
text = text.replace(old, new, 1)

old2 = (
    '        return name, problems\n'
    '    finally:\n'
    '        shutil.rmtree(trace_dir, ignore_errors=True)\n'
)
new2 = (
    '        if problems:\n'
    '            for trace_path in sorted(trace_dir.glob("*.trace")):\n'
    '                problems.append(f"diagnostic trace {trace_path.name}:")\n'
    '                lines = trace_path.read_text(\n'
    '                    encoding="utf-8", errors="replace").splitlines()\n'
    '                for line in lines[-8:]:\n'
    '                    problems.append("  " + line)\n'
    '        return name, problems\n'
    '    finally:\n'
    '        shutil.rmtree(trace_dir, ignore_errors=True)\n'
)
if old2 not in text:
    raise SystemExit("diagnostic patch point 2 not found")
text = text.replace(old2, new2, 1)

open(path, "w", encoding="utf-8").write(text)
print("diagnostics added")
