#!/usr/bin/env python3
"""Temporary lane tool: two concurrent corpus runs, with full failure output.

Run from a built work copy. Each iteration starts two checkers at once, like
the published parallel check, and prints the whole output of a failing one so
the trace tails from the temporary diagnostics survive. Delete this file with
the c125-ps1mac branch.

Usage: python3 c125-ps1mac-pair.py <work dir> <case folder> <count>
"""
import subprocess
import sys
import time
from pathlib import Path

work = Path(sys.argv[1])
folder = sys.argv[2]
count = int(sys.argv[3])

fails = 0
for i in range(1, count + 1):
    first = subprocess.Popen([sys.executable, "tools/check_cases.py", folder],
                             cwd=work, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True,
                             start_new_session=True)
    time.sleep(0.02)
    second = subprocess.Popen([sys.executable, "tools/check_cases.py", folder],
                              cwd=work, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, text=True,
                              start_new_session=True)
    outputs = [p.communicate(timeout=300)[0] for p in (first, second)]
    if first.returncode != 0 or second.returncode != 0:
        fails += 1
        print(f"=== iteration {i}: codes {first.returncode} and {second.returncode} ===")
        for output in outputs:
            if "[FAIL]" in output:
                print(output)
print(f"iterations {count}, failures {fails}")
sys.exit(0 if fails == 0 else 1)
