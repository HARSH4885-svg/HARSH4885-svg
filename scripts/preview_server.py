#!/usr/bin/env python3
"""
High-Fidelity GitHub Profile README Live Preview Server
Watches README.md and all asset directories for real-time live preview.
Includes proxy for external badges/SVGs.
"""

import http.server
import json
import mimetypes
import os
import sys
import threading
import time
import urllib.request
import urllib.parse
import hashlib
from urllib.parse import urlparse, parse_qs

PORT = 3456
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
README_PATH = os.path.join(BASE_DIR, "README.md")
PREVIEW_DIR = os.path.join(BASE_DIR, "scripts", "preview")
CACHE_DIR = "/tmp/preview_img_cache"
os.makedirs(CACHE_DIR, exist_ok=True)

clients = []
clients_lock = threading.Lock()

def get_latest_mtime():
    latest = 0
    if os.path.exists(README_PATH):
        latest = max(latest, os.path.getmtime(README_PATH))
    for folder in ["assets", "generated", "images"]:
        p = os.path.join(BASE_DIR, folder)
        if os.path.isdir(p):
            for root, _, files in os.walk(p):
                for f in files:
                    fp = os.path.join(root, f)
                    try:
                        latest = max(latest, os.path.getmtime(fp))
                    except OSError:
                        pass
    return latest

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en" data-color-mode="dark" data-dark-theme="dark">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>HARSH4885-svg • Profile Live Preview (v2 Redesign)</title>
  <link rel="stylesheet" href="/github-markdown.min.css">
  <script src="/marked.min.js"></script>
  <script src="/interactive_chess.js"></script>
  <style>
    :root {
      --bg-page: #010409;
      --border-color: #30363d;
      --gold-accent: #c9a84c;
      --ivory: #ede8dc;
    }
    body {
      margin: 0;
      background-color: var(--bg-page);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif;
      color: #e6edf3;
      display: flex;
      flex-direction: column;
      min-height: 100vh;
    }
    #top-bar {
      position: sticky;
      top: 0;
      z-index: 100;
      background: #0d1117;
      border-bottom: 1px solid var(--border-color);
      padding: 10px 20px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 13px;
    }
    .status-badge {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      font-weight: 600;
      color: #3fb950;
    }
    .pulse-dot {
      width: 9px;
      height: 9px;
      border-radius: 50%;
      background: #3fb950;
      box-shadow: 0 0 8px #3fb950;
      animation: pulse 1.5s infinite;
    }
    @keyframes pulse {
      0% { opacity: 0.5; transform: scale(0.9); }
      50% { opacity: 1; transform: scale(1.1); }
      100% { opacity: 0.5; transform: scale(0.9); }
    }
    .theme-buttons {
      display: flex;
      gap: 8px;
    }
    .theme-btn {
      background: #21262d;
      color: #c9d1d9;
      border: 1px solid #363b42;
      padding: 4px 10px;
      border-radius: 6px;
      font-size: 12px;
      cursor: pointer;
      transition: background 0.15s;
    }
    .theme-btn.active {
      background: #388bfd;
      color: white;
      border-color: #388bfd;
    }
    #preview-container {
      max-width: 980px;
      margin: 30px auto;
      padding: 32px;
      background: #0d1117;
      border: 1px solid var(--border-color);
      border-radius: 8px;
      box-shadow: 0 4px 24px rgba(0,0,0,0.4);
      width: 100%;
      box-sizing: border-box;
    }
    body.light-theme #preview-container {
      background: #ffffff;
      border-color: #d0d7de;
      box-shadow: 0 4px 20px rgba(0,0,0,0.08);
    }
    body.light-theme {
      background: #f6f8fa;
      color: #1f2328;
    }
    body.light-theme #top-bar {
      background: #ffffff;
      border-color: #d0d7de;
    }
    .markdown-body {
      background-color: transparent !important;
    }
    .markdown-body img {
      max-width: 100%;
      background-color: transparent !important;
    }
  </style>
