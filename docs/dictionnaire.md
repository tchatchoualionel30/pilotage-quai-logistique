# Dictionnaire des données et hypothèses

Tout est simulé en heure locale française. Le jeu couvre le 1er au 21 décembre 2026, sur deux sites fictifs. L'arrêté est fixé au 21 décembre à 8 h.

| Fichier | Grain et règles |
|---|---|
| orders.csv | Identifiant commande unique, site, créneau, jour de vague, échéance ISO sla et volume en lignes. |
| scans.csv | Un event_id par scan, horodatage ts, statut, quai et commande associée. La séquence source est volontairement mélangée. |
| shifts.csv | Début et fin des deux créneaux. La vague de nuit peut se terminer le lendemain. |
| labour.xlsx | Une ligne par site, équipe et date. Heures réellement travaillées et heures encore disponibles. Le fichier labour_controle.csv permet de comparer ce classeur à la simulation indépendante des heures. |

## Temps et volumes

La journée opérationnelle part à 4 h. Le jour du départ est calculé en retranchant quatre heures à l'horodatage. Le jour de la vague affectée reste la clé du rapport de charge. Le premier départ est retenu pour la ponctualité. Le dernier scan valide détermine le statut affiché.

La ponctualité est le nombre de départs au plus tard à l'échéance divisé par les expéditions avec échéance. Une commande due est une commande sans départ dont l'heure limite est atteinte. Une commande préparée mais non chargée reste due sans contribuer au retard de préparation.

La productivité mesure les lignes préparées par heure travaillée. Chaque ligne représente une unité de préparation. La cadence est la médiane des cadences journalières antérieures du même site et du même créneau, arrondie au dixième. Sans historique, elle reste indisponible. La capacité arrondie par défaut vaut heures restantes multipliées par cadence. Le simulateur affecte exclusivement le renfort au retard existant. Il ignore les futures arrivées et suppose le donneur disponible.

## Contrôle

Les fichiers exports/commandes.csv, actions.csv et synthese.csv conservent le détail des 2 000 commandes, les seules commandes ouvertes et les totaux journaliers. Le contrôle réconcilie les scans acceptés, les identifiants déjà vus et les autres anomalies. L'ordre des contrôles est doublon, commande absente, horodatage et statut. Les scans rejetés figurent dans anomalies.csv.
