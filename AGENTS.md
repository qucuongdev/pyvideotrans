# AGENTS.md — pyVideoTrans

## Project Overview
- **pyVideoTrans** (v4.21): Python `>=3.10, <3.11` video translation, ASR subtitle generation, AI dubbing, voice cloning, and FFmpeg audio/video assembly tool.
- **Package Manager**: Always use `uv` (never raw `pip` or activating manual venvs).
- **Entrypoints**:
  - `sp.py`: PySide6 Desktop GUI
  - `cli.py`: Headless CLI (`--task vtv|stt|sts|tts`)
  - `webui.py`: Gradio WebUI

## Essential Commands
- **Targeted Tests (preferred)**:
  `uv run --no-sync pytest tests/test_<target>.py`
- **Lint Changed Files**:
  `uv run --no-sync ruff check <path1> <path2>`
- **Run App / CLI / WebUI** (use `--no-sync` to avoid triggering full heavy/torch reinstall if using the `api` group):
  - `uv run --no-sync sp.py`
  - `uv run --no-sync cli.py --help`
  - `uv run --no-sync webui.py`

## Architecture & Directory Map (v4.21)
- `videotrans/task/`: Core 9-stage pipeline & orchestration
  - `_base.py` (`BaseTask`), `taskcfg.py` (`TaskCfgBase`, `TaskCfgSTT`, `TaskCfgTTS`, `TaskCfgSTS`, `TaskCfgVTT`, `InputFile`, `SignMsg`, `SrtItem`)
  - Task classes: `trans_create.py` (`TransCreate`), `speech2text.py` (`SpeechToText`), `dubbing.py` (`DubbingSrt`), `translate_srt.py` (`TranslateSrt`)
  - Stage modules: `_stage_prepare.py`, `_stage_recogn.py`, `_stage_diariz.py`, `_stage_translate.py`, `_stage_dubbing.py`, `_stage_align.py`, `_stage_assemble.py`, `_stage_audio.py`, `_stage_subtitle.py`
  - Speed/sync & queues: `_rate.py` (`SpeedRate`), `job.py`, `mult_video.py`, `only_one.py`
- `videotrans/recognition/`, `videotrans/translator/`, `videotrans/tts/`:
  - Provider plugins registered in `_constants.py` (`ID_NAME_DICT` + `ChannelProvider`), implemented in `_{name}.py`
- `videotrans/configure/`:
  - `config.py`, `constants.py` (model/voice lists), `_default_params.py`, `_app_cfg.py`, `_app_params.py`, `_app_settings.py`, `signal_hub.py`, `excepts.py`, `_i18n.py`
- `videotrans/ui/`, `videotrans/winform/`, `videotrans/mainwin/`:
  - PySide6 UI definitions, settings dialog controllers, and main window
- `videotrans/util/`, `videotrans/process/`, `videotrans/prompts/`:
  - Shared helpers, FFmpeg/subprocess wrappers, and LLM prompt templates
- `tests/`: `pytest` unit tests (~180+ files mirroring module/provider names)

## Token-Saving & Exploration Discipline
- **Do NOT search, list, or read unless explicitly requested**:
  - `uv.lock`, `videotrans/voicejson/`, `videotrans/language/`, `videotrans/webui_languages/`, `videotrans/styles/`
  - Vendored/heavy model dirs: `videotrans/mosstts/`, `videotrans/moss_transcribe_diarize/`, `videotrans/confuciustts/`, `videotrans/external/`, `f5-tts/`
  - Runtime/cache dirs: `models/`, `tmp/`, `output/`, `logs/`
- **Targeted Reads Only**: Never read huge files (`webui.py`, `cli.py`, `docs/architecture.md`) in full. Search for exact symbols first and read only the needed line range.
- **Proportional Validation**: Run only the relevant `tests/test_*.py` file(s) after edits. Run broader suites only when modifying shared core (`taskcfg.py`, `_base.py`, `configure/`).
- **Cap Noisy Output**: Filter or tail verbose command logs (e.g., `| Select-Object -Last 80`) so terminal output does not flood context.
- **Local Scope**: Match existing codebase patterns; avoid drive-by refactors of unrelated files.

## Coding Hygiene
- **Reuse before creating**: Always search `videotrans/util/`, `videotrans/configure/constants.py`, `videotrans/configure/excepts.py`, `videotrans/configure/_default_params.py`, and base classes (`BaseTTS`, `BaseTask`, etc.) before defining a new helper, constant, exception, or UI component.
- **No noisy comments**: Do not add comments that merely restate obvious code; only comment non-obvious *why* (edge cases, workarounds, invariants). Never leave commented-out dead code behind.
- **No duplicate logic**: Extract or reuse shared helpers rather than copy-pasting blocks across providers or UI forms.

## Workflow & Collaboration Guardrails
- **Plan before large edits**: For tasks touching 3+ files, adding dependencies, or changing architecture/packaging, present a brief plan (files to touch + verification) and wait for confirmation before editing.
- **Verify external APIs**: Before using a newly added or unfamiliar library/SDK, inspect its installed version, signatures, or current docs instead of guessing parameters.
- **Protect environment & bandwidth**: Never run full `uv sync` or install heavy dependencies (e.g. CUDA PyTorch) without asking first.
- **Git hygiene**: Keep `main` clean for `upstream` sync; develop on `custom` or `feat/<name>` branches and suggest committing after each verified milestone.
- **Verify before claiming done**: Run targeted `pytest` and `ruff check` on changed files before reporting completion (or explicitly state if verification could not run due to missing `.venv`).

## On-Demand Reference Docs (Do Not Preload)
- `docs/architecture.md` — Detailed 9-stage design (written ~v4.13; note v4.21 split stages into `videotrans/task/_stage_*.py` and moved constants to `videotrans/configure/constants.py`).
- `docs/dev_extend_en.md` — Step-by-step guide for adding ASR / Translator / TTS channels.
- `docs/cli.md` & `docs/webui.md` — Parameter references for CLI and WebUI.
