#!/usr/bin/env python3
import sys
import heapq
import itertools
import argparse

ARROW_COST = 10**50

DIRECTIONS: list[tuple[int, int, str, str]] = [
    (-1, 0, 'h', 'H'),
    (1,  0, 'b', 'B'),
    (0, -1, 'g', 'G'),
    (0,  1, 'd', 'D'),
]
MOVE_DELTA: dict[str, tuple[int, int]] = {
    'h': (-1, 0), 'b': (1, 0), 'g': (0, -1), 'd': (0, 1)
}
MOVE_SYMBOLS: dict[str, str] = {'h': '↑', 'b': '↓', 'g': '←', 'd': '→'}
SHOT_SYMBOLS: dict[str, str] = {'H': '⇑', 'B': '⇓', 'G': '⇐', 'D': '⇒'}


def get_arrow_impact(
    r: int, c: int,
    dr: int, dc: int,
    rows: int, cols: int,
    wumpus_set: frozenset[tuple[int, int]],
) -> set[tuple[int, int]]:
    killed: set[tuple[int, int]] = set()
    curr_r, curr_c = r + dr, c + dc
    while 0 <= curr_r < rows and 0 <= curr_c < cols:
        if (curr_r, curr_c) in wumpus_set:
            killed.add((curr_r, curr_c))
        curr_r += dr
        curr_c += dc
    return killed


def solve_dijkstra(
    start_pos: tuple[int, int],
    goal_pos: tuple[int, int],
    poids: list[list[int]],
    puits: list[list[bool]],
    initial_wumpus_set: set[tuple[int, int]] | frozenset[tuple[int, int]],
) -> tuple[list[str] | None, frozenset[tuple[int, int]] | None]:
    rows, cols = len(poids), len(poids[0])
    start_r, start_c = start_pos
    goal_r, goal_c = goal_pos

    start_wumpus = frozenset(initial_wumpus_set)
    start_state = (start_r, start_c, start_wumpus)

    counter = itertools.count()
    pq: list = [(0, next(counter), start_r, start_c, start_wumpus)]
    parent_map: dict = {}
    min_costs: dict = {start_state: 0}
    visited: set = set()

    while pq:
        cost, _, r, c, wumpus = heapq.heappop(pq)
        state = (r, c, wumpus)

        if (r, c) == (goal_r, goal_c):
            path: list[str] = []
            curr = state
            while curr in parent_map:
                prev, act = parent_map[curr]
                path.append(act)
                curr = prev
            return list(reversed(path)), wumpus

        if state in visited:
            continue
        visited.add(state)

        for dr, dc, m_char, s_char in DIRECTIONS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                if not puits[nr][nc] and (nr, nc) not in wumpus:
                    new_cost = cost + poids[nr][nc]
                    new_state = (nr, nc, wumpus)
                    if new_state not in min_costs or new_cost < min_costs[new_state]:
                        min_costs[new_state] = new_cost
                        heapq.heappush(pq, (new_cost, next(counter), nr, nc, wumpus))
                        parent_map[new_state] = (state, m_char)

            killed = get_arrow_impact(r, c, dr, dc, rows, cols, wumpus)
            if killed:
                new_wumpus = frozenset(set(wumpus) - killed)
                new_cost = cost + ARROW_COST
                new_state = (r, c, new_wumpus)
                if new_state not in min_costs or new_cost < min_costs[new_state]:
                    min_costs[new_state] = new_cost
                    heapq.heappush(pq, (new_cost, next(counter), r, c, new_wumpus))
                    parent_map[new_state] = (state, s_char)

    return None, None


def parse_map(
    filepath: str,
) -> tuple[list[list[bool]], list[list[int]], set[tuple[int, int]], tuple[int, int], tuple[int, int], list[str]]:
    puits: list[list[bool]] = []
    poids: list[list[int]] = []
    wumpus_set: set[tuple[int, int]] = set()
    pos: tuple[int, int] = (-1, -1)
    goal: tuple[int, int] = (-1, -1)
    raw_rows: list[str] = []

    with open(filepath) as f:
        for r, line in enumerate(f):
            line = line.strip()
            if not line:
                continue
            raw_rows.append(line)
            row_puits: list[bool] = []
            row_poids: list[int] = []
            for c, char in enumerate(line):
                if char == '.':
                    if pos != (-1, -1):
                        sys.stderr.write("Erreur: Multiple départs.\n"); exit(1)
                    row_puits.append(False); row_poids.append(0)
                    pos = (r, c)
                elif char == 'O':
                    if goal != (-1, -1):
                        sys.stderr.write("Erreur: Multiple or.\n"); exit(1)
                    row_puits.append(False); row_poids.append(0)
                    goal = (r, c)
                elif char == 'W':
                    wumpus_set.add((r, c))
                    row_puits.append(False); row_poids.append(0)
                elif char == 'P':
                    row_puits.append(True); row_poids.append(0)
                elif '0' <= char <= '9':
                    row_puits.append(False); row_poids.append(int(char))
                else:
                    sys.stderr.write(f"Erreur: Caractère '{char}' inconnu.\n"); exit(1)
            puits.append(row_puits)
            poids.append(row_poids)

    return puits, poids, wumpus_set, pos, goal, raw_rows


def display_path(
    raw_rows: list[str],
    actions_aller: list[str],
    actions_retour: list[str],
    start_pos: tuple[int, int],
    goal_pos: tuple[int, int],
) -> None:
    sys.stdout.reconfigure(encoding='utf-8')
    grid = [list(row) for row in raw_rows]

    def trace(actions: list[str], r: int, c: int) -> None:
        for action in actions:
            if action in MOVE_SYMBOLS:
                grid[r][c] = MOVE_SYMBOLS[action]
                dr, dc = MOVE_DELTA[action]
                r, c = r + dr, c + dc
            elif action in SHOT_SYMBOLS:
                grid[r][c] = SHOT_SYMBOLS[action]

    trace(actions_aller, *start_pos)
    trace(actions_retour, *goal_pos)
    grid[start_pos[0]][start_pos[1]] = '.'
    grid[goal_pos[0]][goal_pos[1]] = 'O'

    print()
    for row in grid:
        print(' '.join(row))
    print()


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="wumpus",
        description="Résout le monde de Wumpus avec l'algorithme de Dijkstra.",
    )
    parser.add_argument("carte", help="Chemin vers le fichier carte (.txt)")
    parser.add_argument(
        "--visualize", "-v",
        action="store_true",
        help="Affiche la carte avec le chemin parcouru",
    )
    args = parser.parse_args()

    try:
        puits, poids, wumpus_set, pos, goal, raw_rows = parse_map(args.carte)
    except FileNotFoundError:
        sys.stderr.write(f"Erreur: Fichier '{args.carte}' introuvable.\n")
        exit(1)

    if pos == (-1, -1) or goal == (-1, -1):
        sys.stderr.write("Erreur: Départ ou Or manquant.\n")
        exit(1)

    actions_aller, wumpus_apres_aller = solve_dijkstra(pos, goal, poids, puits, wumpus_set)
    if actions_aller is None:
        exit(1)

    actions_retour, _ = solve_dijkstra(goal, pos, poids, puits, wumpus_apres_aller)
    if actions_retour is None:
        exit(1)

    print("".join(actions_aller) + 's' + "".join(actions_retour) + 'q')

    if args.visualize:
        display_path(raw_rows, actions_aller, actions_retour, pos, goal)


if __name__ == "__main__":
    main()
