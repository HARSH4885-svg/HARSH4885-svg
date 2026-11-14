#!/usr/bin/env python3
"""
Capture high-fidelity screenshots for Stage 4 (Beyond the Code: The Chessboard & Quotes)
and verify Stage 3 Tech Stack correction in both GitHub Dark and Light themes.
"""

import asyncio
from pathlib import Path
from PIL import Image
from playwright.async_api import async_playwright

ARTIFACT_DIR = Path("/home/harshvardhan/.gemini/antigravity/brain/1418b162-3995-4781-b28c-649be9e65a27")
ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

async def capture_all():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 1280, "height": 4200})

        print("Navigating to http://localhost:3456...")
        await page.emulate_media(color_scheme="dark")
        await page.goto("http://localhost:3456")
        await page.wait_for_timeout(2000)

        # Expand the collapsible details to show the move analysis
        details_el = await page.query_selector("details")
        if details_el:
            await details_el.evaluate("el => el.open = true")
            await page.wait_for_timeout(300)

        # 1. Capture Stage 4 Dark Theme (Interactive)
        print("Capturing Stage 4 Dark Interactive...")
        # Locate the Chess section
        h2_chess = await page.query_selector("h2:has-text('Beyond the Code')")
        # Find next h2 (Now Playing) to bound the clip
        h2_music = await page.query_selector("h2:has-text('Now Playing')")

        box_chess = await h2_chess.bounding_box()
        box_music = await h2_music.bounding_box()

        clip_s4 = {
            "x": 100,
            "y": max(0, box_chess["y"] - 20),
            "width": 1080,
            "height": box_music["y"] - box_chess["y"] + 10
        }

        dark_inter_path = ARTIFACT_DIR / "stage4_dark_interactive.png"
        await page.screenshot(path=str(dark_inter_path), clip=clip_s4)
        print(f"Saved: {dark_inter_path}")

        # 2. Toggle to Static SVG in Dark Mode
        toggle_btn = await page.query_selector("#chess-btn-toggle")
        await toggle_btn.click()
        await page.wait_for_timeout(500)
        
        dark_static_path = ARTIFACT_DIR / "stage4_dark_production_svg.png"
        await page.screenshot(path=str(dark_static_path), clip=clip_s4)
        print(f"Saved: {dark_static_path}")

        # Switch back to Interactive
        await toggle_btn.click()
        await page.wait_for_timeout(300)

        # 3. Switch to Light Mode
        print("Switching to GitHub Light...")
        await page.emulate_media(color_scheme="light")
        light_btn = await page.query_selector(".theme-btn:has-text('GitHub Light')")
        await light_btn.click()
        await page.wait_for_timeout(1000)

        # Re-open details if closed
        if details_el:
            await details_el.evaluate("el => el.open = true")
            await page.wait_for_timeout(300)

        box_chess_l = await h2_chess.bounding_box()
        box_music_l = await h2_music.bounding_box()
        clip_s4_l = {
            "x": 100,
            "y": max(0, box_chess_l["y"] - 20),
            "width": 1080,
            "height": box_music_l["y"] - box_chess_l["y"] + 10
        }

        light_inter_path = ARTIFACT_DIR / "stage4_light_interactive.png"
        await page.screenshot(path=str(light_inter_path), clip=clip_s4_l)
        print(f"Saved: {light_inter_path}")

        # 4. Toggle to Static SVG in Light Mode
        toggle_btn_l = await page.query_selector("#chess-btn-toggle")
        if toggle_btn_l:
            await toggle_btn_l.click()
            await page.wait_for_timeout(500)
        light_static_path = ARTIFACT_DIR / "stage4_light_production_svg.png"
        await page.screenshot(path=str(light_static_path), clip=clip_s4_l)
        print(f"Saved: {light_static_path}")

        # 5. Capture Tech Stack Section in Dark & Light to verify corrections
        h2_stack = await page.query_selector("h2:has-text('Tech Stack')")
        box_stack = await h2_stack.bounding_box()
        box_chess_cur = await h2_chess.bounding_box()
        clip_s3 = {
            "x": 100,
            "y": max(0, box_stack["y"] - 20),
            "width": 1080,
            "height": box_chess_cur["y"] - box_stack["y"] + 10
        }
        techstack_light_path = ARTIFACT_DIR / "techstack_verified_light.png"
        await page.screenshot(path=str(techstack_light_path), clip=clip_s3)

        await page.emulate_media(color_scheme="dark")
        dark_btn = await page.query_selector(".theme-btn:has-text('GitHub Dark')")
        await dark_btn.click()
        await page.wait_for_timeout(600)
        box_stack_d = await h2_stack.bounding_box()
        box_chess_d = await h2_chess.bounding_box()
        clip_s3_d = {
            "x": 100,
            "y": max(0, box_stack_d["y"] - 20),
            "width": 1080,
            "height": box_chess_d["y"] - box_stack_d["y"] + 10
        }
        techstack_dark_path = ARTIFACT_DIR / "techstack_verified_dark.png"
        await page.screenshot(path=str(techstack_dark_path), clip=clip_s3_d)
        print("Captured Tech Stack verification screenshots")

        await browser.close()

    # Stitch side-by-side images
    print("Stitching side-by-side images...")
    img_dark = Image.open(dark_inter_path)
    img_light = Image.open(light_inter_path)

    # Match heights
    target_height = min(img_dark.height, img_light.height)
    d_ratio = target_height / img_dark.height
    l_ratio = target_height / img_light.height
    w_dark = int(img_dark.width * d_ratio)
    w_light = int(img_light.width * l_ratio)

    img_dark_resized = img_dark.resize((w_dark, target_height), Image.Resampling.LANCZOS)
    img_light_resized = img_light.resize((w_light, target_height), Image.Resampling.LANCZOS)

    side_by_side = Image.new("RGB", (w_dark + w_light + 20, target_height + 60), color="#161B22")
    side_by_side.paste(img_dark_resized, (0, 60))
    side_by_side.paste(img_light_resized, (w_dark + 20, 60))

    sbs_path = ARTIFACT_DIR / "stage4_side_by_side.png"
    side_by_side.save(str(sbs_path))
    print(f"Saved side-by-side: {sbs_path}")

    # Tech stack side-by-side
    ts_d = Image.open(techstack_dark_path)
    ts_l = Image.open(techstack_light_path)
    ts_h = min(ts_d.height, ts_l.height)
    ts_d_r = ts_d.resize((int(ts_d.width * (ts_h / ts_d.height)), ts_h), Image.Resampling.LANCZOS)
    ts_l_r = ts_l.resize((int(ts_l.width * (ts_h / ts_l.height)), ts_h), Image.Resampling.LANCZOS)
    ts_sbs = Image.new("RGB", (ts_d_r.width + ts_l_r.width + 20, ts_h), color="#161B22")
    ts_sbs.paste(ts_d_r, (0, 0))
    ts_sbs.paste(ts_l_r, (ts_d_r.width + 20, 0))
    ts_sbs_path = ARTIFACT_DIR / "techstack_verified_side_by_side.png"
    ts_sbs.save(str(ts_sbs_path))
    print(f"Saved tech stack side-by-side: {ts_sbs_path}")

if __name__ == "__main__":
    asyncio.run(capture_all())
