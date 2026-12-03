#!/usr/bin/env python3
"""Render PNG images of a page's sections for Framer, LinkedIn or slides.

  pip install playwright && python3 -m playwright install chromium
  python3 scripts/render_images.py                 # every <section> of index.html
  python3 scripts/render_images.py --width 1920    # wider images

Writes images/section-01.png, section-02.png, ... in light mode.
"""
import argparse, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent

ap = argparse.ArgumentParser()
ap.add_argument("--page", default="index.html")
ap.add_argument("--width", type=int, default=1440)
ap.add_argument("--scale", type=float, default=2)
a = ap.parse_args()

out = ROOT / "images"
out.mkdir(exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": a.width, "height": 900}, device_scale_factor=a.scale,
                    color_scheme="light")
    pg.goto((ROOT / a.page).as_uri())
    pg.wait_for_timeout(800)
    for i, s in enumerate(pg.query_selector_all("section"), 1):
        f = out / f"section-{i:02d}.png"
        s.screenshot(path=str(f))
        print("wrote", f.relative_to(ROOT))
    b.close()
