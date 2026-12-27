---
id: w22-02-monte-carlo-tree-search
title: "Monte Carlo tree search: planning by sampling"
week: 22
order: 2
minutes: 45
objectives:
  - explain why exhaustive game-tree search fails for large games
  - "describe the four phases of MCTS: selection, expansion, simulation, backpropagation"
  - compute the UCT score and explain its two terms
  - run MCTS on a small game and relate the number of iterations to the quality of the move
sources:
  - {id: nu-ccrnflrl, scope: "Week 7/Module 6 - Monte Carlo Tree Search.pdf (game trees, the four phases, UCB/UCT, AlphaGo)"}
  - {id: nu-ccrnflrl, scope: "Week 5/Module 3 - Multi Arm Bandit Draft (UCB1, from week 21)"}
verified: false
---
# Monte Carlo tree search: planning by sampling

Dynamic programming needs every state. Model-free learning needs many episodes. **Monte Carlo tree search** (MCTS) sits between them: it has a model (the rules of the game), but it only looks at the parts of the tree that seem worth looking at.

## Why not search the whole tree?

A game tree has a node for each position and a branch for each legal move. Small games can be searched completely. Chess cannot.

The module's slide quotes "10¹²⁰ distinct board positions" for chess. That figure is Claude Shannon's 1950 estimate of the number of possible chess **games** (sequences of moves), not positions. Estimates for legal positions are far smaller, around 10⁴⁴ to 10⁴⁷. Both numbers are still far too large to search.

## The four phases

Each MCTS iteration grows one node and improves the statistics along one path.

```
 1. SELECTION        2. EXPANSION       3. SIMULATION        4. BACKPROPAGATION
 root                root               root                 root   visits+1
  |  pick best UCT    |                  |                    |     wins updated
  v                   v                  v                    ^
 node                node               node                 node   visits+1
  |                   |                  |                    ^
  v                   v                  v                    |
 leaf                leaf -> NEW        NEW                  NEW    visits+1
                                         ...random moves...
                                         => win / loss
```

1. **Selection.** From the root, repeatedly step to the child with the highest UCT score until you reach a node that still has untried moves.
2. **Expansion.** Add one untried move as a new child.
3. **Simulation (rollout).** From the new node, play random moves until the game ends.
4. **Backpropagation.** Walk back to the root. Add 1 to each node's visit count, and add the result to its win count.

When the time budget runs out, play the root's child with the **most visits**. Visit counts are more stable than win rates, because a rarely visited child can have a lucky win rate.

## UCT: the bandit rule inside the tree

Each selection step is a multi-armed bandit (week 21). UCT applies UCB1 to the children of a node:

```
UCT(child) = wins / visits  +  c · sqrt( ln(parent visits) / visits )
              exploitation      exploration
```

- The first term favours children that have won often.
- The second term grows for children visited rarely, relative to their parent.
- c = √2 is the textbook value. Larger c explores more.
- An unvisited child has an infinite score, so every child is tried once.

**Two-player games:** a win for one player is a loss for the other. Store wins from the view of the player who made the move into each node, and flip the result (1 − r) at each level during backpropagation.

## A worked game: Nim with one pile

Rules: a pile of n stones. Players take 1, 2 or 3 stones in turn. Whoever takes the last stone wins.

The exact solution is known. If n is a multiple of 4, the player to move loses against perfect play. Otherwise, take n mod 4 stones and leave a multiple of 4.

I ran a plain UCT (exercise e2's code: c = √2, random rollouts, seed 0). Each cell is the chosen move, with its visit count and win rate:

| pile | best move | 50 iterations | 300 iterations | 2 000 iterations |
|---|---|---|---|---|
| 6 | take 2 | take 2 ✓ | take 2 ✓ (256 visits, 0.92) | take 2 ✓ (1 940, 0.98) |
| 7 | take 3 | take 1 ✗ | take 3 ✓ (242, 0.92) | take 3 ✓ (1 913, 0.98) |
| 10 | take 2 | take 2 ✓ | take 2 ✓ (195, 0.66) | take 2 ✓ (1 895, 0.91) |
| 13 | take 1 | take 3 ✗ | take 3 ✗ | take 1 ✓ (1 379, 0.66) |

What this shows:

- **Random rollouts are weak evidence.** From a pile of 10 (a winning position), random play wins for the mover 50.7% of the time. From 8 (a lost position), it still wins 46.1% of the time (exact
probabilities, computed by recursion over the pile sizes). Single rollouts hardly tell good from bad.
- **The tree sharpens the signal.** As nodes deepen, selection stops playing randomly near the root, and win rates drift towards the true values.
- **Bigger positions need more iterations.** The pile of 13 needed 2 000 iterations to find the right move.

## From MCTS to AlphaGo

The module ends with AlphaGo (Silver et al., 2016). It kept the MCTS loop, but replaced its weakest parts with neural networks:

- a **policy network** suggests which moves to expand first;
- a **value network** scores positions, instead of relying only on random rollouts.

The search is the same idea: spend more simulations where the statistics say it matters.

> **Takeaway:** MCTS is bandits applied at every node of a tree. Its quality grows with the number of iterations, and its weakest part is usually the rollout policy.
