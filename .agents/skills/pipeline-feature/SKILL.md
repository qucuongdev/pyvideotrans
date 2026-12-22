---
name: pipeline-feature
description: >-
  Use this skill when adding or modifying core video, audio, or subtitle
  processing stages, task configuration fields, CLI flags, WebUI options,
  or main window GUI controls in pyVideoTrans.
---

# Implement a Core Pipeline or Cross-Entrypoint Feature

Use this checklist to keep features synchronized across `pyVideoTrans` v4.21's pipeline, config dataclasses, and 3 entrypoints.

## 1. Locate Pipeline Stage & Task Classes
- Check which stage(s) in `videotrans/task/` own the behavior:
  - `_stage_prepare.py`, `_stage_recogn.py`, `_stage_diariz.py`, `_stage_translate.py`, `_stage_dubbing.py`, `_stage_align.py`, `_stage_assemble.py`, `_stage_audio.py`, `_stage_subtitle.py`
  - `_base.py` (`BaseTask` flow flags: `should_recogn`, `should_trans`, `should_dubbing`, `should_hebing`, `should_separate`)
  - `_rate.py` (`SpeedRate` audio/video synchronization)
- Check affected task orchestrators: `trans_create.py`, `speech2text.py`, `dubbing.py`, `translate_srt.py`.

## 2. Update Typed Config & Defaults
- Add/update fields on the appropriate dataclass in `videotrans/task/taskcfg.py` (`TaskCfgBase`, `TaskCfgSTT`, `TaskCfgTTS`, `TaskCfgSTS`, `TaskCfgVTT`).
- Add matching default keys in `videotrans/configure/_default_params.py` and shared constants in `videotrans/configure/constants.py` if needed.
- Ensure defaults preserve backward compatibility when older config dicts/JSONs are loaded.

## 3. Propagate Across Entrypoints
- Locate exact lines for an existing or parallel field in one command using [trace_cfg_field.py](./scripts/trace_cfg_field.py) (never read `cli.py` or `webui.py` in full):
  `python .agents/skills/pipeline-feature/scripts/trace_cfg_field.py <similar_field>`
- Update only the needed entrypoints:
  - **Desktop GUI**: `videotrans/mainwin/` and `videotrans/winform/`
  - **CLI**: `cli.py` (argparse flags -> task config mapping)
  - **WebUI**: `webui.py` (Gradio inputs -> task config mapping)

## 4. Respect Threading & Qt Signal Boundaries
- Background workers run via queues in `videotrans/task/job.py`, `mult_video.py`, and `only_one.py`.
- Never mutate PySide6 widgets directly from worker threads; emit progress/status via `videotrans/configure/signal_hub.py` or `SignMsg`.

## 5. Validate Proportionally
- Run affected core tests and new feature tests:
  - `uv run --no-sync pytest tests/test_taskcfg.py tests/test_cli.py tests/test_<feature>.py`
- Lint all modified files:
  - `uv run --no-sync ruff check <modified_files>`
