---
name: add-channel
description: >-
  Use this skill when adding, registering, or updating a Speech-to-Text (ASR),
  Subtitle Translation, or Text-to-Speech (TTS) provider channel in pyVideoTrans.
---

# Add or Update a Provider Channel

Follow the `pyVideoTrans` modular channel pattern (`docs/dev_extend_en.md`, updated for v4.21 paths).

## 1. Identify Module & Channel Identifier
- Target directory:
  - ASR: `videotrans/recognition/`
  - Translation: `videotrans/translator/`
  - TTS: `videotrans/tts/`
- Pick a lowercase alphanumeric/underscore `{name}` starting with a letter (e.g., `newai`).

## 2. Register Constant & `ChannelProvider`
- Run [check_channel.py](./scripts/check_channel.py) to get the next available ID without reading the full `_constants.py`:
  `python .agents/skills/add-channel/scripts/check_channel.py --module <module> --list-next`
- Define `<NAME>_API = <next_int>` and register it in `ID_NAME_DICT[<NAME>_API] = ChannelProvider(name=..., key_name=..., win=..., imp="._<name>")` inside `videotrans/{module}/_constants.py`.
- For TTS (`videotrans/tts/_constants.py`), also update `SUPPORT_CLONE` (if voice cloning is supported) and `SHOW_MODEL_LIST` (if selectable in UI).
- Set `key_name` to the primary credential/URL required before execution (or omit/empty if zero-config local).

## 3. Implement Provider Class
- Create or update `videotrans/{module}/_{name}.py` inheriting the module's base class (check `_base.py` in that module folder and 1–2 recent providers for exact method signatures and retry/error patterns).
- For heavy local models (e.g., TTS engines), initialize the model once per `_exec()` or persistent worker—never per subtitle line inside `_item_task()`.
- Redact any secrets in logs and raise existing exceptions from `videotrans/configure/excepts.py`.

## 4. Defaults, Models, and Voice Roles
- Add default parameter keys to `videotrans/configure/_default_params.py`.
- Add model lists to `videotrans/configure/constants.py` (e.g., `<NAME>_MODELS`).
- For TTS channels with voice presets, register voices in `videotrans/configure/constants.py` or `videotrans/voicejson/{name}.json` (do not read unrelated `voicejson/*.json` files).

## 5. Wire UI / Forms / Entrypoints (If Configurable)
- Settings UI & controller (only if credentials/options are user-editable):
  - `videotrans/ui/{name}.py`
  - `videotrans/winform/{name}.py`
  - Register menu entry in `videotrans/ui/menu_list.py`
- Verify CLI (`cli.py`) and WebUI (`webui.py`) support if the channel should be exposed headlessly.

## 6. Validate
- Verify all wiring points in one pass:
  `python .agents/skills/add-channel/scripts/check_channel.py --module <module> --name <name>`
- Add focused unit tests in `tests/test_{name}_*.py` mocking external network/API calls.
- Run:
  - `uv run --no-sync pytest tests/test_{name}_*.py`
  - `uv run --no-sync ruff check videotrans/{module}/_{name}.py videotrans/{module}/_constants.py`
