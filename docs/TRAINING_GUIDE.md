# How `ClashRoyaleAgent` Learns From Scratch (Beginner-Friendly Guide)

## Step 0: Starting Point ("The Blank Brain")
- Our model ([model/agent.py](../model/agent.py)) has **1,143,530 parameters** (knobs) filled with **random numbers**.
- At Epoch 0, it has zero knowledge of Clash Royale—if you ask it what to do, it guesses randomly.

---

## Step 1: The Practice Arena (Fast Headless Simulator)
- Training on a real phone is too slow (3 minutes per match).
- So we run a **fast Python Clash Royale simulator** on MacBook Air M4 that plays **hundreds of games per minute**.
- Both the simulator and the live phone loop run at the **exact same `0.5s` decision rate** (2 decisions per second) so the AI doesn't get confused when moving from sim to real life.

---

## Step 2: What Happens Every `0.5s` During a Practice Match
Every half-second, the simulator sends 3 things into `ClashRoyaleAgent`:
1. **`grid` (`12 × 32 × 18`):** A 12-layer chessboard of the arena (where your troops are, where enemy troops are, towers, unit roles, and *movement/motion* from the last frame).
2. **`hand_ids` (`5` card IDs):** Which 4 cards are in your hand + your next card.
3. **`scalars` (`12` numbers):** Your current elixir (`0–10`), time left, 2× elixir flag, and tower HP.

Inside the model:
- **Spatial CNN** scans the `12×32×18` board to spot threats (e.g., *"Giant at the left bridge"*).
- **Card Embeddings + Scalar MLP** look up what your 4 cards do and how much elixir you have.
- **GRU (`256`)** combines this with its **short-term memory** from `0.5s` ago so it knows *which direction* troops are moving.
- **3 Output Heads** make the decision:
  - **`card_head` (`5` scores):** Play Card 1, 2, 3, 4, or **`Wait`**. *(Legal masking blocks any card you don't have enough elixir for.)*
  - **`tile_head` (`4 × 32 × 18`):** A separate placement heatmap for each of the 4 cards. *(Troops are masked to your side; spells can target anywhere.)*
  - **`value_head` (`1` number):** The **Critic** guessing *"How likely are we to win from here?"*

---

## Step 3: Playing Games & Keeping Score (`Rollout` + `Reward`)
- The AI plays a batch of practice games (**a Rollout**) against **diverse opponents** (heavy beatdown, fast cycle, buildings, spells) so it doesn't memorize just one deck.
- After every `0.5s` step, we record what it saw, what it chose, and its **Reward**:
  - **+Points** for damaging enemy towers, winning, or making positive elixir trades.
  - **-Points** for losing tower HP or wasting elixir.

---

## Step 4: Learning from Mistakes (`GAE` + `Recurrent PPO`)
Once a batch of games finishes, we update the `1.14M` weights:
1. **Chop into Short Clips (`Truncated BPTT`):** We slice each match into 16–32 step clips (8–16 seconds) along with the saved GRU memory.
2. **Score Each Move (`GAE`):** We compare what *actually* happened after a move against what the **Critic** expected.
   - If pulling a Giant to the center saved 800 tower HP → **Positive Advantage** (good surprise).
   - If dropping Skeletons into a Valkyrie died instantly → **Negative Advantage** (bad move).
3. **Safe Weight Update (`PPO Clipped Loss`):**
   - **Actor** nudges the `1.14M` weights to make **Positive Advantage** moves more likely and **Negative Advantage** moves less likely—in **small, safe steps** (clipping) so one weird game doesn't break what it already learned.
   - **Critic** updates its win-prediction accuracy.

---

## Step 5: Checking Progress & Going Live
- Every epoch, we save a checkpoint and log **Win Rate**, **Tower Damage**, **Elixir Efficiency**, and the **Placement Heatmap** to the dashboard.
- Once trained, we freeze the weights (`<5ms` per move) and connect to your Android phone via **`scrcpy` + `adb`** for live judging.
