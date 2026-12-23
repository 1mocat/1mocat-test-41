# Setup Guide — cobol/ Python Re-implementation

This document covers required steps before any code changes are made.

## Mandatory Prerequisite — Remove Old Bundled Test Database

The file `data/app.db` is an obsolete SQLite database bundled during early
prototyping. It is no longer used and its presence breaks the Python
validation suite (`pytest tests/`) because the test runner tries to open it
as a fixture and exits with a fatal error.

**This step is gating — the Python re-implementation cannot be validated or
merged until this file is deleted.**

Procedure:
1. Remove the file from the working tree:
