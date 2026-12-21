# Failure lab: permission denied (Session 7)

**Broke:** `chmod 000 sample.log`, then `beacon summary sample.log` as a normal user (uid 1000).
**Saw:** `ls -l` showed `----------`. beacon printed `cannot read sample.log: Permission denied` and exited 3. Python alone raised `PermissionError: [Errno 13]`.
**Refused by:** the kernel, at `open()` (file mode bits vs uid). Python surfaced it as `PermissionError` (an `OSError`); beacon's `except OSError` mapped it to exit code 3.
**Caveat:** root ignores these checks, so the test is skipped when run as root.
**Plan vs ours:** the plan says exit 2 for I/O errors; our scheme is 2 = bad arguments, 3 = file problem, so the test asserts 3.
