# G12 chordal-graph counterexample

This project contains a computationally verified candidate counterexample to Conjecture 21 in Randy Davila's paper, *The Zombie Damage Number of a Graph*.

Status: candidate counterexample pending independent mathematical review.

## Conjecture tested

For every connected chordal graph `G`, Conjecture 21 predicts

```text
dmg(G) = zdmg(G) <= floor(gamma_c(G) / 2).
```

Here `dmg` is the ordinary damage number, `zdmg` is the geodesic/zombie damage number, and `gamma_c` is the connected domination number.

## Candidate graph G12

The graph has vertices `0,...,11` and these 21 undirected edges:

```text
(0,1), (1,2), (2,0),
(3,0), (3,1), (4,0), (4,3), (5,1), (5,3),
(6,1), (6,2), (7,1), (7,6), (8,2), (8,6),
(9,2), (9,0), (10,2), (10,9), (11,0), (11,9)
```

The central triangle `{0,1,2}` is a connected dominating set.

### Diagram

```mermaid
graph TD
    v0((0)) --- v1((1))
    v1 --- v2((2))
    v2 --- v0

    v3((3)) --- v0
    v3 --- v1
    v4((4)) --- v0
    v4 --- v3
    v5((5)) --- v1
    v5 --- v3

    v6((6)) --- v1
    v6 --- v2
    v7((7)) --- v1
    v7 --- v6
    v8((8)) --- v2
    v8 --- v6

    v9((9)) --- v2
    v9 --- v0
    v10((10)) --- v2
    v10 --- v9
    v11((11)) --- v0
    v11 --- v9

    classDef core fill:#ffd166,stroke:#333,stroke-width:2px;
    class v0,v1,v2 core;
```

## Run the verification

Requires only Python 3.9+ and the standard library:

```bash
python3 verify_g12.py
python3 -m unittest -v test_sanity.py
```

The sanity tests check paths, cycles, complete graphs, complete multipartite graphs, and a connected split graph against published values for the damage parameters.

The verifier reports:

```text
Connected: True
Chordal: True
gamma_c(G_12) = 3
dmg(G_12) = 2
zdmg(G_12) = 2
floor(gamma_c / 2) = 1
Violation Phi = +1
```

It also checks every single-edge and single-vertex deletion. Among deletions that remain connected and chordal, none remains a counterexample.

This establishes deletion-minimality of this graph, not that no smaller counterexample exists among all chordal graphs.

## Why the minimax computation is exact

The damaged set `D` only grows, so the state space splits into `n+1` acyclic strata indexed by `|D|`; transitions that damage a new vertex move to a previously solved larger stratum. Within a fixed stratum, upward Bellman-Ford relaxation computes the least fixed point of the finite minimax equations over the integer values `|D|,...,n`, so the returned value is exact rather than a simulation cutoff.

## Proof sketch of the violation

- The set `{0,1,2}` is connected and dominates all 12 vertices, and exhaustive connected-domination search shows that no smaller connected dominating set exists; hence `gamma_c(G_12)=3` and the conjectured bound is `1`.
- A universal four-line survivor argument does not apply uniformly: the optimal response depends on whether the pursuer starts in the central triangle, at an apex, or at a wing.
- The verifier handles these three symmetry classes by exact minimax evaluation; representative optimal survivor starts are `6` when the pursuer starts at `0`, `2` when it starts at `3`, and `1` when it starts at `4`.
- It returns `dmg(G_12)=zdmg(G_12)=2`, so the conjectured upper bound is violated by one.

## Source

The conjecture is from [The Zombie Damage Number of a Graph](https://arxiv.org/abs/2607.16382) by Randy Davila.
