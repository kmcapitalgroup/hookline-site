# Hookline — ancienne adresse GitHub Pages

Le site de Hookline est désormais hébergé par l'application KMCPG Laravel Cloud :
**https://hookline.kmcpg.net/** (code : `kmcapitalgroup/kmcapital`).
Ce dépôt conserve les anciennes adresses publiques et redirige vers le vrai site.
Ne pas configurer de CNAME GitHub Pages ni déplacer le domaine : il est déjà
servi par KMCPG.

## Redirections

- `/hookline-site/` → `https://hookline.kmcpg.net/`
- `/hookline-site/en/` → `https://hookline.kmcpg.net/en/`
- `/hookline-site/mentions-legales/` → `https://hookline.kmcpg.net/mentions-legales/`
- `/hookline-site/en/legal/` → `https://hookline.kmcpg.net/en/legal/`

Les paramètres et ancres existants (ex. `?campaign=test#telecharger` ou
`#tarifs`) sont reproduits par le script de redirection. GitHub Pages étant
un hébergement statique, il ne permet pas de produire une vraie réponse HTTP
301 pour ces pages. La destination est fixée au domaine Hookline, même sur la
page 404. Sans JavaScript, les pages connues ont une redirection HTML et un lien
de secours, mais ne peuvent pas lire et recopier dynamiquement les paramètres
et ancres ; la 404 offre des liens FR/EN et légaux accessibles. Les fichiers
assets historiques restent en place afin de préserver les liens directs.

Le fichier robots.txt pointe vers le sitemap canonique du nouveau site.
L'API licences/téléchargements est toujours sur https://kmcpg.net et ne
requiert aucune opération sur ce dépôt.

## Maintenance

`python3 scripts/build_redirects.py` reproduit les pages de transition.
L'ancien script `scripts/build.py` délègue à ce générateur afin d'éviter de
republier accidentellement l'ancienne landing. Les sources historiques et
assets sont conservés dans le dépôt et son historique. Toute nouvelle
évolution de la landing doit être faite dans le dépôt KMCPG.

Tests locaux : `node --test scripts/test_redirects.cjs` (sans réseau).
