# Clash Royale AI Agent (<10M Params, Trained From Scratch)

Stage 1 submission: architecture specification, Phase 1 presentation, compact `<10M` Recurrent Actor-Critic model skeleton, and USB/ADB hardware bridge check.

## Files
- `PLAN.md` — Full architecture, M4 training strategy, and research-gap updates
- `PPT_CONTENT.md` — Phase 1 Review slide deck content
- `model/agent.py` — `<10M` param Recurrent Actor-Critic (`Spatial CNN + Card Embeddings + Scalar MLP -> GRU(256) -> Card-Conditioned FCN`)
- `bridge/test_adb.py` — USB/ADB device connection check

## Quick Check
```bash
python3 -m model.agent
python3 -m bridge.test_adb
```
