# Security Policy

- **Local-Only Inference:** All neural network inference and training run locally on-device. No external AI APIs or cloud LLM calls are made.
- **No Secrets:** No API keys or credentials are required or stored in this repository.
- **Safe Subprocess Calls:** `adb` / `scrcpy` calls use list-based `subprocess` invocations without shell interpolation.
