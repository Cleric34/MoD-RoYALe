# MoD-RoYALe: Technical Training Guide

This guide explains how the agent learns to play Clash Royale. It covers both **what the system does** and **why it uses each approach**.

## 1. What the Agent Sees

Every 0.5 seconds, the agent receives three types of information:

| Input | Shape | Meaning |
|---|---:|---|
| `grid` | `[12, 32, 18]` | A map of troops, towers, spells, movement, and legal locations |
| `hand_ids` | `[5]` | The 4 playable cards and the next card |
| `scalars` | `[12]` | Elixir, match time, 2x-elixir state, and tower health |

The arena map is 32 tiles long and 18 tiles wide. The agent stores 12 separate maps, or channels, so it can distinguish, for example, friendly troops from enemy troops.

## 2. How the Agent Makes a Decision

The neural network produces three outputs:

- **Card scores:** One score for each of the 4 cards and for `Wait`.
- **Placement scores:** A 32 x 18 placement map for each of the 4 cards.
- **Value:** The Critic's estimate of how likely the current position is to lead to victory.

The game then chooses a card and a tile, or chooses to wait.

```text
Current game state
        |
        v
CNN + Card Embeddings + GRU
        |
        +--> Which card should I play?
        +--> Where should I place it?
        +--> How good is this position?
```

## 3. Why the Network Starts with Orthogonal Weights

Orthogonal initialization gives the network layers well-balanced starting weights.

Without good initialization:

- signals may become too large and produce `NaN`;
- signals may become too small and approach zero;
- the agent may start with a random preference for a particular card or location.

A gain of `1.0` keeps the signal strength stable. The biases start at zero so no card or tile initially has an advantage.

## 4. Short-Term Memory

The agent uses a GRU with 256 memory values. The GRU helps the agent remember recent movement and decisions.

At the start of a match, the memory is reset to zero. This prevents one match from affecting the next.

## 5. Illegal Moves Are Blocked

The agent cannot choose every action shown by the network.

### Card rules

A card is illegal when the player does not have enough elixir for it. Its score is changed to approximately negative infinity, so it cannot be selected.

The `Wait` action is always available.

### Tile rules

- Troops and buildings must be placed on the player's side.
- Spells can target legal locations anywhere in the arena.
- The game mask removes every illegal tile before the agent makes a choice.

## 6. Rewards

After each 0.5-second step, the agent receives a reward:

| Result | Reward |
|---|---|
| Enemy tower damage | Positive |
| Friendly tower damage | Negative |
| Elixir left unused at the 10-elixir cap | Small negative penalty |
| Match win | Large positive reward |
| Match loss | Large negative reward |

The win or loss reward is much larger than individual step rewards, so the agent learns to make decisions that lead to a match victory rather than only earning small local gains.

## 7. How Training Updates the Agent

The training loop repeats these steps:

1. Play several practice matches.
2. Record the state, action, reward, and network output at every step.
3. Estimate how much better or worse each action was than expected.
4. Update the network in small, controlled steps.
5. Repeat against a diverse set of opponents.

### Why diverse opponents are used

The training opponents include beatdown, bridge-spam, fast-cycle, defensive-control, and self-play strategies. Training against only one opponent would make the agent memorize a single strategy instead of learning broadly useful decisions.

## 8. Measuring Which Actions Were Good

Generalized Advantage Estimation, or GAE, answers:

> "Given what the Critic predicted, was this action better or worse than expected?"

The TD error is:

```text
TD error = reward + discounted next value - current value
```

With `gamma = 0.99`, the agent considers distant future rewards. With `lambda = 0.95`, GAE balances immediate information against longer-term predictions.

The advantages are normalized before training so one unusually large reward does not dominate the update.

## 9. Training in Short Clips

A match may contain about 360 decisions. Sending the entire match through the GRU is slow and can cause unstable gradients.

Instead, the agent:

- splits a match into clips of 16 to 32 steps;
- restores the stored GRU memory at the start of each clip;
- stops gradients at clip boundaries.

Each clip represents roughly 8 to 16 seconds of game time.

## 10. Proximal Policy Optimization (PPO)

PPO makes a move more likely when it has a positive advantage and less likely when it has a negative advantage.

It limits the size of each update so a surprising match cannot suddenly erase everything the agent has learned.

The important values are:

| Setting | Value | Purpose |
|---|---:|---|
| PPO clip range | `0.2` | Allows an action probability to change by at most about 20 percent per update |
| Value-loss weight | `0.5` | Improves the Critic's match-outcome prediction |
| Entropy weight | `0.01` | Encourages the agent to keep exploring |
| Learning rate | `0.0003` | Controls the update size |
| Maximum gradient norm | `0.5` | Prevents unstable parameter changes |

## 11. Opponent Tracking During Live Play

The opponent clone is an approximately 0-parameter tracker. It does not use a separate learned model.

It records:

- every enemy card revealed in play;
- the current 4-card cycle;
- the estimated enemy elixir;
- the deck order implied by revealed cards.

This gives the agent a basic prediction of the opponent's available cards and elixir.

## 12. Looking Ahead Before Acting

Before selecting a move during live play, the agent:

1. proposes the top 3 to 5 `(card, tile)` choices;
2. includes `Wait` as an option;
3. simulates each option 3 to 5 seconds into the future;
4. estimates likely opponent responses;
5. chooses the option with the highest predicted future value.
