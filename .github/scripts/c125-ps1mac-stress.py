#!/usr/bin/env python3
"""Temporary lane tool: run one case many times and keep failure evidence.

Runs ./run from a built work copy, exactly like the checker does, but prints the
controller's stderr, the trace tails, and a stack sample for a hang. Delete this
file with the c125-ps1mac branch.

Usage: python3 c125-ps1mac-stress.py <work dir> <case path> <count>
"""
import subprocess
import sys
import tempfile
from pathlib import Path

work = Path(sys.argv[1])
case = sys.argv[2]
count = int(sys.argv[3])

args = []
args_file = work / case.replace(".work", ".args")
if args_file.exists():
    args = [w for w in args_file.read_text().split("#", 1)[0].split() if w]

fails = 0
for i in range(1, count + 1):
    trace = Path(tempfile.mkdtemp(prefix="ps1-stress-"))
    cmd = ["./run", "--trace-dir", str(trace), case] + args
    process = subprocess.Popen(cmd, cwd=work, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, text=True,
                               start_new_session=True)
    try:
        stdout, stderr = process.communicate(timeout=30)
        code = process.returncode
    except subprocess.TimeoutExpired:
        try:
            probe = subprocess.run(["sample", str(process.pid), "1"],
                                   capture_output=True, text=True, timeout=30)
            sample = probe.stdout + probe.stderr
        except (OSError, subprocess.SubprocessError):
            sample = "sample failed"
        try:
            import os
            import signal
            os.killpg(os.getpgid(process.pid), signal.SIGKILL)
        except OSError:
            pass
        process.kill()
        stdout, stderr = process.communicate()
        code = -1
        print(f"iteration {i}: TIMEOUT")
        print(sample)
    if code != 0:
        fails += 1
        print(f"iteration {i}: exit {code} stderr '{stderr.strip()}'")
        for path in sorted(trace.glob("*.trace")):
            lines = path.read_text(errors="replace").splitlines()
            print(f"  {path.name}: " + " | ".join(lines[-6:]))
    if process.returncode == 0 and not stdout.strip():
        print(f"iteration {i}: exit 0 with no report")
        fails += 1

print(f"{count - fails}/{count} runs exited 0")
sys.exit(0 if fails == 0 else 1)
