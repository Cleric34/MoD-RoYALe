# How MoD-RoYALe Trains From Scratch (Layman-Friendly Guide)

```mermaid
flowchart TD
    A["1. Blank Brain (1.14M Random Weights, gain=1.0)"] --> B["2. Read Board (12x32x18), Hand (5), Elixir & Memory (hx)"]
    B --> C["3. Block Illegal Cards & Tiles (Legal Action Mask)"]
    C --> D["4. Play Practice Games vs Diverse Decks (0.5s/turn)"]
    D --> E["5. Keep Score: +Tower Damage/Wins, -Damage/Elixir Leak"]
    E --> F["6. Chop into Short Clips (Truncated BPTT) & Grade Moves (GAE)"]
    F --> G["7. Safe Weight Update (Recurrent PPO, clip=0.2)"]
    G -->|Repeat Epochs| B
    G -->|Trained Checkpoint| H["8. Live Play: Opponent 8-Card Clone + Top-K Lookahead"]
```

---

## 1. Starting Point & Reading the Game
- **Blank Brain (`Orthogonal init, gain=1.0`):** The AI starts with 1.14M random numbers balanced at `1.0×` scale so signals don't shrink to zero or blow up.
- **Every `0.5s`, the AI looks at 4 things:**
  1. **`grid` (`12 × 32 × 18`):** A 12-layer chessboard of the arena (where your troops are, where enemy troops are, towers, unit types, and which way they're moving).
  2. **`hand_ids` (`5` cards):** The 4 cards in your hand + the next card in queue.
  3. **`scalars` (`12` numbers):** Your elixir (`0–10`), match timer, 2× elixir flag, and tower HP.
  4. **`hx` (`256` memory numbers):** The AI's short-term memory from `0.5s` ago (reset to `0` at the start of every match).
- **What the AI outputs:**
  - **`card_logits` (`5`):** Scores for playing Card 1–4 or **`Wait`**.
  - **`tile_logits` (`4 × 32 × 18`):** A placement heatmap for each of your 4 cards.
  - **`value` (`1`):** A single score guessing *"How likely am I to win from here?"*

---

## 2. Blocking Illegal Moves (`Legal Action Masking`)
- **Card Check:** If a card costs 5 elixir and you only have 3, we block it (`-1e9`) so the AI never tries an impossible play. **`Wait`** is always allowed.
- **Tile Check:**
  - **Troops & Buildings:** Can only be placed on your half of the arena (`y < 15`).
  - **Spells (like Fireball):** Can be dropped anywhere on the `32 × 18` board.

---

## 3. Practice Matches & Keeping Score (`Rollout & Reward`)
- The AI plays practice games in our fast simulator (`0.5s` per turn) against **different opponent styles** (rush, heavy push, buildings, spells) so it doesn't just memorize one deck.
- **Scorecard (Reward):**
  - **+Points** for damaging enemy towers and winning.
  - **-Points** for taking tower damage, losing, or wasting elixir at `10.0`.
- Every move's board, memory, choice, and score are saved for learning.

---

## 4. Learning From Mistakes (`GAE + Recurrent PPO`)
- **GAE (Smart Grading):** Compares what *actually* happened after a move against what the AI *expected* (`value`). Good surprises get a positive score; bad surprises get a negative score.
- **Truncated BPTT (Short Clips):** Instead of rewinding a whole 3-minute match, we chop it into **16–32 step clips** (8–16 seconds) so training stays fast and stable.
- **PPO Clipped Update:** Nudges the 1.14M weights to repeat good moves and avoid bad ones—in **small, safe steps** (`clip = 0.2`) so one weird game never ruins what the AI already learned.

---

## 5. Smart Playtime (`Opponent Clone + Lookahead`)
- **Opponent Clone:** During a match, we track every card the opponent plays (up to all 8 cards), their 4-card cycle, and their estimated elixir.
- **Top-K Lookahead:** Before playing, the AI picks its **top 3–5 best moves**, simulates each one **3–5 seconds into the future** against the Opponent Clone, and plays whichever move leaves us in the strongest position.
