# Veille informatique

Site statique qui affiche une veille informatique du soir et une alerte sécurité hebdomadaire.

- `index.html`, `style.css`, `appli.js` : le site, sans dépendance externe.
- `donnees/` : les news, un fichier par mois, et `index.json` qui liste les rubriques et les jours publiés.
- `outils/ajouter.py` : vérifie une édition puis l'ajoute aux données.

- `images/news/` : une illustration originale par news, faite avec `outils/dessin.py`. Les autres fichiers de `images/` servent de secours, par thème.

Pour ajouter un onglet au menu, ajoute-le à la liste `onglets` de `donnees/index.json`, avec les thèmes qu'il regroupe.

Ce site est public : ne rien y mettre de personnel ni de commercial (clients, devis, stock).

Polices Sofia Sans et Literata, sous licence OFL (voir `polices/`).
