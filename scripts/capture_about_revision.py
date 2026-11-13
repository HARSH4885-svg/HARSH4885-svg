#!/usr/bin/env python3
import os
import sys
import io
from PIL import Image
from playwright.sync_api import sync_playwright

def capture_revision(artifact_dir):
    os.makedirs(artifact_dir, exist_ok=True)
    dark_about_path = os.path.join(artifact_dir, "about_dark_preview.png")
    light_about_path = os.path.join(artifact_dir, "about_light_preview.png")
    dark_illust_path = os.path.join(artifact_dir, "about_illustration_dark.png")
    light_illust_path = os.path.join(artifact_dir, "about_illustration_light.png")
    side_by_side_path = os.path.join(artifact_dir, "about_illustrations_side_by_side.png")

    assets_dir = "/home/harshvardhan/.gemini/antigravity/scratch/chess-profile/assets"

    with sync_playwright() as p:
        browser = p.chromium.launch()
        
        # 1. Capture standalone dark SVG
        page = browser.new_page(viewport={"width": 460, "height": 330})
        page.goto(f"file://{assets_dir}/about-illustration-dark.svg")
        shot_dark = page.screenshot()
        Image.open(io.BytesIO(shot_dark)).save(dark_illust_path)
        print(f"📸 Saved dark illustration: {dark_illust_path}")

        # 2. Capture standalone light SVG
        page.goto(f"file://{assets_dir}/about-illustration-light.svg")
        shot_light = page.screenshot()
        Image.open(io.BytesIO(shot_light)).save(light_illust_path)
        print(f"📸 Saved light illustration: {light_illust_path}")

        # 3. Create side-by-side composite
        im_dark = Image.open(dark_illust_path)
        im_light = Image.open(light_illust_path)
        total_w = im_dark.width + im_light.width + 20
        total_h = max(im_dark.height, im_light.height)
        composite = Image.new("RGBA", (total_w, total_h), (20, 20, 20, 255))
        composite.paste(im_dark, (0, 0))
        composite.paste(im_light, (im_dark.width + 20, 0))
        composite.save(side_by_side_path)
        print(f"📸 Saved side-by-side: {side_by_side_path}")
        page.close()

        # 4. Capture About Me Section in Dark Theme (from preview server)
        c1 = browser.new_context(viewport={"width": 1280, "height": 1300}, color_scheme="dark")
        p1 = c1.new_page()
        p1.goto("http://localhost:3456")
        p1.wait_for_selector("#content img")
        p1.evaluate("setTheme('dark')")
        p1.wait_for_timeout(3500)
        shot1 = p1.screenshot()
        im1 = Image.open(io.BytesIO(shot1))
        # Crop About Me section (from divider down through about table: roughly 470 to 1060)
        im1.crop((0, 470, 1280, 1070)).save(dark_about_path)
        print(f"📸 Saved dark about section: {dark_about_path}")
        c1.close()

        # 5. Capture About Me Section in Light Theme (from preview server)
        c2 = browser.new_context(viewport={"width": 1280, "height": 1300}, color_scheme="light")
        p2 = c2.new_page()
        p2.goto("http://localhost:3456")
        p2.wait_for_selector("#content img")
        p2.evaluate("setTheme('light')")
        p2.wait_for_timeout(3500)
        shot2 = p2.screenshot()
        im2 = Image.open(io.BytesIO(shot2))
        im2.crop((0, 470, 1280, 1070)).save(light_about_path)
        print(f"📸 Saved light about section: {light_about_path}")
        c2.close()

        browser.close()

if __name__ == "__main__":
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "/home/harshvardhan/.gemini/antigravity/brain/1418b162-3995-4781-b28c-649be9e65a27"
    capture_revision(out_dir)
