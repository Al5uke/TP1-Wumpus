#!/usr/bin/env python3
import sys
import heapq
import itertools

# Coût d'une flèche pour tuer un Wumpus
ARROW_COST = 10**50

def get_arrow_impact(r, c, dr, dc, rows, cols, wumpus_set):
    killed = set()
    curr_r, curr_c = r + dr, c + dc
    
    # La flèche continue tant qu'elle est dans la carte
    while 0 <= curr_r < rows and 0 <= curr_c < cols:
        if (curr_r, curr_c) in wumpus_set:
            killed.add((curr_r, curr_c))
        curr_r += dr
        curr_c += dc
        
    return killed

def solve_dijkstra(start_pos, goal_pos, poids, puits, initial_wumpus_set):
    rows = len(poids)
    cols = len(poids[0])
    
    start_r, start_c = start_pos
    goal_r, goal_c = goal_pos
    
    # État initial : Position + Ensemble des Wumpus vivants
    start_wumpus = frozenset(initial_wumpus_set)
    start_state = (start_r, start_c, start_wumpus)
    
    # File de priorité : (coût, compteur, r, c, wumpus_frozen)
    counter = itertools.count() 
    pq = [(0, next(counter), start_r, start_c, start_wumpus)]
    
    # Pour reconstruire le chemin : state -> (parent_state, action_string)
    parent_map = {}
    
    # Coûts minimums trouvés pour chaque état
    min_costs = {start_state: 0}
    
    # Set des états visités
    visited = set()
    
    while pq:
        cost, _, r, c, wumpus = heapq.heappop(pq)
        state = (r, c, wumpus)
    
        if (r, c) == (goal_r, goal_c):
            path_actions = []
            curr = state
            while curr in parent_map:
                prev, act = parent_map[curr]
                path_actions.append(act)
                curr = prev
            return reversed(path_actions), wumpus
        
        if state in visited:
            continue
        visited.add(state)
        
        directions = [(-1, 0, 'h', 'H'), (1, 0, 'b', 'B'), (0, -1, 'g', 'G'), (0, 1, 'd', 'D')]
        
        for dr, dc, m_char, s_char in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                # On ne peut avancer que s'il n'y a pas de puits et pas de Wumpus vivant
                if not puits[nr][nc] and (nr, nc) not in wumpus:
                    new_cost = cost + poids[nr][nc]
                    new_state = (nr, nc, wumpus) # Le set Wumpus ne change pas
                    
                    if new_state not in min_costs or new_cost < min_costs[new_state]:
                        min_costs[new_state] = new_cost
                        heapq.heappush(pq, (new_cost, next(counter), nr, nc, wumpus))
                        parent_map[new_state] = (state, m_char)

            # On simule le tir pour voir s'il tue quelque chose
            killed_wumpus = get_arrow_impact(r, c, dr, dc, rows, cols, wumpus)
            
            if killed_wumpus:
                # On retire les morts de l'ensemble
                new_wumpus = set(wumpus) - killed_wumpus
                new_wumpus_frozen = frozenset(new_wumpus)
                new_cost = cost + ARROW_COST
                
                # L'état change mais on reste sur la même case (r,c)
                new_state = (r, c, new_wumpus_frozen)
                
                if new_state not in min_costs or new_cost < min_costs[new_state]:
                    min_costs[new_state] = new_cost
                    heapq.heappush(pq, (new_cost, next(counter), r, c, new_wumpus_frozen))
                    parent_map[new_state] = (state, s_char)

    return None, None


if len(sys.argv) != 2:
    print(f"Utilisation: {sys.argv[0]} carte.txt", file=sys.stderr)
    exit(1)

puits = []
poids = []
wumpus_set_initial = set() 
pos_col = -1
pos_line = -1
OR_col = -1
OR_line = -1

try:
    with open(sys.argv[1], "r") as file:
        for r, line in enumerate(file):
            row_puits = []
            row_poids = []
            line = line.strip() 
            if not line: continue
            for c, char in enumerate(line):
                if char == '.':
                    if pos_col != -1: sys.stderr.write("Erreur: Multiple départs.\n"); exit(1)
                    row_puits.append(False); row_poids.append(0)
                    pos_col = c; pos_line = r
                elif char == 'O':
                    if OR_col != -1: sys.stderr.write("Erreur: Multiple or.\n"); exit(1)
                    row_puits.append(False); row_poids.append(0)
                    OR_col = c; OR_line = r
                elif char == 'W':
                    wumpus_set_initial.add((r, c))
                    row_puits.append(False); row_poids.append(0)
                elif char == 'P':
                    row_puits.append(True); row_poids.append(0)
                elif '0' <= char <= '9':
                    row_puits.append(False); row_poids.append(int(char))
                else:
                    sys.stderr.write(f"Erreur: Caractère '{char}' inconnu.\n"); exit(1)
            puits.append(row_puits); poids.append(row_poids)

except FileNotFoundError:
    sys.stderr.write(f"Erreur: Fichier '{sys.argv[1]}' introuvable.\n"); exit(1)

if pos_col == -1 or OR_col == -1:
    sys.stderr.write("Erreur: Départ ou Or manquant.\n"); exit(1)

# 1. Aller
result_aller = solve_dijkstra((pos_line, pos_col), (OR_line, OR_col), poids, puits, wumpus_set_initial)
actions_aller, wumpus_apres_aller = result_aller

if actions_aller is None:
    exit(1)

# 2. Retour
result_retour = solve_dijkstra((OR_line, OR_col), (pos_line, pos_col), poids, puits, wumpus_apres_aller)
actions_retour, _ = result_retour

if actions_retour is None:
    exit(1)

# 3. Sortie formatée pour Verif
print("".join(actions_aller) + 's' + "".join(actions_retour) + 'q')