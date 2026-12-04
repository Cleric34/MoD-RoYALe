# Phase 1 Review — PPT Content

---

## Slide 1: Title
- **Title:** Autonomous Clash Royale Agent (`<10M` Params, Trained From Scratch)
- **Subtitle:** Hybrid Deterministic + Recurrent PPO Architecture with Live Explainability
- **Team / Event:** Clash Royale Hackathon — Phase 1 Review

---

## Slide 2: Problem Statement
- **Why Hard-Coded Bots Fail:** `if-else` bots break the moment an opponent plays an unexpected deck or off-meta push.
- **Why Cloud LLMs Fail:** Giant cloud models are too slow and expensive for real-time strategy games.
- **Our Goal:** Build and train a compact (**`<10M` parameters**) deep learning agent from **blank random weights** that learns elixir patience, counter-timing, and exact tile placement in real time.

---

## Slide 3: Existing Research & Gaps
- **Sim-to-Real Gap:** Fast simulators don't match live game physics; screen-only RL (`KATACR`) is too slow to train from scratch.
- **Deck Overfitting:** Existing bots (`ClashAI`) train on 1–2 fixed decks and collapse against unseen cards.
- **Reward Hacking:** Agents optimize intermediate damage/elixir rewards while losing matches.
- **Black-Box Decisions:** No explanation for *why* a card or tile was chosen.

---

## Slide 4: Novelty (What Makes Our Approach Different)
1. **Hybrid Deterministic + Neural (`~2M–3M` Params):** Exact math (elixir regen, 4-card cycle, legal placement) stays deterministic (`0` params); neural capacity is saved for strategy & timing.
2. **Explicit `Wait` Action:** Agent learns elixir patience instead of spamming cards at the bridge.
3. **ARENA-LAB Reliability:**
   - **Deck-Agnostic Training:** Diverse opponent archetypes (beatdown, cycle, buildings, spells).
   - **Reward Integrity:** Tracks Win Rate, Tower Damage, and Elixir Efficiency separately.
   - **Live Explainability:** Real-time `18×32` placement heatmap + top-3 alternative actions.

---

## Slide 5: Architecture & Workflow
- **Inputs:** `12`-channel `18×32` arena grid (occupancy, unit roles, motion/frame-diff, legal mask) + learned card embeddings + scalar state (elixir, time, tower HP).
- **Backbone:** `Spatial CNN + Card/Scalar MLP → GRU (256)` temporal memory.
- **Card-Conditioned Heads:**
  - `card_head` (5): `Card 1–4` + `Wait`
  - `tile_head` (`4×32×18` FCN): Per-card spatial placement heatmap with legal masking
  - `value_head` (1): State-value estimate
- **Training & Live Flow:**
  - Fast headless simulator (`0.5s` decision interval) → **Recurrent PPO** (truncated BPTT) on MacBook Air M4 (`mps`/CPU) → **Live USB Bridge** (`scrcpy` + persistent `adb shell`, ~40–60ms latency) → **Live Dashboard**.

---

## Slide 6: Planned Ablation Study
We will isolate and measure the impact of key design choices on **Win Rate**, **Elixir Efficiency**, and **Latency**:
1. **With vs. Without `Wait` Action:** Tests whether explicit waiting prevents bridge-spamming.
2. **GRU Memory vs. Feedforward (No Memory):** Tests whether `GRU (256)` is required for timing fast pushes.
3. **Single-Deck vs. Diverse Archetype Training:** Measures generalization to unseen opponent decks.
4. **Shaped Reward vs. Pure Win/Loss Reward:** Detects reward hacking (damage farming vs. actual wins).

---

## Slide 7: Current Progress & Next Steps
- **Completed:**
  - Full architecture & research-gap specification (`PLAN.md`).
  - Hardware bridge verified: Android device connected & authorized via `adb` + `scrcpy` on MacBook Air M4.
- **Next Steps:**
  - Build fast `18×32` simulator & `<10M` Recurrent PPO model.
  - Train from blank weights + run ablation experiments.
  - Connect live USB bridge & launch real-time heatmap dashboard.