</head>
<body>
  <div id="top-bar">
    <div class="status-badge">
      <span class="pulse-dot"></span>
      <span>LIVE PREVIEW ACTIVE</span>
      <span style="color: #8b949e; font-weight: normal; margin-left: 10px;">Branch: redesign-v2 • Watching README.md &amp; Assets</span>
    </div>
    <div class="theme-buttons">
      <button class="theme-btn active" onclick="setTheme('dark')">GitHub Dark</button>
      <button class="theme-btn" onclick="setTheme('light')">GitHub Light</button>
      <button class="theme-btn" onclick="loadContent(true)">Force Refresh</button>
    </div>
  </div>

  <main style="padding: 0 16px;">
    <div id="preview-container">
      <article id="content" class="markdown-body">
        Loading README...
      </article>
    </div>
  </main>

  <script>
    function setTheme(mode) {
      document.querySelectorAll('.theme-btn').forEach(b => b.classList.remove('active'));
      const activeBtn = Array.from(document.querySelectorAll('.theme-btn')).find(b => b.textContent.toLowerCase().includes(mode));
      if (activeBtn) activeBtn.classList.add('active');

      if (mode === 'light') {
        document.body.classList.add('light-theme');
        document.documentElement.setAttribute('data-color-mode', 'light');
        document.documentElement.setAttribute('data-light-theme', 'light');
      } else {
        document.body.classList.remove('light-theme');
        document.documentElement.setAttribute('data-color-mode', 'dark');
        document.documentElement.setAttribute('data-dark-theme', 'dark');
      }

      document.querySelectorAll('picture').forEach(pic => {
        const darkSrc = pic.querySelector('source[media*="dark"]');
        const lightSrc = pic.querySelector('source[media*="light"]');
        const img = pic.querySelector('img');
        if (img) {
          if (mode === 'light' && lightSrc) {
            img.src = lightSrc.srcset;
          } else if (mode === 'dark' && darkSrc) {
            img.src = darkSrc.srcset;
          }
        }
      });

      if (window.activeChessInstance) {
        window.activeChessInstance.setTheme(mode);
      }
    }

    let lastMarkdown = '';

    async function loadContent(bustCache = false) {
      try {
        const cacheBuster = bustCache ? `?t=${Date.now()}` : '';
        const res = await fetch(`/raw-readme${cacheBuster}`);
        const md = await res.text();
        if (md !== lastMarkdown || bustCache) {
          lastMarkdown = md;
          marked.setOptions({
            gfm: true,
            breaks: false,
            pedantic: false
          });
          
          let html = marked.parse(md);
          
          const temp = document.createElement('div');
          temp.innerHTML = html;

          // Rewrite source srcset in pictures
          temp.querySelectorAll('source').forEach(source => {
            let src = source.getAttribute('srcset');
            if (!src) return;
            if (src.startsWith('http://') || src.startsWith('https://')) {
              source.setAttribute('srcset', `/proxy?url=${encodeURIComponent(src)}`);
            } else {
              source.setAttribute('srcset', `${src}${src.includes('?') ? '&' : '?'}cache_bust=${Date.now()}`);
            }
          });

          // Rewrite image sources
          temp.querySelectorAll('img').forEach(img => {
            let src = img.getAttribute('src');
            if (!src) return;
            
            if (src.startsWith('http://') || src.startsWith('https://')) {
              if (src.includes('raw.githubusercontent.com/HARSH4885-svg/HARSH4885-svg/main/')) {
                const localRel = src.split('main/')[1];
                img.setAttribute('src', `/${localRel}?cache_bust=${Date.now()}`);
              } else {
                img.setAttribute('src', `/proxy?url=${encodeURIComponent(src)}`);
              }
            } else if (src.startsWith('/HARSH4885-svg/HARSH4885-svg/raw/main/')) {
              const localRel = src.replace('/HARSH4885-svg/HARSH4885-svg/raw/main/', '');
              img.setAttribute('src', `/${localRel}?cache_bust=${Date.now()}`);
            } else {
              img.setAttribute('src', `${src}${src.includes('?') ? '&' : '?'}cache_bust=${Date.now()}`);
            }
          });
          
          document.getElementById('content').innerHTML = temp.innerHTML;
          
          // Apply current theme to pictures
          const currentMode = document.body.classList.contains('light-theme') ? 'light' : 'dark';
          setTheme(currentMode);

          // Mount interactive chess simulator if present
          if (typeof injectChessboardWidget === 'function') {
            injectChessboardWidget();
          }
        }
      } catch (err) {
        console.error('Failed to load README:', err);
      }
    }

    function initEventSource() {
      const evtSource = new EventSource('/events');
      evtSource.onmessage = function(event) {
        if (event.data === 'reload') {
          console.log('[Preview] Detected change, reloading content...');
          loadContent(true);
        }
      };
      evtSource.onerror = function() {
        console.warn('[Preview] SSE disconnected, reconnecting in 2s...');
        evtSource.close();
        setTimeout(initEventSource, 2000);
      };
    }

    loadContent();
    initEventSource();
  </script>
