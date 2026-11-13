#!/usr/bin/env python3
import os
import sys
import io
from PIL import Image
from playwright.sync_api import sync_playwright

def capture_both(artifact_dir):
    os.makedirs(artifact_dir, exist_ok=True)
    dark_header_path = os.path.join(artifact_dir, "header_dark_preview.png")
    light_header_path = os.path.join(artifact_dir, "header_light_preview.png")
    dark_about_path = os.path.join(artifact_dir, "about_dark_preview.png")
    light_about_path = os.path.join(artifact_dir, "about_light_preview.png")

    with sync_playwright() as p:
        browser = p.chromium.launch()
        
        # 1. Capture Dark Theme
        c1 = browser.new_context(viewport={"width": 1280, "height": 1300}, color_scheme="dark")
        p1 = c1.new_page()
        p1.goto("http://localhost:3456")
        p1.wait_for_selector("#content img")
        p1.evaluate("setTheme('dark')")
        p1.wait_for_timeout(3500)
        p1.wait_for_function("""() => {
            const imgs = Array.from(document.querySelectorAll('#content img'));
            return imgs.length > 0 && imgs.every(img => img.complete);
        }""", timeout=15000)
        shot1 = p1.screenshot()
        im1 = Image.open(io.BytesIO(shot1))
        # Crop Header (0 to 560)
        im1.crop((0, 0, 1280, 560)).save(dark_header_path)
        # Crop About Me section (from divider down through about table: roughly 470 to 1050)
        im1.crop((0, 470, 1280, 1060)).save(dark_about_path)
        print(f"📸 Saved dark about: {dark_about_path}")
        c1.close()

        # 2. Capture Light Theme
        c2 = browser.new_context(viewport={"width": 1280, "height": 1300}, color_scheme="light")
        p2 = c2.new_page()
        p2.goto("http://localhost:3456")
        p2.wait_for_selector("#content img")
        p2.evaluate("setTheme('light')")
        p2.wait_for_timeout(3500)
        p2.wait_for_function("""() => {
            const imgs = Array.from(document.querySelectorAll('#content img'));
            return imgs.length > 0 && imgs.every(img => img.complete);
        }""", timeout=15000)
        shot2 = p2.screenshot()
        im2 = Image.open(io.BytesIO(shot2))
        # Crop Header
        im2.crop((0, 0, 1280, 560)).save(light_header_path)
        # Crop About Me section
        im2.crop((0, 470, 1280, 1060)).save(light_about_path)
        print(f"📸 Saved light about: {light_about_path}")
        c2.close()

        browser.close()

if __name__ == "__main__":
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "/home/harshvardhan/.gemini/antigravity/brain/1418b162-3995-4781-b28c-649be9e65a27"
    capture_both(out_dir)
