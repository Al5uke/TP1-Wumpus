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
python main.py carte.txt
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
