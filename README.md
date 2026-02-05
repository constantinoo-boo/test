# MiniLang (démo)

Ce dépôt contient un mini langage de programmation en Python avec un parseur, un interpréteur, un REPL et des exemples.

## Fonctionnalités

- Variables avec `let`
- Conditions (`if` / `else`)
- Boucles `while`
- Fonctions avec `fn` et `return`
- Opérateurs arithmétiques, comparaisons et logique
- `print()` pour afficher

## Lancer un script

```bash
python main.py examples/planification.minilang
```

## Démarrer le REPL

```bash
python main.py --repl
```

## Exemples rapides

```minilang
fn add(x, y) { return x + y; }
let resultat = add(2, 3);
print(resultat);
```

## Tests

```bash
python -m unittest
```
