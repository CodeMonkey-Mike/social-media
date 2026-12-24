"""page_frame.py: the dashboard page's fixed HTML, before and after what changes with every build.

PAGE_HEAD is the head with its styles and the page's title, PAGE_TAIL the script that switches the tabs. They are Python
strings, not an .html file beside this one: a string's line ends are the same in every checkout, and there is no file to
miss when the script runs.
"""
PAGE_HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Topic Radar</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      background: #f0f2f5;
      color: #1a1a1a;
    }

    header {
      background: white;
      border-bottom: 1px solid #e4e6ea;
      padding: 14px 24px;
      display: flex;
      align-items: baseline;
      gap: 12px;
    }
    header h1 { font-size: 17px; font-weight: 600; }
    .generated { font-size: 12px; color: #aaa; }

    .tabs {
      background: white;
      border-bottom: 1px solid #e4e6ea;
      padding: 0 24px;
      display: flex;
      overflow-x: auto;
    }
    .tab {
      background: none;
      border: none;
      border-bottom: 2px solid transparent;
      cursor: pointer;
      padding: 13px 14px;
      font-size: 13px;
      font-weight: 500;
      color: #65676b;
      white-space: nowrap;
      display: flex;
      align-items: center;
      gap: 6px;
      transition: color 0.15s;
    }
    .tab:hover { color: #1a1a1a; }
    .tab.active { color: #1877f2; border-bottom-color: #1877f2; }

    .badge {
      background: #e4e6ea;
      color: #65676b;
      font-size: 11px;
      font-weight: 700;
      padding: 1px 6px;
      border-radius: 10px;
      min-width: 20px;
      text-align: center;
    }
    .tab.active .badge { background: #e7f0fd; color: #1877f2; }

    .tab-content { display: none; padding: 24px; max-width: 860px; margin: 0 auto; }
    .tab-content.active { display: block; }

    /* ---- Sections / cards ---- */
    .creator {
      background: white;
      border-radius: 12px;
      padding: 16px;
      margin-bottom: 14px;
      box-shadow: 0 1px 2px rgba(0,0,0,0.07);
    }
    .creator-head {
      display: flex;
      align-items: center;
      gap: 8px;
      margin-bottom: 10px;
    }
    .creator-name {
      font-size: 14px;
      font-weight: 700;
      color: #1a1a1a;
      text-decoration: none;
    }
    .creator-name:hover { color: #1877f2; }

    .video-row {
      display: flex;
      gap: 12px;
      align-items: center;
      padding: 8px;
      border-radius: 8px;
      text-decoration: none;
      color: inherit;
    }
    .video-row:hover { background: #f5f7fa; }
    .video-thumb {
      width: 128px;
      height: 72px;
      border-radius: 6px;
      object-fit: cover;
      flex-shrink: 0;
      background: #000;
    }
    .thumb-ph {
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 26px;
      background: #e9ecf2;
    }
    .video-info { min-width: 0; }
    .video-title {
      font-size: 14px;
      font-weight: 500;
      line-height: 1.4;
      margin-bottom: 3px;
    }
    .video-meta { font-size: 12px; color: #888; }

    .outlet-pill {
      display: inline-block;
      font-size: 11px;
      font-weight: 700;
      padding: 1px 8px;
      border-radius: 8px;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      background: #e7f0fd;
      color: #1877f2;
      margin-right: 4px;
    }

    /* ---- Video-idea blocks (from video-ideas.json) ---- */
    .idea {
      background: #fffbea;
      border: 1px solid #f5e6a8;
      border-radius: 10px;
      padding: 12px 14px;
      margin: 4px 8px 12px;
    }
    .idea-head {
      font-size: 12px;
      font-weight: 700;
      color: #8a6d1a;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      margin-bottom: 8px;
    }
    .idea-titles { margin-left: 20px; }
    .idea-titles li {
      font-size: 13.5px;
      line-height: 1.45;
      padding: 2px 0;
      color: #333;
    }

    /* ---- Policy Radar ---- */
    .odds-card {
      display: block;
      border: 1px solid #e4e6ea;
      border-radius: 10px;
      padding: 12px 14px;
      margin-bottom: 10px;
      text-decoration: none;
      color: inherit;
    }
    .odds-card:hover { background: #f5f7fa; }
    .odds-title { font-size: 14px; font-weight: 600; margin-bottom: 6px; }
    .odds-row {
      display: flex;
      justify-content: space-between;
      gap: 12px;
      font-size: 13px;
      padding: 2px 0;
    }
    .odds-label { color: #555; min-width: 0; }
    .odds-pct { font-weight: 700; color: #1a7f37; white-space: nowrap; }
    .video-title.xpost { white-space: pre-wrap; font-weight: 400; }

    .no-uploads, .feed-error {
      font-size: 13px;
      color: #aaa;
      padding: 4px 8px;
    }
    .feed-error { color: #c0392b; }
  </style>
</head>
<body>
  <header>
    <h1>&#128225; Topic Radar</h1>
"""

PAGE_TAIL = """
  <script>
    document.querySelectorAll(".tab").forEach(function (btn) {
      btn.addEventListener("click", function () {
        document.querySelectorAll(".tab").forEach(function (b) { b.classList.remove("active"); });
        document.querySelectorAll(".tab-content").forEach(function (c) { c.classList.remove("active"); });
        btn.classList.add("active");
        document.getElementById("tab-" + btn.dataset.tab).classList.add("active");
      });
    });
  </script>
</body>
</html>
"""
