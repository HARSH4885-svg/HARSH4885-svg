#!/usr/bin/env python3
"""
Capture high-fidelity screenshots for revised Stage 4:
- Category-wise Tech Stack in Dark and Light themes
- Levitsky vs. Frank Marshall (1912) Chessboard (Interactive & Static SVG) in Dark and Light themes
- Tactical Variations 1, 2, and 3 refutations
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
        page = await browser.new_page(viewport={"width": 1280, "height": 4500})

        print("Navigating to http://localhost:3456...")
        await page.emulate_media(color_scheme="dark")
        await page.goto("http://localhost:3456")
        await page.wait_for_timeout(2000)

        # 1. Tech Stack Category-Wise (Dark)
        h2_stack = await page.query_selector("h2:has-text('Tech Stack')")
        h2_chess = await page.query_selector("h2:has-text('Beyond the Code')")
        h2_music = await page.query_selector("h2:has-text('Now Playing')")

        box_stack = await h2_stack.bounding_box()
        box_chess = await h2_chess.bounding_box()

        clip_techstack = {
            "x": 100,
            "y": max(0, box_stack["y"] - 15),
            "width": 1080,
            "height": box_chess["y"] - box_stack["y"] + 5
        }
        ts_dark_path = ARTIFACT_DIR / "techstack_categories_dark.png"
        await page.screenshot(path=str(ts_dark_path), clip=clip_techstack)
        print(f"Saved: {ts_dark_path}")

        # Expand details for chess section
        details_el = await page.query_selector("details")
        if details_el:
            await details_el.evaluate("el => el.open = true")
            await page.wait_for_timeout(400)

        box_chess_exp = await h2_chess.bounding_box()
        box_music_exp = await h2_music.bounding_box()

        clip_s4 = {
            "x": 100,
            "y": max(0, box_chess_exp["y"] - 20),
            "width": 1080,
            "height": box_music_exp["y"] - box_chess_exp["y"] + 10
        }

        # 2. Stage 4 Dark Interactive
        dark_inter_path = ARTIFACT_DIR / "stage4_marshall_dark_interactive.png"
        await page.screenshot(path=str(dark_inter_path), clip=clip_s4)
        print(f"Saved: {dark_inter_path}")

        # 3. Stage 4 Dark Static SVG
        toggle_btn = await page.query_selector("#chess-btn-toggle")
        if toggle_btn:
            await toggle_btn.click()
            await page.wait_for_timeout(500)
        dark_static_path = ARTIFACT_DIR / "stage4_marshall_dark_static.png"
        await page.screenshot(path=str(dark_static_path), clip=clip_s4)
        print(f"Saved: {dark_static_path}")

        # Switch back to interactive
        if toggle_btn:
            await toggle_btn.click()
            await page.wait_for_timeout(300)

        # 4. Capture Tactical Variations
        # Var 1
        btn_v1 = await page.query_selector("#chess-btn-var1")
        if btn_v1:
            await btn_v1.click()
            await page.wait_for_timeout(900)
            board_widget = await page.query_selector(".chess-widget-casing")
            box_bw = await board_widget.bounding_box()
            await page.screenshot(path=str(ARTIFACT_DIR / "variation_1_hxg3.png"), clip=box_bw)

        # Var 2
        btn_reset = await page.query_selector("#chess-btn-reset")
        btn_v2 = await page.query_selector("#chess-btn-var2")
        if btn_reset and btn_v2:
            await btn_reset.click()
            await page.wait_for_timeout(400)
            await btn_v2.click()
            await page.wait_for_timeout(1600)
            await page.screenshot(path=str(ARTIFACT_DIR / "variation_2_fxg3.png"), clip=box_bw)

        # Var 3
        btn_v3 = await page.query_selector("#chess-btn-var3")
        if btn_reset and btn_v3:
            await btn_reset.click()
            await page.wait_for_timeout(400)
            await btn_v3.click()
            await page.wait_for_timeout(1600)
            await page.screenshot(path=str(ARTIFACT_DIR / "variation_3_Qxg3.png"), clip=box_bw)

        # Reset back to main
        if btn_reset:
            await btn_reset.click()
            await page.wait_for_timeout(400)

        # 5. Switch to Light Mode
        print("Switching to GitHub Light...")
        await page.emulate_media(color_scheme="light")
        light_btn = await page.query_selector(".theme-btn:has-text('GitHub Light')")
        await light_btn.click()
        await page.wait_for_timeout(1000)

        # Re-open details
        if details_el:
            await details_el.evaluate("el => el.open = true")
            await page.wait_for_timeout(400)

        # Tech stack light
        box_stack_l = await h2_stack.bounding_box()
        box_chess_l = await h2_chess.bounding_box()
        clip_ts_l = {
            "x": 100,
            "y": max(0, box_stack_l["y"] - 15),
            "width": 1080,
            "height": box_chess_l["y"] - box_stack_l["y"] + 5
        }
        ts_light_path = ARTIFACT_DIR / "techstack_categories_light.png"
        await page.screenshot(path=str(ts_light_path), clip=clip_ts_l)
        print(f"Saved: {ts_light_path}")

        # Stage 4 Light Interactive
        box_chess_exp_l = await h2_chess.bounding_box()
        box_music_exp_l = await h2_music.bounding_box()
        clip_s4_l = {
            "x": 100,
            "y": max(0, box_chess_exp_l["y"] - 20),
            "width": 1080,
            "height": box_music_exp_l["y"] - box_chess_exp_l["y"] + 10
        }
        light_inter_path = ARTIFACT_DIR / "stage4_marshall_light_interactive.png"
        await page.screenshot(path=str(light_inter_path), clip=clip_s4_l)
        print(f"Saved: {light_inter_path}")

        # Stage 4 Light Static SVG
        toggle_btn_l = await page.query_selector("#chess-btn-toggle")
        if toggle_btn_l:
            await toggle_btn_l.click()
            await page.wait_for_timeout(500)
        light_static_path = ARTIFACT_DIR / "stage4_marshall_light_static.png"
        await page.screenshot(path=str(light_static_path), clip=clip_s4_l)
        print(f"Saved: {light_static_path}")

        await browser.close()

    # Stitch side-by-side images
    print("Stitching side-by-side images...")
    # 1. Tech stack side-by-side
    im_tsd = Image.open(ts_dark_path)
    im_tsl = Image.open(ts_light_path)
    h_ts = min(im_tsd.height, im_tsl.height)
    w_tsd = int(im_tsd.width * (h_ts / im_tsd.height))
    w_tsl = int(im_tsl.width * (h_ts / im_tsl.height))
    ts_sbs = Image.new("RGB", (w_tsd + w_tsl + 20, h_ts), color="#161B22")
    ts_sbs.paste(im_tsd.resize((w_tsd, h_ts), Image.Resampling.LANCZOS), (0, 0))
    ts_sbs.paste(im_tsl.resize((w_tsl, h_ts), Image.Resampling.LANCZOS), (w_tsd + 20, 0))
    ts_sbs_path = ARTIFACT_DIR / "techstack_categories_side_by_side.png"
    ts_sbs.save(str(ts_sbs_path))
    print(f"Saved: {ts_sbs_path}")

    # 2. Stage 4 Interactive side-by-side
    im_s4d = Image.open(dark_inter_path)
    im_s4l = Image.open(light_inter_path)
    h_s4 = min(im_s4d.height, im_s4l.height)
    w_s4d = int(im_s4d.width * (h_s4 / im_s4d.height))
    w_s4l = int(im_s4l.width * (h_s4 / im_s4l.height))
    s4_sbs = Image.new("RGB", (w_s4d + w_s4l + 20, h_s4), color="#161B22")
    s4_sbs.paste(im_s4d.resize((w_s4d, h_s4), Image.Resampling.LANCZOS), (0, 0))
    s4_sbs.paste(im_s4l.resize((w_s4l, h_s4), Image.Resampling.LANCZOS), (w_s4d + 20, 0))
    s4_sbs_path = ARTIFACT_DIR / "stage4_marshall_interactive_side_by_side.png"
    s4_sbs.save(str(s4_sbs_path))
    print(f"Saved: {s4_sbs_path}")

    # 3. Stage 4 Static SVG side-by-side
    im_std = Image.open(dark_static_path)
    im_stl = Image.open(light_static_path)
    h_st = min(im_std.height, im_stl.height)
    w_std = int(im_std.width * (h_st / im_std.height))
    w_stl = int(im_stl.width * (h_st / im_stl.height))
    st_sbs = Image.new("RGB", (w_std + w_stl + 20, h_st), color="#161B22")
    st_sbs.paste(im_std.resize((w_std, h_st), Image.Resampling.LANCZOS), (0, 0))
    st_sbs.paste(im_stl.resize((w_stl, h_st), Image.Resampling.LANCZOS), (w_std + 20, 0))
    st_sbs_path = ARTIFACT_DIR / "stage4_marshall_static_side_by_side.png"
    st_sbs.save(str(st_sbs_path))
    print(f"Saved: {st_sbs_path}")

if __name__ == "__main__":
    asyncio.run(capture_all())
