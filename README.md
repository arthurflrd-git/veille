# Veille informatique

Site statique qui affiche une veille informatique du soir et une alerte sécurité hebdomadaire.

- `index.html`, `style.css`, `appli.js` : le site, sans dépendance externe.
- `donnees/` : les news, un fichier par mois, et `index.json` qui liste les rubriques et les jours publiés.
- `outils/ajouter.py` : vérifie une édition puis l'ajoute aux données.

Pour ajouter une rubrique au menu, ajoute-la à la liste `rubriques` de `donnees/index.json`.

Ce site est public : ne rien y mettre de personnel ni de commercial (clients, devis, stock).

Police Sofia Sans, sous licence OFL (`polices/LICENCE-OFL.txt`).
