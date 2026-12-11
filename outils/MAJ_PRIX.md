# Mise à jour des prix Carrefour

Les prix des ingrédients et des compléments sont dans `prix.json`, à la racine du dépôt.

- **L'appli Android** télécharge ce fichier à chaque ouverture (`raw.githubusercontent.com/0xilos/pepito-muscu/main/prix.json`) et garde la dernière version pour fonctionner hors ligne. Changer les prix ne demande donc **pas** de nouvel APK.
- **La version web (lien Claude)** ne peut pas télécharger de fichier externe : elle utilise la copie embarquée dans `web/index.html`, recopiée avec `python3 outils/embarquer_prix.py`.

## Procédure (faite chaque mois par une tâche planifiée de Claude)

1. Pour chaque entrée de `prix.json`, ouvrir `https://www.carrefour.fr/s?q=<recherche>` et relever le prix au kilo (ou au litre) du produit indiqué dans `produit`. S'il n'existe plus, prendre le produit Carrefour équivalent le moins cher (pas bio) et mettre à jour `produit`.
2. Vérifier que chaque nouveau prix reste plausible (pas plus de ±40 % d'écart avec l'ancien, sinon revérifier).
3. Pour les œufs, convertir le prix à l'œuf en prix au kilo (1 œuf ≈ 55 g).
4. Mettre `maj` à la date du jour (AAAA-MM-JJ).
5. Lancer `python3 outils/embarquer_prix.py`, puis commit et push sur `main` (`prix.json` et `web/index.html`).

Les compléments utilisent `prixKg` (poudres, dose en grammes par jour) ou `prixUnite` (gélules, dose en nombre par jour). Le coût mensuel est calculé par l'appli.
