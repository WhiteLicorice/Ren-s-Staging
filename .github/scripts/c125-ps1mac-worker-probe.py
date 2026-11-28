"""Temporary diagnostic: log when each worker parks, resumes, and runs ticks.

Patches worker.c in the runner's checked-out materials copy. One line per
continue and one line per 25 ticks, so the timing cost is small. Delete this
file with the c125-ps1mac branch.
"""
import sys

path = sys.argv[1]
text = open(path, encoding="utf-8").read()

global_old = "void ps1_worker_main(const ps1_workload *wl, size_t index)\n"
global_new = (
    "static const char *probe_name = \"?\";\n"
    "\n"
    "static void probe_continue(int signo)\n"
    "{\n"
    "    (void)signo;\n"
    "    fprintf(stderr, \"probe: continued %s at %.6f\\n\", probe_name, ps1_now());\n"
    "}\n"
    "\n"
    "void ps1_worker_main(const ps1_workload *wl, size_t index)\n"
)
if global_old not in text:
    raise SystemExit("global point not found")
text = text.replace(global_old, global_new, 1)

signal_old = "    signal(SIGINT, SIG_DFL);\n"
signal_new = (
    "    probe_name = worker->name;\n"
    "    signal(SIGINT, SIG_DFL);\n"
    "    signal(SIGCONT, probe_continue);\n"
)
if signal_old not in text:
    raise SystemExit("signal point not found")
text = text.replace(signal_old, signal_new, 1)

park_old = (
    "    /* Park until the controller's first dispatch. */\n"
    "    raise(SIGSTOP);\n"
)
park_new = (
    "    /* Park until the controller's first dispatch. */\n"
    "    fprintf(stderr, \"probe: parking %s at %.6f\\n\", worker->name, ps1_now());\n"
    "    raise(SIGSTOP);\n"
    "    fprintf(stderr, \"probe: resumed %s at %.6f\\n\", worker->name, ps1_now());\n"
)
if park_old not in text:
    raise SystemExit("park point not found")
text = text.replace(park_old, park_new, 1)

tick_old = (
    "        checksum = ps1_tick(checksum);\n"
    "        done++;\n"
)
tick_new = (
    "        checksum = ps1_tick(checksum);\n"
    "        done++;\n"
    "        if (done % 25 == 0) {\n"
    "            fprintf(stderr, \"probe: tick %s %ld at %.6f\\n\",\n"
    "                    worker->name, done, ps1_now());\n"
    "        }\n"
)
if tick_old not in text:
    raise SystemExit("tick point not found")
text = text.replace(tick_old, tick_new, 1)

open(path, "w", encoding="utf-8").write(text)
print("worker probe added")
