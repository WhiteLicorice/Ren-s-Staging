"""Temporary diagnostic: print the worker process state at the stray check.

Patches the reference controller in the runner's checked-out materials copy.
The state word comes from sysctl KERN_PROC_PID: 1 idle, 2 running, 3 sleeping,
4 stopped, 5 zombie. Delete this file with the c125-ps1mac branch.
"""
import sys

path = sys.argv[1]
text = open(path, encoding="utf-8").read()

include_old = "#include <unistd.h>\n"
include_new = "#include <unistd.h>\n#include <sys/sysctl.h>\n"
if include_old not in text:
    raise SystemExit("include point not found")
text = text.replace(include_old, include_new, 1)

helper_old = (
    "/*\n"
    " * Waits until a freshly forked worker has reached its birth stop. It runs at a\n"
)
helper_new = (
    "#pragma clang diagnostic push\n"
    "#pragma clang diagnostic ignored \"-Wdeprecated-declarations\"\n"
    "static int probe_state(pid_t pid)\n"
    "{\n"
    "    struct kinfo_proc info;\n"
    "    size_t len = sizeof info;\n"
    "    int mib[4];\n"
    "\n"
    "    mib[0] = CTL_KERN;\n"
    "    mib[1] = KERN_PROC;\n"
    "    mib[2] = KERN_PROC_PID;\n"
    "    mib[3] = (int)pid;\n"
    "    if (sysctl(mib, 4, &info, &len, NULL, 0) != 0 || len == 0) {\n"
    "        return -1;\n"
    "    }\n"
    "    return (int)info.kp_proc.p_stat;\n"
    "}\n"
    "#pragma clang diagnostic pop\n"
    "\n"
    "/*\n"
    " * Waits until a freshly forked worker has reached its birth stop. It runs at a\n"
)
if helper_old not in text:
    raise SystemExit("helper point not found")
text = text.replace(helper_old, helper_new, 1)

stray_old = (
    "                set_nonblock(children[running].tick_fd, 0);\n"
    "                if (stray_read != -1 ||\n"
)
stray_new = (
    "                set_nonblock(children[running].tick_fd, 0);\n"
    "                fprintf(stderr, \"probe: stray %s pid %d state %d read %ld \"\n"
    "                        \"errno %d at %.6f\\n\", wl->workers[running].name,\n"
    "                        (int)children[running].pid,\n"
    "                        probe_state(children[running].pid),\n"
    "                        (long)stray_read, stray_error, ps1_now());\n"
    "                if (stray_read != -1 ||\n"
)
if stray_old not in text:
    raise SystemExit("stray point not found")
text = text.replace(stray_old, stray_new, 1)

open(path, "w", encoding="utf-8").write(text)
print("controller state probe added")
