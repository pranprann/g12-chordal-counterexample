import itertools
import unittest

from verify_g12 import build_adj, exact_damage_game


def path_graph(n):
    return [(i, i + 1) for i in range(n - 1)]


def complete_graph(n):
    return list(itertools.combinations(range(n), 2))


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


if __name__ == "__main__":
    unittest.main()
