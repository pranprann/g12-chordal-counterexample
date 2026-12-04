from collections import deque
import itertools


# =====================================================================
# 1. Zero-Dependency Hypothesis Verifiers (Connectivity & Chordality)
# =====================================================================
def build_adj(n, edges):
  assert isinstance(n, int) and n >= 2
  adj = {v: set() for v in range(n)}
  seen = set()
  for u, v in edges:
    assert 0 <= u < n and 0 <= v < n and u != v, f"Invalid edge {(u, v)}"
    e = (min(u, v), max(u, v))
    assert e not in seen, f"Duplicate edge {e}"
    seen.add(e)
    adj[u].add(v)
    adj[v].add(u)
  return adj


def is_connected_bfs(n, adj):
  if n == 0:
    return False
  vis = {0}
  q = deque([0])
  while q:
    u = q.popleft()
    for w in adj[u]:
      if w not in vis:
        vis.add(w)
        q.append(w)
  return len(vis) == n


def verify_chordal_peo_and_subsets(n, adj, check_all_subsets=True):
  """Verifies chordality via PEO and optional exhaustive induced-cycle checks."""
  rem = set(range(n))
  peo = []
  while rem:
    simplicial = None
    for v in sorted(rem):
      nb = [u for u in adj[v] if u in rem]
      is_clique = True
      for i in range(len(nb)):
        for j in range(i + 1, len(nb)):
          if nb[j] not in adj[nb[i]]:
            is_clique = False
            break
        if not is_clique:
          break
      if is_clique:
        simplicial = v
        break
    if simplicial is None:
      return False, []
    peo.append(simplicial)
    rem.remove(simplicial)

  if check_all_subsets:
    for k in range(4, n + 1):
      for sub in itertools.combinations(range(n), k):
        sub_set = set(sub)
        if all(len(adj[v] & sub_set) == 2 for v in sub):
          vis = {sub[0]}
          q = deque([sub[0]])
          while q:
            curr = q.popleft()
            for nxt in adj[curr] & sub_set:
              if nxt not in vis:
                vis.add(nxt)
                q.append(nxt)
          if len(vis) == k:
            return False, []

  return True, peo


# =====================================================================
# 2. Zero-Dependency Exact Invariant Calculators: gamma_c, dmg, zdmg
# =====================================================================
def all_pairs_distances(n, adj):
  dist = [[n + 1] * n for _ in range(n)]
  for src in range(n):
    dist[src][src] = 0
    q = deque([src])
    while q:
      u = q.popleft()
      for w in adj[u]:
        if dist[src][w] > dist[src][u] + 1:
          dist[src][w] = dist[src][u] + 1
          q.append(w)
  return dist


def exact_gamma_c(n, adj):
  """Computes exact connected domination number gamma_c(G)."""
  for k in range(1, n + 1):
    for comb in itertools.combinations(range(n), k):
      comb_set = set(comb)
      dom = set(comb)
      for u in comb:
        dom |= adj[u]
      if len(dom) != n:
        continue
      vis = {comb[0]}
      q = deque([comb[0]])
      while q:
        u = q.popleft()
        for w in adj[u] & comb_set:
          if w not in vis:
            vis.add(w)
            q.append(w)
      if len(vis) == k:
        return k, list(comb)
  return n, list(range(n))


def exact_damage_game(n, adj, zombie_mode=True):
  """Exact finite-state fixed-point minimax solver.

  The damaged set grows monotonically. New-damage transitions move to a
  strictly larger mask, while each fixed mask is solved by monotone relaxation.
  """
  dist = all_pairs_distances(n, adj)
  pursuer_moves = [[[] for _ in range(n)] for _ in range(n)]
  for z in range(n):
    for s in range(n):
      if z == s:
        pursuer_moves[z][s] = [z]
      elif zombie_mode:
        d_zs = dist[z][s]
        pursuer_moves[z][s] = [
            w for w in sorted(adj[z]) if dist[w][s] == d_zs - 1
        ]
      else:
        pursuer_moves[z][s] = [z] + sorted(adj[z])

  evader_moves = [[s] + sorted(adj[s]) for s in range(n)]
  memo = {}

  def solve_mask(mask):
    if mask in memo:
      return memo[mask]
    pop = bin(mask).count("1")
    vp = [pop] * (n * n)
    ve_fixed = [pop] * (n * n)

    for s in range(n):
      if not (mask & (1 << s)):
        mask2 = mask | (1 << s)
        # The pursuer has just failed to capture at s. The survivor now
        # completes a move (possibly a pass), so s is damaged before the next
        # pursuer-turn state represented by vp_next.
        vp_next = solve_mask(mask2)
        for z_p in range(n):
          if z_p != s:
            best_ev = pop
            for s_p in evader_moves[s]:
              if s_p != z_p:
                val = vp_next[z_p * n + s_p]
                if val > best_ev:
                  best_ev = val
            ve_fixed[z_p * n + s] = best_ev

    changed = True
    while changed:
      changed = False
      ve_curr = list(ve_fixed)
      for s in range(n):
        if mask & (1 << s):
          for z_p in range(n):
            if z_p != s:
              best_ev = pop
              for s_p in evader_moves[s]:
                if s_p != z_p:
                  val = vp[z_p * n + s_p]
                  if val > best_ev:
                    best_ev = val
              ve_curr[z_p * n + s] = best_ev

      for z in range(n):
        for s in range(n):
          if z == s:
            continue
          best_pu = n + 1
          for z_p in pursuer_moves[z][s]:
            val = pop if z_p == s else ve_curr[z_p * n + s]
            if val < best_pu:
              best_pu = val
          if best_pu != vp[z * n + s]:
            vp[z * n + s] = best_pu
            changed = True

    memo[mask] = vp
    return vp

  vp0 = solve_mask(0)
  per_z0 = []
  for z0 in range(n):
    # Enforce distinct starting vertices (s0 != z0)
    best_s0 = max(
        (s0 for s0 in range(n) if s0 != z0), key=lambda s0: vp0[z0 * n + s0]
    )
    per_z0.append((z0, best_s0, vp0[z0 * n + best_s0]))
  game_val = min(val for _, _, val in per_z0)
  return game_val, per_z0


