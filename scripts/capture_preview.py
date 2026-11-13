#!/usr/bin/env python3
import os
import sys
import io
from PIL import Image
from playwright.sync_api import sync_playwright

def capture_both(artifact_dir):
    os.makedirs(artifact_dir, exist_ok=True)
    dark_path = os.path.join(artifact_dir, "header_dark_preview.png")
    light_path = os.path.join(artifact_dir, "header_light_preview.png")

    with sync_playwright() as p:
        browser = p.chromium.launch()
        
        # 1. Capture Dark Theme
        context_dark = browser.new_context(viewport={"width": 1280, "height": 900}, color_scheme="dark")
        page_dark = context_dark.new_page()
        page_dark.goto("http://localhost:3456")
        page_dark.wait_for_selector("#content img", timeout=5000)
        page_dark.evaluate("setTheme('dark')")
        page_dark.wait_for_timeout(1500)
        page_dark.wait_for_function("""() => {
            const imgs = Array.from(document.querySelectorAll('#content img'));
            return imgs.length > 0 && imgs.every(img => img.complete);
        }""", timeout=15000)
        shot_dark = page_dark.screenshot()
        im_dark = Image.open(io.BytesIO(shot_dark))
        im_dark.crop((0, 0, im_dark.size[0], min(560, im_dark.size[1]))).save(dark_path)
        print(f"📸 Captured dark preview: {dark_path}")
        context_dark.close()

        # 2. Capture Light Theme
        context_light = browser.new_context(viewport={"width": 1280, "height": 900}, color_scheme="light")
        page_light = context_light.new_page()
        page_light.goto("http://localhost:3456")
        page_light.wait_for_selector("#content img", timeout=5000)
        page_light.evaluate("setTheme('light')")
        page_light.wait_for_timeout(1500)
        page_light.wait_for_function("""() => {
            const imgs = Array.from(document.querySelectorAll('#content img'));
            return imgs.length > 0 && imgs.every(img => img.complete);
        }""", timeout=15000)
        shot_light = page_light.screenshot()
        im_light = Image.open(io.BytesIO(shot_light))
        im_light.crop((0, 0, im_light.size[0], min(560, im_light.size[1]))).save(light_path)
        print(f"📸 Captured light preview: {light_path}")
        context_light.close()

        browser.close()

if __name__ == "__main__":
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "/home/harshvardhan/.gemini/antigravity/brain/1418b162-3995-4781-b28c-649be9e65a27"
    capture_both(out_dir)