</body>
</html>
"""

class PreviewHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_HEAD(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()

    def do_GET(self):
        url = urlparse(self.path)
        path = url.path

        if path == "/" or path == "/index.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_TEMPLATE.encode("utf-8"))
            return

        elif path == "/raw-readme":
            if os.path.exists(README_PATH):
                with open(README_PATH, "rb") as f:
                    content = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
                self.end_headers()
                self.wfile.write(content)
            else:
                self.send_error(404, "README.md not found")
            return

        elif path == "/proxy":
            query = parse_qs(url.query)
            target_url = query.get("url", [None])[0]
            if not target_url:
                self.send_error(400, "Missing url parameter")
                return
            
            # Simple hash cache
            url_hash = hashlib.md5(target_url.encode("utf-8")).hexdigest()
            cache_file = os.path.join(CACHE_DIR, url_hash)
            meta_file = os.path.join(CACHE_DIR, url_hash + ".meta")

            content = None
            ctype = "image/svg+xml"

            if os.path.exists(cache_file) and os.path.exists(meta_file):
                with open(meta_file, "r") as mf:
                    ctype = mf.read().strip()
                with open(cache_file, "rb") as cf:
                    content = cf.read()
            else:
                try:
                    req = urllib.request.Request(target_url, headers={'User-Agent': 'Mozilla/5.0'})
                    with urllib.request.urlopen(req, timeout=10) as resp:
                        ctype = resp.headers.get_content_type() or "image/svg+xml"
                        content = resp.read()
                    with open(cache_file, "wb") as cf:
                        cf.write(content)
                    with open(meta_file, "w") as mf:
                        mf.write(ctype)
                except Exception as e:
                    self.send_error(502, f"Proxy error: {e}")
                    return

            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Cache-Control", "public, max-age=3600")
            self.end_headers()
            self.wfile.write(content)
            return

        elif path == "/events":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Connection", "keep-alive")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()

            q = threading.Event()
            with clients_lock:
                clients.append(q)

            try:
                while True:
                    if q.wait(timeout=1.0):
                        self.wfile.write(b"data: reload\n\n")
                        self.wfile.flush()
                        q.clear()
                    else:
                        self.wfile.write(b": heartbeat\n\n")
                        self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError):
                pass
            finally:
                with clients_lock:
                    if q in clients:
                        clients.remove(q)
            return

        elif path in ["/marked.min.js", "/github-markdown.min.css", "/interactive_chess.js"]:
            fname = os.path.basename(path)
            fpath = os.path.join(PREVIEW_DIR, fname)
            if os.path.exists(fpath):
                ctype = "application/javascript" if fname.endswith(".js") else "text/css"
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.end_headers()
                with open(fpath, "rb") as f:
                    self.wfile.write(f.read())
                return

        clean_path = path.lstrip("/")
        if clean_path.startswith("HARSH4885-svg/HARSH4885-svg/raw/main/"):
            clean_path = clean_path.replace("HARSH4885-svg/HARSH4885-svg/raw/main/", "")

        target_file = os.path.abspath(os.path.join(BASE_DIR, clean_path))
        if target_file.startswith(BASE_DIR) and os.path.isfile(target_file):
            ctype, _ = mimetypes.guess_type(target_file)
            if not ctype:
                ctype = "application/octet-stream"
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            with open(target_file, "rb") as f:
                self.wfile.write(f.read())
            return

        self.send_error(404, "File not found")

def watcher_thread():
    last_mtime = get_latest_mtime()
    while True:
        time.sleep(0.3)
        current = get_latest_mtime()
        if current > last_mtime:
            last_mtime = current
            with clients_lock:
                for q in clients:
                    q.set()

def run_server():
    t = threading.Thread(target=watcher_thread, daemon=True)
    t.start()
    server = http.server.ThreadingHTTPServer(("0.0.0.0", PORT), PreviewHandler)
    print(f"⚡ Live preview server listening on http://localhost:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass

if __name__ == "__main__":
    run_server()
