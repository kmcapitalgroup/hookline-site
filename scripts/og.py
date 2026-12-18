#!/usr/bin/env python3
"""Rend assets/img/og-fr.png et og-en.png à partir de scripts/og.html (Playwright + Chromium).

    python3 -m http.server 8765 --directory .   # à la racine du dépôt, dans un autre terminal
    python3 scripts/og.py
"""
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
URL = 'http://localhost:8765/scripts/og.html'


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 1200, 'height': 630})
        for lang in ('fr', 'en'):
            await pg.goto(f'{URL}?lang={lang}', wait_until='networkidle')
            await pg.wait_for_timeout(300)
            await pg.screenshot(path=str(ROOT / f'assets/img/og-{lang}.png'))
        await b.close()

asyncio.run(main())
