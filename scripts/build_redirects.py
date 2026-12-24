"""Generate the retired GitHub Pages site's safe redirect documents."""
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://hookline.kmcpg.net"
PAGES = (
    ("index.html", "/", "fr", "Hookline a déménagé", "Continuer vers Hookline", False),
    ("en/index.html", "/en/", "en", "Hookline has moved", "Continue to Hookline", False),
    ("mentions-legales/index.html", "/mentions-legales/", "fr", "Mentions légales de Hookline", "Consulter les mentions légales", True),
    ("en/legal/index.html", "/en/legal/", "en", "Hookline legal notice", "Read the legal notice", True),
)


def main():
    for name, path, lang, title, action, legal in PAGES:
        target = SITE + path
        alt = SITE + (("/mentions-legales/" if legal else "/") if lang == "en" else ("/en/legal/" if legal else "/en/"))
        alternate_lang = "fr" if lang == "en" else "en"
        fr = (SITE + "/mentions-legales/") if legal else SITE + "/"
        en = (SITE + "/en/legal/") if legal else SITE + "/en/"
        message = "La page est désormais disponible sur notre nouveau domaine." if lang == "fr" else "This page is now available on our new domain."
        robots = "  <meta name='robots' content='noindex, follow'>\n" if legal else ""
        output = f"""<!doctype html>
<html lang="{lang}" data-destination="{path}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)}</title>
  <link rel="canonical" href="{target}">
  <link rel="alternate" hreflang="{lang}" href="{target}">
  <link rel="alternate" hreflang="{alternate_lang}" href="{alt}">
  <link rel="alternate" hreflang="x-default" href="{fr}">
{robots}  <noscript><meta http-equiv="refresh" content="0;url={target}"></noscript>
  <script src="/hookline-site/assets/redirect.js" defer></script>
</head>
<body>
  <main>
    <h1>{escape(title)}</h1>
    <p>{escape(message)}</p>
    <p><a href="{target}">{escape(action)}</a></p>
    <nav aria-label="Languages"><a lang="fr" hreflang="fr" href="{fr}">Français</a> · <a lang="en" hreflang="en" href="{en}">English</a></nav>
  </main>
</body>
</html>
"""
        (ROOT / name).write_text(output, encoding="utf-8")

    (ROOT / "404.html").write_text(f"""<!doctype html>
<html lang="fr" data-destination="legacy-path">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex, follow">
  <title>Hookline a déménagé / Hookline has moved</title>
  <script src="/hookline-site/assets/redirect.js" defer></script>
</head>
<body>
  <main>
    <h1>Hookline a déménagé</h1>
    <p>Cette adresse est désormais sur le nouveau domaine.</p>
    <p><a lang="fr" href="{SITE}/">Accueil Hookline</a> · <a lang="fr" href="{SITE}/mentions-legales/">Mentions légales</a></p>
    <h2 lang="en">Hookline has moved</h2>
    <p lang="en">This address has moved to our new domain.</p>
    <p><a lang="en" href="{SITE}/en/">Hookline home</a> · <a lang="en" href="{SITE}/en/legal/">Legal notice</a></p>
  </main>
</body>
</html>
""", encoding="utf-8")

    # Sitemap remains readable for old links but points at the canonical host.
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(sitemap.replace("https://kmcapitalgroup.github.io/hookline-site/", SITE + "/"), encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")


if __name__ == "__main__":
    main()
