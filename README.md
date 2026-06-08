# TP1 — Monde de Wumpus (Dijkstra)

Résolution du problème du **Monde de Wumpus** avec l'algorithme de **Dijkstra**.

## Problème

Un agent doit naviguer sur une grille pour ramasser de l'or (`O`) et revenir à sa position de départ (`.`), en évitant :
- `P` — Puits (case interdite)
- `W` — Wumpus (monstre bloquant, peut être tué avec une flèche)
- Chiffres (`1`–`9`) — Cases avec un coût de déplacement

## Solution

L'algorithme Dijkstra explore les états `(ligne, colonne, ensemble_wumpus_vivants)`.  
Le chemin aller puis le chemin retour sont calculés séparément.

### Format de sortie

```
<chemin_aller>s<chemin_retour>q
```

- `h/b/g/d` — déplacement (haut/bas/gauche/droite)
- `H/B/G/D` — tir de flèche dans la direction correspondante
- `s` — ramassage de l'or
- `q` — fin

## Utilisation

```bash
# Résoudre une carte
python main.py carte.txt

# Résoudre et afficher le chemin sur la carte
python main.py carte.txt --visualize

# Afficher l'aide
python main.py --help
```

Exemple de visualisation pour `carte.txt` :

```
. 2 P 1
↑ ← 9 P
W O P 1
1 3 2 5
```

Les flèches `↑ ↓ ← →` indiquent les déplacements, `⇑ ⇓ ⇐ ⇒` les tirs de flèches.

## Tests

```bash
pip install pytest
pytest tests/ -v
```

## Cartes de test

| Fichier    | Description                        |
|------------|------------------------------------|
| carte.txt  | Carte basique avec Wumpus          |
| carte2.txt | Plusieurs Wumpus, puits centraux   |
| carte3.txt | Wumpus en ligne                    |
| carte4.txt | Labyrinthe de puits                |
| carte5.txt | Wumpus avec coûts élevés           |
| carte6.txt | Grande carte avec rangée de Wumpus |
| carte7.txt | Carte mixte puits/Wumpus           |
