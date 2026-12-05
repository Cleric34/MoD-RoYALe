# MoD-RoYALe

A **1.23M-parameter** deep learning agent trained **from blank random weights** (no pretrained gameplay models, no external AI APIs) to play Clash Royale autonomously in real time.

- **Live Deployed Dashboard:** https://mod-royale-web.onrender.com/ *(Note: Render free tier may take ~30s to wake up on first load)*
- **Web Dashboard Repo:** https://github.com/Cleric34/MoD-RoYALe-Web

## How This Meets the Challenge

| Requirement | Implementation |
|---|---|
| `<10M` parameters | `1,144,346` (`ClashRoyaleAgent`) + `31,904` (`CardClassifierCNN`) + `56,775` (`UnitDetectorCNN`) = **`1,233,025` total** |
| Blank random weights | Orthogonal initialization (`gain=1.0`) in `model/agent.py`, `model/card_cnn.py`, `model/unit_detector.py` |
| No external AI APIs | 100% local PyTorch inference (`SECURITY.md`) |
| Real-time play | `bridge/live_agent.py` via `adb` + `scrcpy` (`0.5s` decision interval) |
| Live dashboard | `dashboard/server.py` (`/health`, `/api/metrics`, Win-Rate curve, `18×32` Placement Heatmap) |

## Measured Results (`ArenaSim`, `dt = 0.5s`)
- **Initial 100-Epoch Run:** `25.0%` (Epoch 1) → `93.75%` (Peak, Epoch 42)
- **Resumed 50-Epoch Run (`mps`):** `81.25%`–`93.75%` (Peak: `100.0%` at Epoch 35 & 48, `AvgDmg: 10,410`, `AvgReward: +3.31`)
- **`CardClassifierCNN`:** `99.2%` accuracy on 120 Clash Royale card icons (`loss: 0.1323`)

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

1. **Run Tests:**
   ```bash
   python3 -m unittest discover tests
   ```
2. **Train from Blank Weights:**
   ```bash
   python3 -m train.train_ppo --epochs 50 --episodes 16
   ```
3. **Launch Live Dashboard:**
   ```bash
   uvicorn dashboard.server:app --host 127.0.0.1 --port 8000
   ```
4. **Run Live Phone Agent:**
   ```bash
   python3 -m bridge.live_agent --checkpoint checkpoints/agent_epoch_50.pt
   ```

## Repository Structure
- `model/agent.py` — `1.14M`-param Recurrent Actor-Critic (`Spatial CNN + Card/Scalar MLP → GRU(256) → Card-Conditioned FCN`)
- `model/card_cnn.py` — `31.9K`-param 120-card icon classifier
- `model/unit_detector.py` — `56.8K`-param spatial unit-role detector
- `sim/arena.py` & `sim/cards.py` — Fast headless `18×32` Clash Royale simulator
- `train/train_ppo.py` — Recurrent PPO + GAE + Truncated BPTT training loop
- `dashboard/server.py` — Accessible FastAPI dashboard (`/health`, Win-Rate curve, `18×32` heatmap)
- `bridge/live_agent.py` — USB/ADB live phone bridge
- `tests/test_smoke.py` — Automated parameter budget, forward-pass, and simulator tests
- `docs/PLAN.md` & `docs/ARCHITECTURE_FLOW.md` — Architecture & workflow documentation
