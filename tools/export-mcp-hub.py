#!/usr/bin/env python3
"""Export the Bolt MCP hub animation (the Bolt orb wired to Claude, ChatGPT, Claude Code, Grok Build, Codex and more)
as a self-contained HTML file (Gary, 2026-12-01). Pulled from the built staging page, so re-run after
tools/build-mcp-page.py changes the hub.

    python3 tools/export-mcp-hub.py            -> share/mcp-hub-animation.html

The file has no external dependencies besides the Schibsted Grotesk web font (falls back to the system sans).
URL options:  ?theme=light   ?bg=transparent   ?layout=narrow (the phone layout)   click anywhere = replay
"""
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[1]
page = (ROOT / 'marketing/solutions/bolt-mcp/index.html').read_text()

a = page.index('<div class="mcp-hub">')
b = page.index('</svg></div>', a) + len('</svg></div>')
hub = page[a:b]
assert hub.count('<svg class="mcp-hub-svg') == 2

css = re.search(r'<style id="mcp-page">(.*?)</style>', page, re.S).group(1)
s = css.index('.mcp-hub {')
e = css.index('/* cost tile', s)
hub_css = css[s:e]
hub_css = hub_css.replace('.mcp-hub.is-off * { animation-play-state: paused !important; }\n', '')
hub_css = hub_css.replace('margin-top: clamp(40px, 6vh, 64px); ', '')

out = '''<!doctype html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bolt MCP hub</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@500;600;700&display=swap">
<script>
  /* ?theme=light  ?bg=transparent  ?layout=narrow */
  (function () { var q = new URLSearchParams(location.search), r = document.documentElement;
    if (q.get('theme') === 'light') r.setAttribute('data-theme', 'light');
    if (q.get('bg') === 'transparent') r.classList.add('bg-none');
    if (q.get('layout') === 'narrow') r.classList.add('narrow'); })();
</script>
<style>
:root { --sc-font-sans: 'Schibsted Grotesk', ui-sans-serif, system-ui, -apple-system, 'Segoe UI', sans-serif; }
html, body { margin: 0; height: 100%; }
body { background: #050507; display: grid; place-items: center; overflow: hidden; cursor: pointer; }
html[data-theme="light"] body { background: #fff; }
html.bg-none body { background: transparent; }
.stage { width: min(1000px, calc(100vw - 32px)); }
html.narrow .stage { width: min(360px, calc(100vw - 32px)); }
html.narrow .mcp-hub-svg--wide { display: none !important; }
html.narrow .mcp-hub-svg--narrow { display: block !important; }
/* ── the hub, verbatim from marketing/solutions/bolt-mcp ── */
''' + hub_css + '''
</style>
</head>
<body>
<div class="stage">''' + hub + '''</div>
<script>
  /* click = replay the intro */
  document.addEventListener('click', function () {
    var s = document.querySelector('.stage'), h = s.innerHTML; s.innerHTML = ''; void s.offsetWidth; s.innerHTML = h;
  });
</script>
</body>
</html>
'''
dest = ROOT / 'share/mcp-hub-animation.html'
dest.write_text(out)
print(dest, len(out))
