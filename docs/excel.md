# Exploitation dans Excel

Le classeur principal ne contient aucune macro. L'ouverture du fichier de référence dans Excel de bureau a permis de relire un tableau croisé dynamique, deux segments et une requête. Le total de retard du tableau croisé vaut 37 puis 25 avec Cergy seul. Le moteur Power Query et la macro optionnelle restent à tester dans l'environnement de destination.

Le rapport repose sur une photographie. Pour remplacer cette photographie, conserver une copie du classeur et la structure des tableaux. Charger les lignes de `exports/actions.csv` dans ActionsQuai dans l'ordre commande, site, quai, heure du SLA, reste, retard, due, action et responsable. Charger les colonnes de synthèse par équipe dans Historique selon les libellés, vérifier les bornes des formules du Brief en cas de changement du nombre de journées et contrôler la date en C10. Remplacer les quatre compteurs de Contrôles par les valeurs de `exports/controle.csv` et les rejets par la liste actualisée. Actualiser le tableau croisé puis rapprocher le total non filtré du retard avec Brief!C8.

## Export facultatif avec VBA

La page HTML et le fichier `exports/actions.csv` fonctionnent sans VBA. Si l'environnement autorise du VBA vérifié, travailler dans une copie .xlsm à la racine du dépôt. Examiner [le module](../excel/BriefQuai.bas), le faire valider selon les règles de l'organisation puis l'importer dans cette copie. Lancer manuellement ExporterBrief. Ne modifier aucun réglage de sécurité.

La procédure vérifie la présence des quatre fichiers, demande une actualisation, attend les requêtes, recalcule et compare les totaux de contrôle. Elle inscrit l'issue dans journal_quai.log. En cas de succès, elle enregistre la table complète des actions dans un fichier CSV local horodaté, sans appliquer les segments. Elle ne régénère pas les données Python et ne vérifie pas la fraîcheur d'une photographie antérieure. Le test d'absence de source est automatisé dans le chemin Python. Pour le vérifier en VBA, utiliser une copie de travail sans le classeur d'heures et confirmer l'absence de nouvelle sortie.
