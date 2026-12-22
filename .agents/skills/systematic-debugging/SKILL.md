---
name: systematic-debugging
description: >-
  Use this skill when investigating bugs, regressions, pipeline failures,
  FFmpeg errors, threading/Qt issues, or flaky provider behavior in pyVideoTrans.
---

# Systematic Debugging for pyVideoTrans

Diagnose root causes before editing code so fixes succeed on the first pass without trial-and-error token burn.

## Phase 1: Isolate the Failing Layer
Identify exactly where the failure occurs in the request lifecycle:
1. **Entrypoint / Input**: `sp.py` / `videotrans/mainwin/`, `cli.py`, or `webui.py`
2. **Task Config**: `videotrans/task/taskcfg.py` or `videotrans/configure/_default_params.py`
3. **Pipeline Stage**: `videotrans/task/_stage_*.py`, `_base.py`, `_rate.py`, or `job.py` / `mult_video.py`
4. **Provider Plugin**: `videotrans/{recognition|translator|tts}/_{name}.py`
5. **Subprocess / FFmpeg**: `videotrans/util/` or `videotrans/process/`

## Phase 2: Gather Minimal Evidence & Reproduce
- Read the exact traceback, error message, and only the relevant function/line range in the failing file.
- If inspecting logs or verbose command output, cap output (e.g., last 80 lines).
- Check `tests/` for an existing test covering that module (`tests/test_<module>*.py`).
- Write or run a minimal failing `pytest` reproduction before touching production code:
  `uv run --no-sync pytest tests/test_<target>.py -k "<case>"`

## Phase 3: Apply Minimal Root-Cause Fix
- Fix the actual underlying cause (invalid assumptions, encoding/path handling on Windows, missing fallback, off-by-one timestamps, thread boundary violation).
- Avoid masking errors with broad `try/except` blocks or refactoring unrelated surrounding code.

## Phase 4: Verify
- Re-run the failing reproduction test plus directly related unit tests:
  `uv run --no-sync pytest tests/test_<target>.py`
- Run linter on modified files:
  `uv run --no-sync ruff check <modified_files>`
