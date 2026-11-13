# 🏰 HARSH4885-svg Profile — Setup Guide

## Overview

This guide walks you through activating all dynamic features of your chess-themed GitHub profile.

The profile is engineered with **zero external API dependencies or credential requirements**:
* **Now Playing:** Displays a permanent, animated chess-themed music visualizer for *"Love Me Not"* (Ravyn Lenae) — 100% self-contained looping GIF.
* **Developer Terminal:** Refreshes profile metrics automatically via GitHub's native GraphQL API.
* **Contribution Snake:** Renders a chess-themed contribution grid animation via GitHub Actions.
* **Annual Git Change Activity:** Tracks repository additions and deletions using the built-in `GITHUB_TOKEN`.
* **The Grandmaster's Notes:** Rotates weekly strategic engineering aphorisms.

---

## Step 1: Create the Profile Repository

GitHub displays a special README on your user profile when you create a **public repository named exactly the same as your username**.

1. Go to: https://github.com/new
2. Repository name: `HARSH4885-svg`
3. Set visibility to **Public**
4. **Do not** initialize with a README (this project already includes the complete profile)
5. Click **Create repository**

---

## Step 2: Push Local Code to GitHub

From your local machine or terminal:

```bash
cd /home/harshvardhan/.gemini/antigravity/scratch/chess-profile
git checkout -b main
git add .
git commit -m "feat: premium chess-themed developer identity & automation engine"
git remote add origin https://github.com/HARSH4885-svg/HARSH4885-svg.git
git push -u origin main
```

---

## Step 3: Enable & Trigger GitHub Actions

1. Go to your repository on GitHub → Click the **Actions** tab.
2. If prompted, click **I understand my workflows, go ahead and enable them**.
3. All 4 automated workflows run on schedules automatically:

| Workflow | File | Schedule | Manual Trigger |
|---|---|---|---|
| **📊 GitHub Statistics** | `.github/workflows/github-stats.yml` | Daily at 00:00 UTC | ✅ `workflow_dispatch` |
| **📈 Git Change Tracker** | `.github/workflows/code-activity.yml` | Daily at 01:00 UTC | ✅ `workflow_dispatch` |
| **🐍 Contribution Snake** | `.github/workflows/contribution-snake.yml` | Daily at 12:00 UTC | ✅ `workflow_dispatch` |
| **💬 Quote Rotator** | `.github/workflows/quote-updater.yml` | Weekly (Monday 06:00 UTC) | ✅ `workflow_dispatch` |

### Initial Kickoff (Recommended)
To populate live data immediately upon pushing:
1. Navigate to **Actions** → Click **🐍 Contribution Snake** → Click **Run workflow**.
2. Click **📊 GitHub Statistics** → Click **Run workflow**.
3. Click **📈 Code Activity Tracker** → Click **Run workflow**.

---

## Optional: Private Repository Tracking

By default, GitHub Actions uses the built-in `GITHUB_TOKEN` which accesses your public repositories. If you wish to include private repositories in the Annual Git Change Activity count:

1. Generate a GitHub Personal Access Token (classic) with `repo` scope at:  
   https://github.com/settings/tokens
2. In your profile repository, navigate to:  
   **Settings → Secrets and variables → Actions → New repository secret**
3. Name: `PAT_TOKEN`  
   Secret: *(paste your personal access token)*

---

## Local Verification Commands

To verify and test all generators locally without pushing:

```bash
# Run full unit test suite (61 tests covering stats, LOC, quotes, and music player)
python3 scripts/run_tests.py

# Re-generate Love Me Not animated music player GIF
python3 scripts/music-player/generate_music_card.py

# Re-generate Annual Git Change Scoreboard SVG
python3 scripts/code-activity/generate_loc_svg.py

# Test Weekly Quote rotation
python3 scripts/quote-updater/rotate_quote.py --generate-only
```
