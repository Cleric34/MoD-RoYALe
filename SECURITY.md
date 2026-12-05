# Security Policy

- **Local-Only Inference:** All models (`ClashRoyaleAgent`, `CardClassifierCNN`, `UnitDetectorCNN`) run locally. Zero network calls to external AI APIs.
- **Safe Weight Loading:** Checkpoints are loaded with `weights_only=True`.
- **No Hardcoded Secrets:** Device connections use local `adb` / `scrcpy` subprocesses with list-based arguments.
