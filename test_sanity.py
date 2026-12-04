import itertools
import unittest

from verify_g12 import build_adj, exact_damage_game


def path_graph(n):
    return [(i, i + 1) for i in range(n - 1)]


def complete_graph(n):
    return list(itertools.combinations(range(n), 2))


def cycle_graph(n):
    return [(i, (i + 1) % n) for i in range(n)]


def complete_multipartite(parts):
    blocks = []
    start = 0
    for size in parts:
        blocks.append(range(start, start + size))
        start += size
    return [
        (u, v)
        for i, left in enumerate(blocks)
        for right in blocks[i + 1 :]
        for u in left
        for v in right
    ]


class KnownGraphTests(unittest.TestCase):
    def game_values(self, n, edges):
        adj = build_adj(n, edges)
        dmg = exact_damage_game(n, adj, zombie_mode=False)[0]
        zdmg = exact_damage_game(n, adj, zombie_mode=True)[0]
        return dmg, zdmg

    def test_paths(self):
        # Known value: dmg(P_n) = zdmg(P_n) = floor((n - 2) / 2).
        for n in range(2, 8):
            self.assertEqual(
                self.game_values(n, path_graph(n)),
                ((n - 2) // 2, (n - 2) // 2),
            )

    def test_complete_graphs(self):
        for n in range(2, 6):
            self.assertEqual(self.game_values(n, complete_graph(n)), (0, 0))

    def test_split_graph_without_universal_vertex(self):
        # Clique {0,1}; independent vertices 2 and 3 attach to opposite clique
        # vertices. This is connected, split, and has no universal vertex.
        edges = [(0, 1), (0, 2), (1, 3)]
        self.assertEqual(self.game_values(4, edges), (1, 1))

    def test_cycles(self):
        # Published values: dmg(C_n) = floor((n - 1) / 2) for n >= 4;
        # zdmg(C_3)=0, zdmg(C_4)=2, and zdmg(C_n)=n for n >= 5.
        expected = {
            3: (0, 0),
            4: (1, 2),
            5: (2, 5),
            6: (2, 6),
            7: (3, 7),
        }
        for n, values in expected.items():
            self.assertEqual(self.game_values(n, cycle_graph(n)), values)

    def test_complete_multipartite_zombie_values(self):
        # For parts of size at least two, the published zombie formula is
        # zdmg(K_{n1,...,nk}) = n1 + n2 - 2, with n1 <= n2.
        cases = {
            (2, 2): 2,
            (2, 2, 2): 2,
            (2, 3): 3,
            (3, 3): 4,
        }
        for parts, expected_zdmg in cases.items():
            adj = build_adj(sum(parts), complete_multipartite(parts))
            self.assertEqual(exact_damage_game(n= sum(parts), adj=adj, zombie_mode=True)[0], expected_zdmg)


if __name__ == "__main__":
    unittest.main()