# =====================================================================
# 3. Complete Audit & Minimal Reduction Verification
# =====================================================================
def check_counterexample(n, edges, full_subset_check=True):
  """Returns (is_valid_chordal, gamma_c, dmg, zdmg, phi)."""
  adj = build_adj(n, edges)
  if not is_connected_bfs(n, adj):
    return False, None, None, None, None
  is_chordal, _ = verify_chordal_peo_and_subsets(
      n, adj, check_all_subsets=full_subset_check
  )
  if not is_chordal:
    return False, None, None, None, None
  gc, _ = exact_gamma_c(n, adj)
  dmg, _ = exact_damage_game(n, adj, zombie_mode=False)
  zdmg, _ = exact_damage_game(n, adj, zombie_mode=True)
  phi = zdmg - (gc // 2)
  return True, gc, dmg, zdmg, phi


def run_zero_dependency_audit():
  n = 12
  edges = [
      # Central dominating triangle K_3 = {0, 1, 2}
      (0, 1),
      (1, 2),
      (2, 0),
      # Gadget A on edge (0, 1)
      (3, 0),
      (3, 1),
      (4, 0),
      (4, 3),
      (5, 1),
      (5, 3),
      # Gadget B on edge (1, 2)
      (6, 1),
      (6, 2),
      (7, 1),
      (7, 6),
      (8, 2),
      (8, 6),
      # Gadget C on edge (2, 0)
      (9, 2),
      (9, 0),
      (10, 2),
      (10, 9),
      (11, 0),
      (11, 9),
  ]

  adj = build_adj(n, edges)
  is_conn = is_connected_bfs(n, adj)
  is_chordal, peo = verify_chordal_peo_and_subsets(
      n, adj, check_all_subsets=True
  )
  assert is_conn and is_chordal

  gc, dom_set = exact_gamma_c(n, adj)
  dmg, _ = exact_damage_game(n, adj, zombie_mode=False)
  zdmg, per_z0 = exact_damage_game(n, adj, zombie_mode=True)
  phi = zdmg - (gc // 2)

  print("=== ZERO-DEPENDENCY AUDIT OF G_12 (THEO-CONJECTURE 21) ===")
  print(f"Order n = {n}, Size |E| = {len(edges)}")
  print(f"Connected: {is_conn} | Chordal: {is_chordal} (PEO: {peo})")
  print(f"gamma_c(G_12) = {gc} (Witness: {dom_set}) -> floor(gamma_c/2) = {gc // 2}")
  print(f"dmg(G_12) = {dmg} | zdmg(G_12) = {zdmg} | Violation Phi = +{phi}")
  assert phi > 0

  print("\nOptimal Survivor Start s0 (!= z0) for every Zombie Start z0:")
  for z0, s0, val in per_z0:
    print(f"  z0={z0:2d} -> s0={s0:2d} -> Guaranteed Damage = {val}")

  # Minimal Reduction Audit: Single-Edge Deletions (|E| = 20)
  print("\n=== MINIMAL REDUCTION AUDIT ===")
  chordal_edge_dels = 0
  edge_del_violations = 0
  for e in edges:
    rem_edges = [ed for ed in edges if ed != e]
    valid, _, _, _, sub_phi = check_counterexample(
        n, rem_edges, full_subset_check=False
    )
    if valid:
      chordal_edge_dels += 1
      if sub_phi > 0:
        edge_del_violations += 1
  print(
      f"Single-edge deletions: {chordal_edge_dels}/{len(edges)} remain connected"
      f" & chordal; {edge_del_violations} violate Conjecture 21."
  )

  # Minimal Reduction Audit: Single-Vertex Deletions (n = 11)
  chordal_vert_dels = 0
  vert_del_violations = 0
  for v_del in range(n):
    remap = {v: (v if v < v_del else v - 1) for v in range(n) if v != v_del}
    sub_edges = [
        (remap[u], remap[v])
        for u, v in edges
        if u != v_del and v != v_del
    ]
    valid, _, _, _, sub_phi = check_counterexample(
        n - 1, sub_edges, full_subset_check=False
    )
    if valid:
      chordal_vert_dels += 1
      if sub_phi > 0:
        vert_del_violations += 1
  print(
      f"Single-vertex deletions: {chordal_vert_dels}/{n} remain connected &"
      f" chordal; {vert_del_violations} violate Conjecture 21."
  )
  assert edge_del_violations == 0 and vert_del_violations == 0
  print("MINIMALITY CONFIRMED: G_12 is strictly edge-minimal and vertex-minimal.")


if __name__ == "__main__":
  run_zero_dependency_audit()

