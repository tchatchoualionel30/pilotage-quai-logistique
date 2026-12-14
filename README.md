# Point de quai de 8 h

Sur deux entrepôts simulés, le 21 décembre 2026 à 8 h, **37 lignes sont en retard de préparation**. Onze commandes échues restent sans départ. Sur les 85 commandes déjà expédiées avec échéance, 58 sont parties à l'heure, soit **68,2 %**.

<!-- guide-start -->
[Guide de démonstration de deux pages](docs/guide.pdf) · [Vue détaillée en HD](docs/detail.png) · [Résultats des 7 tests](docs/verification.md)

[![Préparation des commandes à quai](docs/synthese.png)](docs/synthese.png)
<!-- guide-end -->

## Présentation en 90 secondes

1. Décompresser le dépôt puis ouvrir `index.html`. Filtrer sur **Cergy** et consulter les quais. Choisir un quai pour afficher les commandes et leur responsable.
2. Sous **Commandes à traiter**, choisir Préparer ou Charger puis exporter la sélection.
3. Sous **Capacité et contrôles**, les 25 lignes en retard de Cergy et la cadence médiane de 10 lignes par heure donnent **5 lignes restantes après 2 heures de renfort**. Modifier la durée. Le journal explique l'écart de trois scans sur l'ensemble du lot.

## Excel

Ouvrir [Brief-Quai.xlsx](Brief-Quai.xlsx) dans Excel de bureau. Les segments **Site** et **Action** filtrent uniquement le tableau croisé sous la synthèse. Le tableau du haut conserve les deux sites pour comparaison. La feuille **Contrôles** réconcilie les 5 996 scans. Les tableaux structurés permettent de filtrer équipes, commandes et rejets.

Le classeur est une photographie du lot simulé. La requête Power Query **Priorites** agrège la table ActionsQuai dans le classeur, sans chemin externe. Pour l'afficher dans une nouvelle feuille, ouvrir Données puis Requêtes et connexions et choisir Charger dans. Le [code M](excel/Priorites.pq) reste consultable séparément.

## Reproduire sans macro

Avec Python 3.10+ dans le dossier décompressé, exécuter les deux commandes suivantes.

```sh
python -m pip install -r requirements.txt
python run.py
```

La commande relit le [classeur d'heures](data/labour.xlsx), génère les exports simulés, reconstruit les résultats CSV et HTML et joue [les sept tests](docs/tests.txt). Elle laisse le classeur de restitution intact. Les fichiers d'entrée utilisent la graine 42. Pour les tests seuls, lancer `python -m unittest discover -s tests -v`.

Le [dictionnaire](docs/dictionnaire.md) définit les règles de temps et de capacité. Le [guide Excel](docs/excel.md) précise les contrôles du classeur, la mise à jour et les limites de la macro facultative.
