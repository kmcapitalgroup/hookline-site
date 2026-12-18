# hookline-site

Site public de **Hookline**, l’éditeur vidéo et studio live piloté à la voix et par les agents IA (KM Capital Group).
Site statique (HTML, CSS, JS sans dépendance), servi tel quel par GitHub Pages : aucune étape de build.

- Français : `/` — anglais : `/en/` (pages séparées, `hreflang`, sitemap avec alternates).
- Les visiteurs dont le navigateur n’est pas en français sont envoyés sur `/en/`, sauf s’ils ont choisi une langue (lien FR/EN).

## Publier avec GitHub Pages

1. Pousser la branche `main`.
2. Sur GitHub : **Settings → Pages → Build and deployment → Source : Deploy from a branch**, branche **`main`**, dossier **`/ (root)`**, puis **Save**.
3. Le site est en ligne après une minute environ sur `https://kmcapitalgroup.github.io/hookline-site/`.

Domaine personnalisé (plus tard) : ajouter un fichier `CNAME` contenant le domaine, le déclarer dans **Settings → Pages → Custom domain**, puis changer `SITE` et `BASE_PATH` (`'/'`) dans `scripts/build.py` et relancer le script.

## Réglages

`assets/config.js` est le seul fichier à modifier pour changer de serveur :

```js
window.HOOKLINE_CONFIG = {
  API_BASE: 'https://kmcpg.net',                     // API des licences et téléchargements
  PRODUCT_URL: 'https://kmcpg.net/produits/hookline' // licences payantes
};
```

## Licence gratuite et téléchargement (API kmcpg.net)

- `GET {API_BASE}/api/v1/products/hookline` → `free_quota`, `free_remaining` (ou `null` si illimité) : compteur « N licences Fondateur gratuites restantes sur Q » et barre de progression. Serveur injoignable : « places limitées », sans chiffre.
- `POST {API_BASE}/api/v1/products/hookline/download` avec `{platform: "mac"|"win", lang: "fr"|"en", website: ""}` (`website` est un piège à robots, toujours vide). Aucun e-mail n’est demandé ni envoyé : l’inscription et la licence Fondateur se font ensuite dans l’app, qui parle à kmcpg.net.
  - `200` → `download_url` (https, uniquement sur le domaine de `API_BASE`) : le téléchargement démarre aussitôt sur la page, le fichier (la release publiée sur kmcpg.net depuis le back-office) vient de kmcpg.net ; `free_remaining` en plus ;
  - `404 platform_unavailable` → « Windows alpha bientôt » ;
  - `422` → erreur sur `errors.platform` ; `429` → trop de tentatives.
- Licences Fondateur épuisées (`free_remaining: 0`) : le formulaire reste, avec l’encart des licences payantes (lien vers `PRODUCT_URL`).

Le serveur doit autoriser l’origine du site en CORS (`https://kmcapitalgroup.github.io`, puis le domaine choisi) pour ces deux routes.

### Démo sans serveur

Ajouter à l’adresse : `?mock=open` (117 licences restantes sur 300, macOS réussit, Windows répond « bientôt »), `?mock=full` (complet) ou `?mock=error` (serveur injoignable).

## Modifier les textes

Les pages `index.html`, `en/index.html`, `mentions-legales/`, `en/legal/`, `404.html`, `sitemap.xml` et `robots.txt` sont générées par :

```bash
python3 scripts/build.py
```

Textes FR et EN : dictionnaires `FR` et `EN` dans `scripts/build.py` ; structure : `scripts/template.html`. Images de partage : `scripts/og.html`, rendues en PNG par `scripts/og.py` (Playwright).

## Contenu

- Captures et vidéos : vraies captures de l’app, reprises de `docs/media/` du dépôt `hookline` (converties en WebP / MP4).
- Film de présentation (section « Hookline en 55 secondes ») : `assets/media/promo-fr.mp4` et `promo-en.mp4` (1280×720, H.264, environ 5 Mo) avec leurs affiches WebP. Lecture muette quand il est à l’écran, chargé seulement à ce moment-là, rien d’automatique si le mouvement est réduit ; « Regarder avec le son » repart du début avec le son. Les masters 1080p et 9:16 ne sont pas dans le dépôt.
- Polices Inter et Inter Tight (SIL OFL 1.1, voir `assets/fonts/`), hébergées sur le site : aucun appel à un service tiers, aucun cookie, aucune mesure d’audience.
- `mentions-legales/` : page provisoire, informations légales à compléter.
