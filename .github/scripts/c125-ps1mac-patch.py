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

old3 = (
    '    except subprocess.TimeoutExpired:\n'
    '        timed_out = True\n'
    '        kill_tree(process)\n'
)
new3 = (
    '    except subprocess.TimeoutExpired:\n'
    '        timed_out = True\n'
    '        try:\n'
    '            probe = subprocess.run(["sample", str(process.pid), "1"],\n'
    '                                   capture_output=True, text=True, timeout=30)\n'
    '            probe_out = probe.stdout + probe.stderr\n'
    '        except (OSError, subprocess.SubprocessError):\n'
    '            probe_out = "sample failed"\n'
    '        kill_tree(process)\n'
)
if old3 not in text:
    raise SystemExit("diagnostic patch point 3 not found")
text = text.replace(old3, new3, 1)

old4 = (
    '    if timed_out:\n'
    '        return stdout, stderr + (f"\\nTIMEOUT: the run took more than "\n'
    '                                 f"{TIMEOUT_SECONDS}s.\\n"), -1, survivors\n'
)
new4 = (
    '    if timed_out:\n'
    '        return stdout, stderr + probe_out + (\n'
    '            f"\\nTIMEOUT: the run took more than "\n'
    '            f"{TIMEOUT_SECONDS}s.\\n"), -1, survivors\n'
)
if old4 not in text:
    raise SystemExit("diagnostic patch point 4 not found")
text = text.replace(old4, new4, 1)

open(path, "w", encoding="utf-8").write(text)
print("diagnostics added")
