#!/usr/bin/env python3
"""Bolt MCP page on the solutions template (Gary, 2026-11-30).

Copy = Donald's MCP feature page (preview: donald-mcp-feature-page.bolt-public-pages.pages.dev/platform/features/mcp,
saved by the session as scratch mcp.html); design = the solutions "templates" pages. Built from the generated agencies
page (marketing/solutions/ai-for-agencies-templates) so every design layer stays R's; this script swaps the content:
hero copy + collage story, example prompts (his five), the six tiles (his six "what it unlocks" features), his four
steps in place of the five-scene walkthrough, his FAQ, and the request-access strip in the closing band. The stats,
template rail and customer stories are dropped (private beta).

    python3 tools/build-mcp-page.py          -> marketing/solutions/bolt-mcp/index.html
"""
import html, importlib.util, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('tb', os.path.join(ROOT, 'tools/build-solution-template-pages.py'))
tb = importlib.util.module_from_spec(spec); spec.loader.exec_module(tb)
E = html.escape
SHOTS, PEOPLE = tb.SHOTS, tb.PEOPLE

src = open(os.path.join(ROOT, 'marketing/solutions/ai-for-agencies-templates/index.html')).read()
out = src.replace('/solutions/ai-for-agencies-templates/', '/solutions/bolt-mcp/')

def sub1(pat, rep, flags=re.S):
    global out
    new, n = re.subn(pat, rep if callable(rep) else (lambda m: rep), out, count=1, flags=flags)
    assert n == 1, pat[:80]
    out = new

def cut(start, end):
    """remove one block from `start` through the first `end` after it"""
    global out
    i = out.index(start); j = out.index(end, i) + len(end)
    out = out[:i] + out[j:]

# ── head ──
TITLE = 'Bolt MCP: Bolt, inside the assistant you already use'
DESC = 'Bolt MCP connects to Claude, ChatGPT, Grok Build, Codex and more, so you can ask for changes right in the chat. Bolt applies them, shows you what it did, and publishes when you’re ready.'
sub1(r'<title>.*?</title>', '<title>%s — staging</title>' % E(TITLE))
out = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', lambda m: m.group(1) + E(DESC), out)
out = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(TITLE), out)

# ── hero ──
sub1(r'<h1 class="hero-h1">.*?</h1>\s*<p class="hero-subtitle">.*?</p>',
     '<h1 class="hero-h1">Bolt, inside the <span class="hero-h1-kw">assistant</span> you already use</h1>  <p class="hero-subtitle">%s</p>' % E(DESC))
sub1(r'(<div class="hero-cta-stack">\s*<div class="hero-btn-group">\s*<a href=")[^"]*(" class="hero-btn-primary">.*?<span>)[^<]*(</span><span>)[^<]*', lambda m: m.group(1) + '#request' + m.group(2) + 'Request access' + m.group(3) + 'Request access')
# hero (Gary, 2026-11-30): a centred vertical stack, and in place of the photo collage a hub — Bolt in the middle,
# lines running out to the assistants people already use (their logos), light travelling along each line into Bolt
def logo_inner(path, uid):
    t = open(os.path.join(ROOT, path)).read()
    vb = re.search(r'viewBox="([^"]+)"', t).group(1)
    inner = re.sub(r'^.*?<svg[^>]*>|</svg>\s*$', '', t, flags=re.S)
    inner = re.sub(r'<title>.*?</title>', '', inner)
    inner = inner.replace('lobe-icons-', 'mcp-' + uid + '-')   # gradient ids unique per copy
    return vb, inner
BOLT = re.search(r'<svg viewBox="0 0 85 24"[^>]*>.*?</svg>', out, re.S).group(0)
BOLT_INNER = re.sub(r'^<svg[^>]*>|</svg>$', '', BOLT.strip(), flags=re.S)
B_PATH = re.search(r'<path fill-rule="evenodd" clip-rule="evenodd" d="([^"]+)"', BOLT).group(1)
_n = [float(v) for v in re.findall(r'-?\d+\.?\d*', B_PATH)]
B_VB = '-0.5 0.42 18.96 23.83'   # the glyph's real outline (getBBox 0 0.92 17.96 22.83) + 0.5: the control points overshoot on the right, which pushed the b off-centre (Gary)
def bmark(fill='#fff'):
    return '<svg viewBox="%s" aria-hidden="true"><path fill-rule="evenodd" clip-rule="evenodd" d="%s" fill="%s"/></svg>' % (B_VB, B_PATH, fill)
B_CHIP = '<span class="mcp-b" title="Bolt">' + bmark() + '</span>'
TOOLS = [('Claude', 'marketing/images/mcp/claude.svg', '#D97757'), ('ChatGPT', 'marketing/images/mcp/openai.svg', '#111'),
         ('Claude Code', 'marketing/images/mcp/claude.svg', '#D97757'), ('Grok Build', 'marketing/images/mcp/grok-build.svg', '#111'),
         ('Codex', 'marketing/images/mcp/openai.svg', '#111'), ('and more', None, None)]
def node(x, y, w, h, i, name, path, color, uid, fs):
    r = h / 2
    g = '<g class="mcp-node" style="--i:%d">' % i
    if path is None:
        cr = h * 0.32
        for k in range(3):
            g += '<circle cx="%g" cy="%g" r="%g" class="mcp-more-dot" style="--k:%d"/>' % (x + 7 + cr + k * cr * 1.25, y + h / 2, cr, k)
        g += '<text x="%g" y="%g" class="mcp-node-txt mcp-node-txt--more" style="font-size:%gpx">%s</text>' % (x + 7 + cr * 2 + 2 * cr * 1.25 + 12, y + h / 2 + fs * 0.36, fs, name)
        return g + '</g>'
    vb, inner = logo_inner(path, uid)
    ic = h - 14
    g += '<rect x="%g" y="%g" width="%g" height="%g" rx="%g" class="mcp-node-box"/>' % (x, y, w, h, r)
    g += '<circle cx="%g" cy="%g" r="%g" fill="#fff"/>' % (x + 7 + ic / 2, y + h / 2, ic / 2)
    pad = ic * 0.22
    g += '<svg x="%g" y="%g" width="%g" height="%g" viewBox="%s"%s>%s</svg>' % (x + 7 + pad, y + 7 + pad, ic - 2 * pad, ic - 2 * pad, vb, ' fill="%s"' % color if color else '', inner)
    g += '<text x="%g" y="%g" class="mcp-node-txt" style="font-size:%gpx">%s</text>' % (x + 7 + ic + 10, y + h / 2 + fs * 0.36, fs, name)
    return g + '</g>'
FLOW = [(3.4, 1.2), (4.3, 2.1), (2.9, 1.6), (3.8, 1.4), (3.1, 2.5), (3.6, 1.9)]   # (loop seconds, first start) per line: out of step on purpose
def tnode(tx, ty, S, i, name, path, color, uid, fs):
    """an app-icon tile centred on (tx, ty), S across, the name under it"""
    g = '<g class="mcp-node" style="--i:%d">' % i
    if path is None:   # a tile like the others, dashed and empty but for three dots, centred over its label
        g += '<rect x="%g" y="%g" width="%g" height="%g" rx="%g" class="mcp-node-tile mcp-node-tile--more"/>' % (tx - S / 2, ty - S / 2, S, S, S * 0.28)
        for k in (-1, 0, 1):
            g += '<circle cx="%g" cy="%g" r="%g" class="mcp-more-dot" style="--k:%d"/>' % (tx + k * S * 0.17, ty, S * 0.05, k + 1)
    else:
        vb, inner = logo_inner(path, uid)
        g += '<rect x="%g" y="%g" width="%g" height="%g" rx="%g" class="mcp-node-tile"/>' % (tx - S / 2, ty - S / 2, S, S, S * 0.28)
        g += '<rect x="%g" y="%g" width="%g" height="%g" rx="%g" class="mcp-node-ring"/>' % (tx - S / 2 - 3, ty - S / 2 - 3, S + 6, S + 6, S * 0.28 + 3)
        ic = S * 0.5
        g += '<svg x="%g" y="%g" width="%g" height="%g" viewBox="%s"%s>%s</svg>' % (tx - ic / 2, ty - ic / 2, ic, ic, vb, ' fill="%s"' % color if color else '', inner)
        if name == 'Claude Code':
            bw_, bh_ = S * 0.42, S * 0.3
            g += '<rect x="%g" y="%g" width="%g" height="%g" rx="%g" class="mcp-term"/><text x="%g" y="%g" class="mcp-term-txt" text-anchor="middle" style="font-size:%gpx">&gt;_</text>' % (
                tx + S / 2 - bw_ * 0.75, ty + S / 2 - bh_ * 0.75, bw_, bh_, bh_ * 0.3, tx + S / 2 - bw_ * 0.25, ty + S / 2 - bh_ * 0.75 + bh_ * 0.72, bh_ * 0.62)
    g += '<text x="%g" y="%g" class="mcp-node-txt mcp-node-txt--under%s" text-anchor="middle" style="font-size:%gpx">%s</text>' % (tx, ty + S / 2 + fs + 8, ' mcp-node-txt--more' if path is None else '', fs, name)
    return g + '</g>'
def hub(W, H, cx, cy, bw, nodes, fs, uid, cls, S):
    """nodes: (tile_cx, tile_cy, anchor_x, anchor_y, end_x, end_y) per tool, in TOOLS order"""
    bh = bw
    paths, pulses, groups = [], [], []
    for i, (n, t) in enumerate(zip(nodes, TOOLS)):
        tx, ty, ax, ay, ex, ey = n
        if abs(ex - ax) > abs(ey - ay):   # horizontal run
            mx = (ax + ex) / 2
            d = 'M%g %g C%g %g %g %g %g %g' % (ax, ay, mx, ay, mx, ey, ex, ey)
        else:
            my = (ay + ey) / 2
            d = 'M%g %g C%g %g %g %g %g %g' % (ax, ay, ax, my, ex, my, ex, ey)
        more = t[1] is None
        paths.append('<path d="%s" class="mcp-line%s" pathLength="100" style="--i:%d"/>' % (d, ' mcp-line--more' if more else '', i))
        tm = '--dur:%gs;--del:%gs' % FLOW[i % len(FLOW)]
        if not more: pulses.append('<path d="%s" class="mcp-pulse mcp-pulse--glow" pathLength="100" style="--i:%d;%s"/><path d="%s" class="mcp-pulse" pathLength="100" style="--i:%d;%s"/>' % (d, i, tm, d, i, tm))
        groups.append(tnode(tx, ty, S, i, t[0], t[1], t[2], uid + str(i), fs).replace('style="--i:%d"' % i, 'style="--i:%d;%s"' % (i, tm), 1))
    R = bw / 2
    u = uid
    defs = ('<defs>'
            '<radialGradient id="mcp-orb-%s" cx="30%%" cy="26%%" r="85%%"><stop offset="0" class="mcp-orb-a"/><stop offset="0.55" class="mcp-orb-b"/><stop offset="1" class="mcp-orb-c"/></radialGradient>'
            '<linearGradient id="mcp-rim-%s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" class="mcp-rim-a"/><stop offset="0.5" class="mcp-rim-b"/></linearGradient>'
            '<linearGradient id="mcp-bfill-%s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" class="mcp-b-ice"/></linearGradient>'
            '</defs>') % (u, u, u)
    bolt = defs + ('<g class="mcp-bolt">'
            '<circle cx="%g" cy="%g" r="%g" class="mcp-bolt-orbit"/>'
            '<circle cx="%g" cy="%g" r="%g" class="mcp-bolt-ring"/>'
            '<circle cx="%g" cy="%g" r="%g" fill="url(#mcp-orb-%s)" class="mcp-bolt-box"/>'
            '<svg x="%g" y="%g" width="%g" height="%g" viewBox="%s"><path fill-rule="evenodd" clip-rule="evenodd" d="%s" fill="url(#mcp-bfill-%s)"/></svg></g>') % (
        cx, cy, R + 13, cx, cy, R * 1.24, cx, cy, R, u,
        cx - bw * 0.27, cy - bw * 0.27, bw * 0.54, bw * 0.54, B_VB, B_PATH, u)
    return ('<svg class="mcp-hub-svg %s" viewBox="0 0 %d %d" role="img" aria-label="Bolt MCP connects Bolt to Claude, ChatGPT, Claude Code, Grok Build, Codex and more">' % (cls, W, H)
            + ''.join(paths) + ''.join(pulses) + bolt + ''.join(groups) + '</svg>')
# desktop: three tiles each side on a shallow arc
W, H, cx, cy, bw, S = 1000, 340, 500, 165, 104, 60
ROWS = [(170, 48), (110, 165), (170, 282)]
desk = []
for k, (tx, ty) in enumerate(ROWS):
    dy = -30 + k * 30
    desk.append((tx, ty, tx + S / 2, ty, cx - (((bw / 2) ** 2 - dy ** 2) ** 0.5), cy + dy))
for k, (tx, ty) in enumerate(ROWS):
    dy = -30 + k * 30
    desk.append((W - tx, ty, W - tx - S / 2, ty, cx + (((bw / 2) ** 2 - dy ** 2) ** 0.5), cy + dy))
hub_desk = hub(W, H, cx, cy, bw, desk, 15, 'd', 'mcp-hub-svg--wide', S)
# phones: three tiles above, three below
W2, H2, cx2, cy2, bw2, S2 = 360, 440, 180, 220, 84, 48
mob = []
for k in range(3):
    tx, ty = 60 + k * 120, 30
    dx = -24 + k * 24
    mob.append((tx, ty, tx, ty + S2 / 2 + 26, cx2 + dx, cy2 - (((bw2 / 2) ** 2 - dx ** 2) ** 0.5)))
for k in range(3):
    tx, ty = 60 + k * 120, H2 - 58
    dx = -24 + k * 24
    mob.append((tx, ty, tx, ty - S2 / 2 - 4, cx2 + dx, cy2 + (((bw2 / 2) ** 2 - dx ** 2) ** 0.5)))
hub_mob = hub(W2, H2, cx2, cy2, bw2, mob, 12.5, 'm', 'mcp-hub-svg--narrow', S2)
HUB = '<div class="mcp-hub">' + hub_desk + hub_mob + '</div>'
sub1(r'<div class="hero-collage hero-collage--templates">.*?</div>(?=\s*</div>\s*</div>\s*</section>)', HUB)   # the collage's own </div> goes too (a stray close broke production's wrapper)
out = out.replace('hero-section hero-section--sol hero-section--split', 'hero-section hero-section--sol mcp-hero', 1)
sub1(r'(<div class="hero-text">)', lambda m: m.group(1) + ' <ul class="mcp-hero-pills"><li>Bolt MCP</li><li>Private beta</li></ul>')

# ── what people do with it: Donald's five requests as numbered cards (the prompts are typed into the assistant, so
#    the template's timed prompt-box slider over a built site does not fit — Gary, 2026-11-30) ──
I = lambda d: '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">%s</svg>' % d
PROMPTS = [('After a client call', 'Read the notes from my call with Bluebird Dental and make the changes on their site.',
            I('<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/>')),
           ('From a finished spec', 'Here’s the spec we just finished. Build it in my Harbor Yoga project, and show me the plan first.',
            I('<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="8" y1="13" x2="16" y2="13"/><line x1="8" y1="17" x2="13" y2="17"/>')),
           ('When prices change', 'Prices go up in January and we’re closed on the 26th. Update the site to match the price sheet I just shared.',
            I('<path d="M20.6 13.4 13.4 20.6a2 2 0 0 1-2.8 0L2 12V2h10l8.6 8.6a2 2 0 0 1 0 2.8z"/><circle cx="7" cy="7" r="1.5"/>')),
           ('When a customer reports a bug', 'A customer says the booking form doesn’t send. Find out why, fix it, and show me before it goes live.',
            I('<rect x="8" y="6" width="8" height="14" rx="4"/><path d="M12 20v-9M3 13h5M16 13h5M4 7l4 3M20 7l-4 3M4 19l4-3M20 19l-4-3M9 6a3 3 0 0 1 6 0"/>')),
           ('From a spreadsheet you already keep', 'Here’s the spreadsheet I track bookings in. Turn it into an app my two staff can sign in to.',
            I('<rect x="3" y="3" width="18" height="18" rx="2"/><line x1="3" y1="9" x2="21" y2="9"/><line x1="3" y1="15" x2="21" y2="15"/><line x1="9" y1="3" x2="9" y2="21"/>'))]
cards_html = ''.join('<div class="unlock-card" data-chat="%d"> <canvas class="unlock-hover-canvas" aria-hidden="true"></canvas><span class="unlock-num">%02d</span> <div class="unlock-icon">%s</div> <h3 class="unlock-title">%s</h3> <p class="unlock-desc">“%s”</p> </div>'
                     % (i, i + 1, icon, E(l), E(p)) for i, (l, p, icon) in enumerate(PROMPTS))
# the pinned visual: an assistant chat replaying each request in plain language — the person's message with the file
# they shared, the assistant's short reply, and a small picture of what came back (Gary: no tool calls, no tokens)
DOC = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round"><path d="M9 1.5H4a1 1 0 0 0-1 1v11a1 1 0 0 0 1 1h8a1 1 0 0 0 1-1V5.5z"/><path d="M9 1.5v4h4"/></svg>'
CHECK = '<svg viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M2.5 6.2 5 8.6l4.5-5"/></svg>'
ATTACH = ['Call notes · Bluebird Dental', 'Class pass spec', 'Price sheet 2027', None, 'Bookings.xlsx']
REPLIES = ['Done. The new-patient form is above the opening hours now. Here’s the preview for Bluebird to review.',
           'Here’s Bolt’s plan for the class pass. Approve it and I’ll build it.',
           'January prices are in and the 26th is marked closed. It’s live.',
           'Found it: the form was sending to an old address. It works again. Check the preview before it goes live.',
           'Your bookings app is ready. Your two staff can sign in, and your bookings are already in it.']
def site(tag, label, rows):
    return '<div class="mcp-res mcp-res--site"><div class="mcp-res-bar"><i></i><i></i><i></i><span>%s</span><b class="mcp-pill">%s</b></div><div class="mcp-res-body">%s</div></div>' % (E(label), tag, rows)
RESULTS = [
  site('Preview ready', 'bluebird-dental', '<span class="mcp-sk mcp-sk--hero"></span><span class="mcp-new">New-patient form<i>Name</i><i>Phone</i><em>Book a visit</em></span><span class="mcp-sk mcp-sk--row">Opening hours</span>'),
  '<div class="mcp-res mcp-res--plan"><p class="mcp-res-title">Plan · class pass <b class="mcp-pill mcp-pill--wait">Waiting for you</b></p><ol><li>Class pass page</li><li>Pricing table</li><li>Checkout</li><li>Confirmation email</li></ol><div class="mcp-res-btns"><em>Approve</em><span>Change something</span></div></div>',
  site('Live', 'emberandoak.coffee', '<span class="mcp-price"><b>House blend</b><s>$16</s><i>$18</i></span><span class="mcp-price"><b>Single origin</b><s>$19</s><i>$21</i></span><span class="mcp-price"><b>Subscription</b><s>$32</s><i>$35</i></span><span class="mcp-note">Closed Friday, December 26</span>'),
  site('Preview ready', 'northside-bookings', '<span class="mcp-form"><i>Your name</i><i>Date</i><em>Send request</em></span><span class="mcp-fixed">' + CHECK + 'Fixed: a test booking went through</span>'),
  '<div class="mcp-res mcp-res--app"><div class="mcp-res-bar"><i></i><i></i><i></i><span>Studio bookings</span><b class="mcp-pill">App ready</b></div><div class="mcp-res-body"><span class="mcp-row mcp-row--head"><b>Client</b><b>Class</b><b>Date</b></span><span class="mcp-row"><b>Ana R.</b><b>Reformer</b><b>Mon 9:00</b></span><span class="mcp-row"><b>Theo P.</b><b>Mat</b><b>Tue 18:00</b></span><span class="mcp-row"><b>Jo L.</b><b>Reformer</b><b>Wed 7:30</b></span><span class="mcp-staff"><i>AM</i><i>KS</i>2 staff can sign in</span></div></div>',
]
def chat(i, prompt):
    att = '<span class="mcp-attach">%s%s</span>' % (DOC, E(ATTACH[i])) if ATTACH[i] else ''
    return ('<div class="mcp-chat%s" data-chat="%d"%s>' % (' is-on' if i == 0 else '', i, '' if i == 0 else ' aria-hidden="true"')
            + '<div class="mcp-msg mcp-msg--you" style="--i:0"><p>%s</p>%s</div>' % (E(prompt), att)
            + '<div class="mcp-msg mcp-msg--ai" style="--i:1"><p class="mcp-who">Claude <span>with</span>%s</p><p>%s</p></div>' % (B_CHIP, E(REPLIES[i]))
            + '<div class="mcp-result" style="--i:2">%s</div>' % RESULTS[i]
            + '</div>')
visual = ('<div class="mcp-window sc-on-dark" aria-label="An assistant chat showing what comes back for the request in view"><div class="mcp-window-bar"><i></i><i></i><i></i><span>Claude</span><b>' + B_CHIP + 'connected</b></div>'
          '<div class="mcp-window-body">' + ''.join(chat(i, p) for i, (l, p, icon) in enumerate(PROMPTS)) + '</div></div>')
asked = ('<section class="section section--bordered mcp-asked" id="example-prompts"> <div class="section-inner"> <div class="mcp-asked-layout"> '
         '<div class="mcp-asked-side"> <div class="unlocks-header"> <p class="section-eyebrow eyebrow-scramble">What people do with it</p> <h2 class="section-headline">Say it once, where you already said it</h2> '
         '<p class="section-sub unlocks-sub">The notes, specs and spreadsheets your assistant already has are the prompt. Here’s what early users asked for.</p> </div> '
         + visual + ' </div> <div class="unlocks-grid mcp-asked-cards">' + cards_html + '</div> </div> </div> </section>')
sub1(r'<section class="section uc2-pg" id="example-prompts">.*?</section>', asked)

# ── no stats strip, template rail or customer stories (private beta) ──
cut('<section class="section why-section">', '</section>')
cut('<section class="section tmpl-section" id="templates">', '</section>')
cut('<section class="section hm-stories">', '</section>')
cut('<div class="why-who-transition" aria-hidden="true">', '</div>')

# ── the six tiles = what it unlocks ──
def t(d): return d
TILES = [   # one business throughout (Trattoria Bellavista, the site in the shots); plain outcomes, no code (Gary)
  dict(kind='web', href='', title='Find any project', desc='Look up any project by name.',
       photo=('agencies-middle', '50% 25%'), domain='trattoriabellavista.com', shot='sol-bellavista',
       toast=('#D97757', 'C', 'Found it &middot; Trattoria Bellavista', 'Live site, preview and editor')),
  dict(kind='app', href='', title='Publish on your say-so', desc='Push to preview or production, your call.',
       photo=('smb-laptop-smile', '0% 0%'), notif=('Claude', 'Publish Bella Vista&rsquo;s new menu?'), bg=('sol-bellavista', '50% 3%'),
       price='New menu', name='Trattoria Bellavista', loc='Checked on the preview', cta=('Publish', 'Live &check;')),
  dict(kind='crm', href='', title='Ask for a change', desc='Send Bolt a prompt and see the plan first.',
       photo=('agencies-pod-flip', '30% 30%'), cols=[
         ('Asked', None, [('#D97757', 'HH', 'Holiday hours', 'From Claude &middot; now')]),
         ('Plan ready', '#F59E0B', [('#0d9b7a', 'PD', 'Private dining page', ('Plan ready', 'Approved')), ('#EC4899', 'MP', 'Menu prices', 'Plan ready')], (2, 1)),
         ('Done', '#1488FC', [('#1488FC', 'BB', 'Booking button', 'Updated')], (1, 2))]),
  dict(kind='calc', href='', title='See the result, know the cost', desc='Every task comes back with the tokens it spent.',
       photo=('smb-standing', '50% 0%'), head='Menu update', big_lbl='What changed', big='2 pages updated',
       r1=('Plan used this month', '12.0,12.8', 'pct', '12.0%', 12), r2=('This change', '0.6,0.8', 'pct', '0.6%', 6), net=('Left this month', '88.0,87.2', 'pct', '88.0%')),
  dict(kind='list', href='', title='Read the whole project', desc='Your assistant reads every page and chat first.',
       photo=('collage-desk', '50% 30%'), head='Trattoria Bellavista', chip='Full picture', rows=[
         ('#1488FC', 'PG', 'Every page', 'Menu, gallery, reservations', ('ok', 'Read')),
         ('#0d9b7a', 'CH', 'Every chat with Bolt', 'Since March &middot; <span class="rx-sw"><i>96</i><i>142</i></span> messages', ('flip', 'Reading', 'Read'))]),
  dict(kind='map', href='', title='Sign in once', desc='Use your Bolt sign-in. No API keys.',
       photo=('agencies-right', '50% 12%')),
]
tiles = []
bento_src = re.search(r'<section class="section re-uc-section" id="use-cases">.*?</section>', out, re.S).group(0)
parcel = re.search(r'      <a class="rx-tile rx-tile--parcel".*?</a>\n', bento_src, re.S).group(0)
for d in TILES:
    if d['kind'] == 'map':
        m = parcel
        m = re.sub(r'src="[^"]*" alt="" loading="lazy" decoding="async" style="object-position:[^"]*"', 'src="%s%s.webp" alt="" loading="lazy" decoding="async" style="object-position:%s"' % (PEOPLE, d['photo'][0], d['photo'][1]), m, count=1)
        cl_vb, cl = logo_inner('marketing/images/mcp/claude.svg', 'tile')
        consent = ('<div class="rx-map mcp-consent"><div class="mcp-consent-card">'
                   '<div class="mcp-consent-logos"><span class="mcp-cl"><svg viewBox="%s" fill="#D97757">%s</svg></span><i></i><span class="mcp-bl">%s</span></div>'
                   '<b>Allow Claude to use your Bolt account?</b><small>Signed in as maria@bellavista.com</small>'
                   '<span class="mcp-consent-btn"><span class="rx-sw"><i>Allow</i><i>Connected &check;</i></span></span></div></div>') % (cl_vb, cl, bmark())
        m = re.sub(r'<div class="rx-map">.*?</div>\s*</div>\s*(?=</div></div>)', consent, m, count=1, flags=re.S)
        assert 'mcp-consent' in m and 'rx-parcel-card' not in m, m[:400]
        m = re.sub(r'<h3 class="rx-title">[^<]*</h3><p class="rx-desc">[^<]*</p>', '<h3 class="rx-title">%s</h3><p class="rx-desc">%s</p>' % (d['title'], d['desc']), m)
        tiles.append(m)
    else:
        tiles.append(tb.tile(d))
bento = re.sub(r'(<div class="rx-bento">\n).*(    </div>\n  </div>\n</section>)$', lambda m: m.group(1) + ''.join(tiles) + m.group(2), bento_src, flags=re.S)
bento = re.sub(r'href="https://bolt\.new/use-cases/[^"]*"', 'href="#how-it-works"', bento)
bento = re.sub(r'(<p class="section-eyebrow[^"]*">)[^<]*(</p>\s*<h2 class="section-headline">)[^<]*(</h2>\s*<p class="section-sub">)[^<]*',
               lambda m: m.group(1) + 'What it unlocks' + m.group(2) + 'Your assistant gets a seat in Bolt' + m.group(3) + 'One sign-in unlocks fourteen tools, all of them a message away in the chat you already have open.', bento)
assert bento.count('<a class="rx-tile') == 6
# no "See how" links: the tiles explain features rather than leading anywhere, so they are plain blocks (Gary)
bento = re.sub(r'<span class="rx-more">.*?</span>', '', bento, flags=re.S)
bento = re.sub(r'<a (class="rx-tile[^"]*") href="[^"]*">', r'<div \1>', bento)
bento = re.sub(r'(</div>\s*)</a>(\s*(?:<div class="rx-tile|\s*</div>))', r'\1</div>\2', bento)
assert 'rx-more' not in bento and '<a class="rx-tile' not in bento and bento.count('<div class="rx-tile') == 6
# every tile's floating card is a moment in the assistant chat for that feature, not a Bolt-app screen (Gary)
CL_VB, CL = logo_inner('marketing/images/mcp/claude.svg', 'ui')
def ask(t): return ''   # no message bubbles on the tiles: too busy (Gary) — each card is Claude's answer
def head(): return '<p class="mcp-ui-who"><span><svg viewBox="%s" fill="#D97757">%s</svg></span>Claude <em>with</em>%s</p>' % (CL_VB, CL, B_CHIP)
SW = lambda a, b: '<span class="rx-sw"><i>%s</i><i>%s</i></span>' % (a, b)
FLOATS = {
  # one moment per card, same frame on all six (Gary, 2026-12-01: simplify — no chat header, no lists)
  'web': '<div class="mcp-ui mcp-ui--one"><div class="mcp-ui-proj is-hit"><span class="mcp-ui-thumb" style="background-image:url(\'%ssol-bellavista.webp\')"></span><span><b>Trattoria Bellavista</b><small>%s</small></span></div></div>' % (SHOTS, SW('Searching&hellip;', 'Found &middot; 1 of 14 projects')),
  'crm': '<div class="mcp-ui mcp-ui--one mcp-ui--row"><span class="mcp-ui-sub"><b>Bolt&rsquo;s plan</b> &middot; 3 steps</span><span class="mcp-ui-btn">' + SW('Approve', 'Approved &check;') + '</span></div>',
  'app': '<div class="mcp-ui mcp-ui--one"><div class="mcp-ui-seg mcp-ui-seg--flip"><span>Preview</span><span>Production</span><i></i></div></div>',
  'calc': '<div class="mcp-ui mcp-ui--one"><div class="mcp-ui-meter"><span>This task</span><b><span data-mcp-count="0,18240" data-mcp-fmt="tokens">0 tokens</span></b></div>'
          '<span class="mcp-ui-plan-bar"><i class="mcp-ui-used"></i><i class="mcp-ui-task"></i></span></div>',
  'tenant': '<div class="mcp-ui mcp-ui--one mcp-ui--row"><span class="mcp-ui-sub">Read <b><span data-mcp-count="0,12" data-mcp-fmt="int">0</span> pages</b> &middot; <b><span data-mcp-count="0,48" data-mcp-fmt="int">0</span> files</b></span>'
            '<span class="mcp-ui-ok">' + SW('<span class="mcp-ui-spin"></span>', '&check;') + '</span></div>',
}
FLOATS['parcel'] = ('<div class="mcp-ui mcp-ui--one mcp-ui--row"><div class="mcp-consent-logos"><span class="mcp-cl"><svg viewBox="%s" fill="#D97757">%s</svg></span><i></i><span class="mcp-bl">%s</span></div>' % (CL_VB, CL, bmark())
    + '<span class="mcp-ui-btn">' + SW('Allow', 'Connected &check;') + '</span></div>')
for kind, inner in FLOATS.items():
    bento, n = re.subn(r'(<(?:a|div) class="rx-tile rx-tile--%s"[^>]*>.*?<div class="rx-stage" aria-hidden="true">)<div class="rx-float">.*?</div></div>(\s*<div class="rx-copy">)' % kind,
                       lambda m: m.group(1) + '<div class="rx-float mcp-float">' + inner + '</div></div>' + m.group(2), bento, count=1, flags=re.S)
    assert n == 1, kind
out = out.replace(bento_src, bento, 1)

# ── how it works: Donald's four steps (the template's classic timeline) ──
STEPS = [('Request access', 'Drop us the email on your Bolt account below. We’ll be in touch with an invite.'),
         ('Get your invite', 'You get a link that adds Bolt to Claude in one click, plus setup steps for Claude Code, Codex and Grok Build.'),
         ('Approve once', 'Sign in with your Bolt account in the browser and allow the connection. That’s the whole setup.'),
         ('Ask for a change', 'Open a project, say what you need, check the result, publish. Then tell us what worked and what didn’t.')]
how = ('<section class="section how-section" id="how-it-works"> <div class="section-inner"> <div class="how-header dsa-reveal"> <p class="section-eyebrow eyebrow-scramble">Getting in</p> <h2 class="section-headline">Four steps to your first change</h2> <p class="section-sub">We’re inviting people in batches. Here’s what happens once you request access.</p> </div> '
       '<div class="how-steps-wrap"> <div class="how-line-track"></div> <div class="how-line-fill"></div> <div class="how-line-glow"></div> <div class="how-steps how-steps--four"> '
       + ''.join('<div class="how-step"> <div class="how-step-node"><span class="how-step-number">%02d</span></div> <h3 class="how-step-title">%s</h3> <p class="how-step-desc">%s</p> </div>' % (i + 1, E(a), E(b)) for i, (a, b) in enumerate(STEPS))
       + ' </div> </div> </div> </section>')
sub1(r'<section class="section how-section section--bordered hm-steps uc2-hiw".*?</section>', how)

# ── FAQ ──
FAQ = [('Which assistants does it work with?', 'Claude, ChatGPT, Claude Code, Codex and Grok Build. If it can add an MCP server, it can connect to Bolt.'),
       ('Does it use my Bolt tokens?', 'Yes, the same way the app does. Asking for a change or starting a new project uses tokens from your plan. Reading projects, files and history is free, and every task tells you what it spent.'),
       ('Can it publish without asking me?', 'Publishing is its own step, and you choose preview or production each time. Assistants like Claude check with you before running anything marked as making changes, and publishing is marked that way. Nothing goes live until you say so.'),
       ('Which plan do I need?', 'Any paid Bolt plan during the beta. Free plans join at the public release.'),
       ('How do I get an invite?', 'Request access below with the email on your Bolt account. We’re letting people in a batch at a time and we’ll reach out when your spot opens.'),
       ('What if I hit a bug?', 'Tell us. That’s what a beta is for, and it’s the fastest way to get the rough edges fixed.')]
item = re.search(r'<div class="ms-faq-item">.*?</div></div>\s*</div>', out, re.S).group(0)
icon = re.search(r'<span class="ms-faq-icon">.*?</span>', item, re.S).group(0)
items = ' '.join('<div class="ms-faq-item"> <button class="ms-faq-q">%s%s</button>  <div class="ms-faq-a"><div class="ms-faq-a-inner"><p>%s</p>\n</div></div> </div>' % (E(q), icon, E(a)) for q, a in FAQ)
# the list runs to its section's end: list </div> + .ms-faq-inner </div> (a stray third close broke production's wrapper)
_fi = out.index('<div class="ms-faq-list">'); _fj = out.index('</section>', _fi)
out = out[:_fi] + '<div class="ms-faq-list"> ' + items + ' </div> </div> ' + out[_fj:]
sub1(r'(<p class="ms-faq-eyebrow eyebrow-scramble">FAQ</p>)\s*(</div>)', lambda m: m.group(1) + ' <h2 class="ms-faq-headline">Everything you need to know</h2> ' + m.group(2))

# ── closing band: request access (Donald's HubSpot strip; staging does not submit) ──
strip = ('<div class="card-form-strip is-carded js-hs-email-strip hm-closing-strip" id="request" data-hs-form="5e4c3bbf-7d84-450d-a81b-471bea85dee1"> <div class="card-strip-text"><p class="card-strip-sub">Request private beta access</p></div> '
         '<div class="hero-form-row"> <input type="email" class="hero-email-input" placeholder="Your work email" aria-label="Your work email"> <button class="hero-cta-button footer-cta-btn" type="submit"> <div class="btn-bg-hover"></div> <div class="btn-text-wrap"><div class="btn-text-inner"><span>Request access</span><span>Request access</span></div></div> </button> </div> </div>')
sub1(r'(<section class="hm-closing"> <p class="footer-eyebrow eyebrow-scramble">)[^<]*(</p> <div class="dsa-reveal"><h2 class="footer-headline">)[^<]*(</h2></div> <p class="hm-closing-sub">)[^<]*(</p> )<div class="re-prompt-shell hm-closing-prompt">.*?</div> </div> (<ul class="hm-trust">).*?(</ul>)',
     lambda m: m.group(1) + 'Want in?' + m.group(2) + 'Save your seat' + m.group(3) + 'Works with Claude, ChatGPT, Grok Build, Codex and more. Send the email on your Bolt account and we’ll save you a seat in the beta.' + m.group(4) + strip + ' ' + m.group(5) + '<li>Private beta</li><li>No API keys required</li>' + m.group(6))

STYLE = '''<style id="mcp-page">/* Bolt MCP page (staging): the request-access strip sits where the closing band's prompt box was */
.hm-closing-strip { width: min(764px, 100%); margin: 32px auto 0; }
@media (min-width: 769px) { .hm-closing-strip { flex-wrap: nowrap !important; } .hm-closing-strip .card-strip-text { flex: none; } }
.hm-closing-strip .hero-form-row { display: flex; max-width: none; }
@media (min-width: 769px) { .hm-closing-strip .hero-form-row { flex: 1 1 0; } }   /* desktop only: in the stacked phone strip a 0 basis collapsed the form to nothing */
@media (min-width: 769px) { .hm-closing-strip .hero-form-row .hero-email-input { min-width: 300px; } }   /* a roomier email field (Gary) */
.hm-closing-strip .hero-email-input { flex: 1 1 auto; min-width: 0; background: #fff !important; color: #111318 !important; border: 1px solid #fff !important; -webkit-backdrop-filter: none !important; backdrop-filter: none !important; }   /* a solid, obvious field on the blue band (Gary) */
.hm-closing-strip .hero-email-input::placeholder { color: #6b7280 !important; opacity: 1; }
.hm-closing-strip .hero-email-input:focus { outline: none; border-color: #1488FC !important; box-shadow: 0 0 0 3px rgba(20,136,252,0.35); }
@media (max-width: 768px) { .hm-closing-strip { margin-top: 24px; } }
/* "What people do with it": header + an assistant chat pinned on the left, the five request cards scroll on the right;
   the chat replays whichever card sits in the middle of the screen (Gary, 2026-11-30) */
.mcp-asked .unlocks-visual { display: none; }
.mcp-asked-layout { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 0 72px; align-items: stretch; }
.mcp-asked-side { display: flex; flex-direction: column; gap: 40px; min-width: 0; }
.mcp-asked-cards { align-self: start; }
.mcp-asked .unlocks-header { margin: 0; }
.mcp-asked-cards { display: flex !important; flex-direction: column; gap: 20px; }
.mcp-asked .unlock-card { transition: border-color .35s ease, background-color .35s ease, box-shadow .35s ease; }
.mcp-asked .unlock-card.is-current { box-shadow: inset 0 0 0 1.5px #1488FC !important; }   /* the edge only: the inside stays as it was (Gary) */
@media (min-width: 1025px) { .mcp-asked .unlock-card { cursor: pointer; } .mcp-asked .unlock-card:focus { outline: none; } .mcp-asked .unlock-card:focus-visible { box-shadow: inset 0 0 0 1.5px #1488FC !important; }   /* one ring, on the card's edge — an outer outline read as a second border (Gary) */ }
.mcp-window { position: sticky; top: max(calc(69px + 24px), calc(50vh - 190px)); border-radius: 12px; overflow: hidden; background: #0e0f12; border: 1px solid rgba(255,255,255,0.08); box-shadow: 0 30px 60px -28px rgba(10,20,40,0.55); color: #fff; }
.mcp-window-bar { display: flex; align-items: center; gap: 6px; padding: 11px 14px; border-bottom: 1px solid rgba(255,255,255,0.07); background: #15161a; }
.mcp-window-bar i { width: 8px; height: 8px; border-radius: 50%; background: rgba(255,255,255,0.16); flex: none; }
.mcp-window-bar span { margin-left: 8px; font: 600 12px/1 var(--sc-font-sans, sans-serif); color: rgba(255,255,255,0.7); }
.mcp-window-bar b { margin-left: auto; font: 500 11px/1 var(--sc-font-sans, sans-serif); color: #2dd4a7; }

.mcp-window-body { position: relative; display: grid; grid-template-columns: minmax(0, 1fr); padding: 22px 22px 24px; min-height: 420px; }
.mcp-chat { grid-area: 1 / 1; min-width: 0; display: flex; flex-direction: column; gap: 14px; visibility: hidden; opacity: 0; transition: opacity .3s ease, visibility 0s linear .3s; }
.mcp-chat.is-on { visibility: visible; opacity: 1; transition: opacity .3s ease, visibility 0s; }
.mcp-chat > * { opacity: 0; transform: translateY(14px); filter: blur(4px); transition: opacity .6s ease, transform .8s cubic-bezier(0.16,1,0.3,1), filter .6s ease; }
.mcp-chat.is-on > * { opacity: 1; transform: none; filter: none; transition-delay: calc(var(--i, 0) * 0.38s + 0.15s); }
.mcp-msg p { margin: 0; font: 400 14px/1.55 var(--sc-font-sans, sans-serif); color: rgba(255,255,255,0.86); }
.mcp-msg--you { align-self: flex-end; max-width: 86%; padding: 12px 14px; border-radius: 14px 14px 4px 14px; background: #1f2229; display: flex; flex-direction: column; gap: 10px; }
.mcp-attach { align-self: flex-start; display: inline-flex; align-items: center; gap: 7px; padding: 6px 10px 6px 8px; border-radius: 8px; background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.08); font: 500 12px/1 var(--sc-font-sans, sans-serif); color: rgba(255,255,255,0.75); }
.mcp-attach svg { width: 14px; height: 14px; color: #7cbfff; flex: none; }
.mcp-who { display: flex; align-items: center; gap: 8px; margin-bottom: 4px !important; font: 600 12px/1 var(--sc-font-sans, sans-serif) !important; color: #fff !important; }
.mcp-who span { font-weight: 500; color: rgba(255,255,255,0.45); }
.mcp-who::before { content: ''; width: 18px; height: 18px; border-radius: 6px; background: #D97757; flex: none; }
.mcp-result { padding-left: 26px; }
.mcp-res { border-radius: 10px; background: #f6f7f9; color: #111318; overflow: hidden; box-shadow: 0 1px 0 rgba(255,255,255,0.06) inset, 0 18px 36px -20px rgba(0,0,0,0.8); font: 400 12px/1.4 var(--sc-font-sans, sans-serif); }
.mcp-res-bar { display: flex; align-items: center; gap: 5px; padding: 8px 10px; background: #e9ebef; }
.mcp-res-bar i { width: 6px; height: 6px; border-radius: 50%; background: #c7cbd3; }
.mcp-res-bar span { margin-left: 6px; color: #5b6170; font-size: 11px; }
.mcp-pill { margin-left: auto; padding: 3px 8px; border-radius: 999px; background: #dff6ee; color: #0b7a5c; font: 600 10.5px/1 var(--sc-font-sans, sans-serif); }
.mcp-pill--wait { background: #fff1d6; color: #9a5b00; }
.mcp-res-body { display: flex; flex-direction: column; gap: 8px; padding: 12px; }
.mcp-sk { display: block; border-radius: 6px; background: #e4e7ec; }
.mcp-sk--hero { height: 34px; background: linear-gradient(90deg, #dfe3ea, #eef0f4); }
.mcp-sk--row { padding: 8px 10px; color: #7a8090; font-size: 11px; }
.mcp-new { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; padding: 10px; border-radius: 6px; background: #fff; box-shadow: 0 0 0 2px #1488FC; font-weight: 600; font-size: 11.5px; }
.mcp-new i, .mcp-form i { flex: 1 1 80px; font-style: normal; font-weight: 400; padding: 6px 8px; border-radius: 5px; border: 1px solid #dfe2e8; color: #8a90a0; font-size: 11px; }
.mcp-new em, .mcp-form em, .mcp-res-btns em { font-style: normal; display: inline-flex; align-items: center; justify-content: center; padding: 0 10px; min-height: 26px; line-height: 1; border-radius: 6px; background: #1488FC; color: #fff; font-weight: 600; font-size: 11px; }   /* label centred in the box (Gary) */
.mcp-new i, .mcp-form i { display: inline-flex; align-items: center; min-height: 26px; padding-top: 0 !important; padding-bottom: 0 !important; line-height: 1; }
.mcp-new { flex-direction: row; } .mcp-new::first-line { }
.mcp-res--plan { padding: 12px 14px 14px; }
.mcp-res-title { display: flex; align-items: center; margin: 0 0 8px; font-weight: 600; font-size: 12.5px; }
.mcp-res--plan ol { margin: 0 0 12px; padding-left: 18px; display: flex; flex-direction: column; gap: 4px; color: #3b4150; }
.mcp-res-btns { display: flex; align-items: center; gap: 10px; }
.mcp-res-btns span { color: #5b6170; font-size: 11px; }
.mcp-price { display: grid; grid-template-columns: 1fr auto auto; gap: 10px; align-items: baseline; padding: 6px 2px; border-bottom: 1px solid #e4e7ec; }
.mcp-price s { color: #a0a5b1; } .mcp-price i { font-style: normal; font-weight: 600; color: #0b7a5c; }
.mcp-note { padding: 7px 10px; border-radius: 6px; background: #fff1d6; color: #9a5b00; font-weight: 600; font-size: 11px; }
.mcp-form { display: flex; flex-wrap: wrap; gap: 6px; padding: 10px; border-radius: 6px; background: #fff; border: 1px solid #e4e7ec; }
.mcp-fixed { display: inline-flex; align-items: center; gap: 6px; color: #0b7a5c; font-weight: 600; font-size: 11.5px; }
.mcp-fixed svg { width: 14px; height: 14px; padding: 2px; border-radius: 50%; background: #dff6ee; }
.mcp-row { display: grid; grid-template-columns: 1.2fr 1fr 1fr; gap: 8px; padding: 6px 4px; border-bottom: 1px solid #e4e7ec; }
.mcp-row b { font-weight: 400; } .mcp-row--head b { font-weight: 600; color: #5b6170; font-size: 11px; }
.mcp-staff { display: flex; align-items: center; gap: 4px; margin-top: 2px; color: #3b4150; font-size: 11px; }
.mcp-staff i { width: 20px; height: 20px; border-radius: 50%; display: grid; place-items: center; background: #1488FC; color: #fff; font: 600 8.5px/1 var(--sc-font-sans, sans-serif); font-style: normal; }
.mcp-staff i + i { margin-left: -8px; background: #0d9b7a; margin-right: 6px; box-shadow: 0 0 0 2px #f6f7f9; }
@media (prefers-reduced-motion: reduce) { .mcp-chat, .mcp-chat > * { transition: none; filter: none; } }
@media (max-width: 1024px) {
  .mcp-asked-layout { grid-template-columns: 1fr; }
  .mcp-asked-side { gap: 0; }
  .mcp-window { display: none; }   /* tablets + phones: the cards alone */
  .mcp-asked-cards { margin-top: 32px; gap: 16px; }
}
/* hero: one centred column (copy, button, then the hub) */
.mcp-hero { min-height: 0 !important; padding-bottom: clamp(56px, 8vh, 96px) !important; }
.mcp-hero .hero-inner { display: flex !important; flex-direction: column; align-items: center; text-align: center; max-width: min(1000px, calc(100vw - 32px)) !important; margin: 0 auto; }
.mcp-hero .hero-text { align-items: center !important; text-align: center !important; max-width: 820px; transform: none !important; }
.mcp-hero .hero-h1, .mcp-hero .hero-subtitle { text-align: center !important; margin-left: auto; margin-right: auto; }
.mcp-hero .hero-subtitle { max-width: 680px; }
.mcp-hero .hero-cta-stack { align-items: center !important; margin-top: 32px; transform: none !important; }
@media (max-width: 768px) { .mcp-hero { padding-top: calc(48px + var(--sc-nav-overlap, 69px)) !important; } .mcp-hero-pills { margin-bottom: 20px; } }
.mcp-hero-pills { display: inline-flex; gap: 18px; margin: 0 auto 24px; padding: 8px 16px; list-style: none; border-radius: 999px; background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.16); }
.mcp-hero-pills li { display: inline-flex; align-items: center; gap: 8px; font: 500 13px/1 var(--sc-font-sans, sans-serif); color: #fff; }
.mcp-hero-pills li::before { content: ''; width: 6px; height: 6px; border-radius: 50%; background: #7FDDC1; }
.mcp-hub { width: 100%; margin-top: clamp(40px, 6vh, 64px); background: radial-gradient(circle at 50% 48.5%, rgba(20,136,252,0.32), rgba(20,136,252,0) 120px) no-repeat; }   /* Bolt's halo, static, outside the SVG */
.mcp-hub.is-off * { animation-play-state: paused !important; }
.mcp-hub-svg { display: block; width: 100%; height: auto; overflow: visible; will-change: transform; transform: translateZ(0); contain: layout paint style; }   /* its own layer: the lights repaint the hub only, never the page under the sticky nav (Gary's 4.38 recording) */
.mcp-hub { contain: layout style; }
.mcp-hub-svg--narrow { display: none; }
@media (max-width: 640px) { .mcp-hub-svg--wide { display: none; } .mcp-hub-svg--narrow { display: block; max-width: 360px; margin: 0 auto; } }
.mcp-line { fill: none; stroke: rgba(110,150,220,0.5); stroke-width: 1.5; }
.mcp-pulse { fill: none; stroke: #7cbfff; stroke-width: 2.2; stroke-linecap: round; stroke-dasharray: 10 200; stroke-dashoffset: 0; opacity: 0; animation: mcp-pulse var(--dur, 3.4s) cubic-bezier(0.45,0,0.55,1) infinite; animation-delay: var(--del, 1.4s); }
@keyframes mcp-pulse { 0% { stroke-dashoffset: 0; opacity: 0; } 6% { opacity: 1; } 40% { stroke-dashoffset: -90; opacity: 1; } 46%, 54% { stroke-dashoffset: -90; opacity: 0; } 60% { opacity: 1; } 94% { stroke-dashoffset: 0; opacity: 1; } 100% { stroke-dashoffset: 0; opacity: 0; } }
.mcp-pulse--glow { stroke: rgba(124,191,255,0.35); stroke-width: 7; }
.mcp-node-ring { fill: none; stroke: #7cbfff; stroke-width: 1.5; opacity: 0; animation: mcp-tile-ping var(--dur, 3.4s) ease-out infinite; animation-delay: var(--del, 1.4s); }
@keyframes mcp-tile-ping { 0%, 92% { opacity: 0; } 97% { opacity: 1; } 100% { opacity: 0; } }
.mcp-term { fill: #1f2229; stroke: #fff; stroke-width: 1.5; }
.mcp-term-txt { fill: #fff; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-weight: 700; }
.mcp-node-tile { fill: #fff; stroke: rgba(124,160,230,0.45); stroke-width: 1; }
.mcp-node-box { fill: #0e1430; stroke: rgba(124,160,230,0.45); stroke-width: 1; }
.mcp-node-dot { fill: #fff; stroke: rgba(124,160,230,0.5); stroke-width: 1; filter: drop-shadow(0 6px 14px rgba(10,20,50,0.35)); }
.mcp-line--more { stroke-dasharray: 2 6; stroke-linecap: round; }
/* light mode: the hero runs blue to white, so the lines need ink, not light (Gary) */
html[data-theme="light"] .mcp-line { stroke: rgba(14,40,100,0.42); stroke-width: 1.6; }
html[data-theme="light"] .mcp-pulse { stroke: #1488FC; }
html[data-theme="light"] .mcp-pulse--glow { stroke: rgba(20,136,252,0.28); }
html[data-theme="light"] .mcp-node-ring { stroke: #1488FC; }
html[data-theme="light"] .mcp-bolt-ring { stroke: rgba(20,136,252,0.75); stroke-width: 1.8; }
html[data-theme="light"] .mcp-bolt-box { stroke: rgba(20,136,252,0.6); }
.mcp-node-tile--more { fill: rgba(124,160,230,0.08); stroke: rgba(124,160,230,0.6); stroke-dasharray: 4 4; filter: none; }
.mcp-more-dot { fill: rgba(124,160,230,0.9); stroke: none; transform-box: fill-box; transform-origin: center; animation: mcp-more-dot 1.6s ease-in-out infinite; animation-delay: calc(var(--k) * 0.16s); }
/* typing-style wave: each dot lifts and brightens in turn, then the three rest together (Gary) */
@keyframes mcp-more-dot { 0%, 60%, 100% { transform: translateY(0); opacity: 0.45; } 30% { transform: translateY(-28%); opacity: 1; } }
@media (prefers-reduced-motion: reduce) { .mcp-more-dot { animation: none; opacity: 0.9; } }
.mcp-node-txt { fill: #fff; font-family: var(--sc-font-sans, sans-serif); font-weight: 600; }
.mcp-node-txt--more { fill: rgba(124,160,230,0.9); font-weight: 500; }
.mcp-node-txt--under { fill: #0e1430; font-weight: 600; }
.mcp-node-txt--more.mcp-node-txt--under { fill: rgba(14,20,48,0.6); }
html[data-theme="dark"] .mcp-node-txt--more.mcp-node-txt--under { fill: rgba(255,255,255,0.6); }
html[data-theme="dark"] .mcp-node-txt--under { fill: #fff; }
.mcp-bolt { transform-box: fill-box; transform-origin: center; animation: mcp-bolt-in .55s cubic-bezier(0.34,1.56,0.64,1) .15s both; }
@keyframes mcp-bolt-in { from { opacity: 0; transform: scale(0.6); } to { opacity: 1; transform: none; } }
.mcp-line:not(.mcp-line--more) { stroke-dasharray: 100 100; stroke-dashoffset: -100; animation: mcp-line-draw .7s cubic-bezier(0.45,0,0.25,1) both; animation-delay: calc(0.5s + var(--i) * 0.1s); }
@keyframes mcp-line-draw { to { stroke-dashoffset: 0; } }
.mcp-line--more { opacity: 0; animation: mcp-fade .6s ease both; animation-delay: calc(0.5s + var(--i) * 0.1s + 0.3s); }
@keyframes mcp-fade { to { opacity: 1; } }
.mcp-node { transform-box: fill-box; transform-origin: center; animation: mcp-node-in .6s cubic-bezier(0.34,1.56,0.64,1) both; animation-delay: calc(1.05s + var(--i) * 0.1s); }
@keyframes mcp-node-in { from { opacity: 0; transform: scale(0.7); } to { opacity: 1; transform: none; } }
.mcp-bolt-box { stroke: rgba(124,191,255,0.32); stroke-width: 1; }
.mcp-orb-a { stop-color: #1b2646; } .mcp-orb-b { stop-color: #0f1630; } .mcp-orb-c { stop-color: #080b17; }
.mcp-rim-a { stop-color: rgba(200,225,255,0.22); } .mcp-rim-b { stop-color: rgba(200,225,255,0); }   /* a whisper of top light, not a glossy rim (Gary: "looks cheap") */
.mcp-b-ice { stop-color: #cfe3ff; }
.mcp-bolt-orbit { fill: none; stroke: rgba(124,191,255,0.45); stroke-width: 1.4; stroke-dasharray: 1.5 7; stroke-linecap: round; transform-box: fill-box; transform-origin: center; animation: mcp-orbit 28s linear infinite; }
@keyframes mcp-orbit { to { transform: rotate(360deg); } }
html[data-theme="light"] .mcp-orb-a { stop-color: #3a9dff; } html[data-theme="light"] .mcp-orb-b { stop-color: #1488FC; } html[data-theme="light"] .mcp-orb-c { stop-color: #0a5fc4; }
html[data-theme="light"] .mcp-rim-a { stop-color: rgba(255,255,255,0.3); }
html[data-theme="light"] .mcp-b-ice { stop-color: #e6f1ff; }
html[data-theme="light"] .mcp-bolt-orbit { stroke: rgba(20,100,220,0.5); }
.mcp-bolt-ring { fill: none; stroke: rgba(124,191,255,0.4); stroke-width: 1.2; opacity: 0; animation: mcp-ring 2.6s ease-out infinite; animation-delay: 1.4s; transform-box: fill-box; transform-origin: center; }   /* its own slow breath: the lines arrive out of step */
@keyframes mcp-ring { 0% { opacity: 0; transform: scale(0.9); } 25% { opacity: 0.9; } 100% { opacity: 0; transform: scale(1.32); } }
@media (prefers-reduced-motion: reduce) { .mcp-bolt-orbit { animation: none; } .mcp-pulse, .mcp-bolt-ring { animation: none; opacity: 0; } .mcp-node, .mcp-bolt, .mcp-line, .mcp-line--more { animation: none; opacity: 1; stroke-dashoffset: 0; } }
/* cost tile: the task's slice grows into the plan bar while its tokens count up */
.mcp-ui-spin { display: inline-block; width: 9px; height: 9px; margin-right: 6px; border-radius: 50%; border: 1.5px solid #c9d3e3; border-top-color: #1488FC; vertical-align: -1px; animation: mcp-spin .8s linear infinite; }
@keyframes mcp-spin { to { transform: rotate(360deg); } }
.mcp-ui-plan-bar { display: flex; height: 8px; border-radius: 999px; background: #e3f3ec; overflow: hidden; }
.mcp-ui-plan-bar i { display: block; height: 100%; }
.mcp-ui-used { width: 15%; background: #c3cad6; }
.mcp-ui-task { width: 0; background: #F59E0B; transition: width .9s cubic-bezier(0.22,1,0.36,1) .15s; }
.rx-tile:is(:hover, .is-live) .mcp-ui-task { width: 4%; }
.mcp-ui-meter b [data-mcp-count] { font-variant-numeric: tabular-nums; }
.mcp-consent-card--chat { padding: 4px 0 2px; font-size: 10.5px; }
.mcp-consent-card--chat b { font-size: 11.5px; } .mcp-consent-card--chat small { font-size: 10px; }
.rx-tile--parcel .rx-float.mcp-float { height: auto !important; overflow: visible; }
/* tile cards = assistant-chat moments: a message from you, then Claude's answer with what Bolt did */
.rx-tile .rx-float.mcp-float { width: 268px !important; height: auto !important; display: flex; flex-direction: column; gap: 6px; padding: 6px; border-radius: 16px; background: rgba(255,255,255,0.2); border: 1px solid rgba(255,255,255,0.28); -webkit-backdrop-filter: none !important; backdrop-filter: none !important;   /* no live blur: hovering the tiles made the sticky nav drop frames (Gary's 4.45 recording) */ box-shadow: inset 0 1px 0 rgba(255,255,255,0.3), 0 30px 60px -22px rgba(0,0,0,0.75); color: #111318; font: 400 11.5px/1.4 var(--sc-font-sans, sans-serif); }
.rx-tile--app .rx-float.mcp-float { transform: scale(var(--s, 1)); }
.mcp-ui-ask { align-self: flex-end; max-width: 86%; margin: 0; padding: 7px 10px; border-radius: 11px 11px 3px 11px; background: #1f2229; color: #fff; font-size: 11.5px; }
.mcp-ui { display: flex; flex-direction: column; gap: 7px; padding: 10px 11px 11px; border-radius: 11px; background: rgba(255,255,255,0.94); }
.mcp-ui-who { display: flex; align-items: center; gap: 6px; margin: 0; font-weight: 600; font-size: 11px; }
.mcp-ui-who span { width: 16px; height: 16px; border-radius: 5px; background: #fbeee8; display: grid; place-items: center; }
.mcp-ui-who svg { width: 10px; height: 10px; }
.mcp-ui-who em { font-style: normal; font-weight: 500; color: #8a90a0; }
.mcp-ui-sub { margin: 0; color: #5b6170; font-size: 10.5px; }
.mcp-ui-proj { display: flex; align-items: center; gap: 9px; padding: 7px; border-radius: 8px; background: #f3f4f7; }
.mcp-ui-thumb { width: 44px; height: 32px; border-radius: 5px; background-size: cover; background-position: 50% 0; flex: none; }
.mcp-ui-proj b { display: block; font-size: 11.5px; } .mcp-ui-proj small { color: #8a90a0; font-size: 10px; }
.mcp-ui-links { display: flex; gap: 5px; flex-wrap: wrap; }
.mcp-ui-links span { padding: 4px 8px; border-radius: 999px; background: #eef0f4; color: #3b4150; font-size: 10px; font-weight: 500; transition: background-color .3s ease, color .3s ease; }
.mcp-ui-search { display: flex; align-items: center; gap: 6px; margin: 0; padding: 5px 8px; border-radius: 7px; background: #eef0f4; color: #3b4150; font-size: 11px; }
.mcp-ui-search svg { width: 11px; height: 11px; color: #8a90a0; }
.mcp-ui-results { display: flex; flex-direction: column; }
.mcp-ui-results .mcp-ui-proj { background: none; padding: 5px 6px; margin-top: 2px; max-height: 44px; overflow: hidden; box-shadow: 0 0 0 0 rgba(20,136,252,0); transition: max-height .45s cubic-bezier(0.22,1,0.36,1), opacity .3s ease, margin .45s ease, padding .45s ease, box-shadow .35s ease .25s, background-color .35s ease .25s; }
.mcp-ui-results .mcp-ui-thumb { width: 34px; height: 24px; }
.rx-tile:is(:hover, .is-live) .mcp-ui-results .is-miss { max-height: 0; opacity: 0; margin-top: 0; padding-top: 0; padding-bottom: 0; }
.rx-tile:is(:hover, .is-live) .mcp-ui-results .is-hit { box-shadow: 0 0 0 1.5px #1488FC; background: #f5f9ff; }
.mcp-ui-links { max-height: 0; opacity: 0; transform: translateY(-4px); overflow: hidden; transition: max-height .4s ease .35s, opacity .35s ease .35s, transform .4s cubic-bezier(0.22,1,0.36,1) .35s; }
.rx-tile:is(:hover, .is-live) .mcp-ui-links { max-height: 30px; opacity: 1; transform: none; }
.mcp-ui-links span { background: #e3effe; color: #0b63c0; }
.mcp-ui-links span.is-live { display: inline-flex; align-items: center; gap: 5px; background: #dff6ee; color: #0b7a5c; }
.mcp-ui-links span.is-live::before { content: ''; width: 6px; height: 6px; border-radius: 50%; background: #2dbf8c; }
.mcp-ui-plan { margin: 0; padding-left: 16px; display: flex; flex-direction: column; gap: 2px; color: #3b4150; }
.mcp-ui-btns { display: flex; align-items: center; gap: 9px; }
.mcp-ui-btn { display: inline-flex; justify-content: center; padding: 6px 10px; border-radius: 6px; background: #1488FC; color: #fff; font-weight: 600; font-size: 10.5px; transition: background-color .3s ease .15s; }
.mcp-ui-btn--full { display: flex; }
.mcp-ui-btn .rx-sw > i, .mcp-consent-btn .rx-sw > i { justify-self: center; }   /* both labels share one slot sized to the longer: centre the shorter (Gary) */
.rx-tile:is(:hover, .is-live) .mcp-ui-btn { background: #0d9b7a; }
.mcp-ui-ghost { color: #5b6170; font-size: 10.5px; }
.mcp-ui-seg { display: grid; grid-template-columns: 1fr 1fr; padding: 3px; border-radius: 7px; background: #eef0f4; font-size: 10.5px; text-align: center; }
.mcp-ui-seg span { padding: 5px 0; border-radius: 5px; color: #5b6170; }
.mcp-ui-seg .is-on { background: #fff; color: #111318; font-weight: 600; box-shadow: 0 1px 2px rgba(0,0,0,0.12); }
.mcp-ui-done { margin: 0; font-size: 12px; } .mcp-ui-done b { color: #0b7a5c; }
.mcp-ui-meter { display: flex; justify-content: space-between; font-size: 10.5px; color: #5b6170; } .mcp-ui-meter b { color: #111318; }
.mcp-ui-bar { display: block; height: 5px; border-radius: 999px; background: #eef0f4; overflow: hidden; }
.mcp-ui-bar i { display: block; height: 100%; width: 82%; border-radius: inherit; background: #1488FC; transition: width .9s cubic-bezier(0.22,1,0.36,1); }
.rx-tile:is(:hover, .is-live) .mcp-ui-bar i { width: 81%; }
.mcp-ui-read { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 4px; }
.mcp-ui-read li { display: flex; justify-content: space-between; padding: 4px 0; border-bottom: 1px solid #eef0f4; font-size: 10.5px; color: #5b6170; } .mcp-ui-read b { color: #111318; font-weight: 600; }
.mcp-ui-status { margin: 0; font-size: 10.5px; font-weight: 600; color: #0b63c0; }
.rx-tile:is(:hover, .is-live) .mcp-ui-status { color: #0b7a5c; }
/* one-moment cards (2026-12-01): same width and frame on every tile */
.rx-tile .rx-float.mcp-float { --s: 1; width: 240px !important; }   /* one size on every tile: the template shrinks the small tiles to 0.8 */
.mcp-ui--one { gap: 8px; padding: 10px 11px; min-height: 52px; box-sizing: border-box; justify-content: center; }   /* one height on all six (Gary: the text-only card read short) */
.mcp-ui--row { flex-direction: row; align-items: center; justify-content: space-between; }
.mcp-ui--one .mcp-ui-sub { font-size: 11px; color: #3b4150; } .mcp-ui--one .mcp-ui-sub b { color: #111318; font-weight: 600; }
.mcp-ui--one > .mcp-ui-proj { padding: 0; background: none; box-shadow: none; }
.mcp-ui--one > .mcp-ui-proj .mcp-ui-thumb { transition: box-shadow .35s ease .2s; }
.rx-tile:is(:hover, .is-live) .mcp-ui--one > .mcp-ui-proj .mcp-ui-thumb { box-shadow: 0 0 0 1.5px #1488FC; }
.rx-tile:is(:hover, .is-live) .mcp-ui--one > .mcp-ui-proj small { color: #0b63c0; }
.mcp-ui-seg--flip { position: relative; }
.mcp-ui-seg--flip span { position: relative; z-index: 1; transition: color .35s ease; }
.mcp-ui-seg--flip i { position: absolute; z-index: 0; top: 3px; bottom: 3px; left: 3px; width: calc(50% - 3px); border-radius: 5px; background: #fff; box-shadow: 0 1px 2px rgba(0,0,0,0.12); transition: transform .45s cubic-bezier(0.22,1,0.36,1), background-color .35s ease .2s; }
.mcp-ui-seg--flip span:first-of-type { color: #111318; font-weight: 600; }
.rx-tile:is(:hover, .is-live) .mcp-ui-seg--flip i { transform: translateX(100%); background: #1488FC; }
.rx-tile:is(:hover, .is-live) .mcp-ui-seg--flip span:first-of-type { color: #5b6170; font-weight: 400; }
.rx-tile:is(:hover, .is-live) .mcp-ui-seg--flip span:last-of-type { color: #fff; font-weight: 600; }
.mcp-ui--one .mcp-ui-plan-bar { height: 6px; }
.mcp-ui-ok { color: #0b7a5c; font-weight: 700; font-size: 12px; }
.mcp-ui-ok .mcp-ui-spin { margin: 0; }
.mcp-ui--one .mcp-consent-logos { margin: 0; }
/* title on top, card pinned to the bottom-left of every tile, so the six line up whatever the title wraps to (Gary, 2026-12-01) */
.rx-bento :is(.rx-tile--web, .rx-tile--crm) .rx-desc { max-width: none; }
html:not(.mcp-tiles-bottom) .rx-bento .rx-tile .rx-copy { order: -1; }
.rx-bento .rx-tile .rx-stage { position: static; }
.rx-bento .rx-tile .rx-float.mcp-float { top: auto; right: auto; left: 24px; bottom: 24px; transform-origin: 0 100%; }
html.mcp-tiles-bottom .rx-bento .rx-tile .rx-float.mcp-float { bottom: 150px; }
html.mcp-tiles-bottom .rx-bento .rx-tile { background: #111; }
/* the small tiles' photos frame heads at the very top: start them below the title, the tile's dark ground fades into them */
html:not(.mcp-tiles-bottom) .rx-bento :is(.rx-tile--app, .rx-tile--calc, .rx-tile--tenant, .rx-tile--parcel) .rx-photo { top: 96px; height: calc(100% - 96px); -webkit-mask-image: linear-gradient(to bottom, transparent 0, #000 64px); mask-image: linear-gradient(to bottom, transparent 0, #000 64px); }
.rx-bento .rx-tile { background: #0b0d12; }
html:not(.mcp-tiles-bottom) .rx-bento .rx-tile .rx-scrim { background: linear-gradient(to bottom, rgba(5,8,16,0.82) 0%, rgba(5,8,16,0.45) 30%, rgba(5,8,16,0) 55%), linear-gradient(to top, rgba(5,8,16,0.35), rgba(5,8,16,0) 30%); }
@media (max-width: 768px) { .rx-tile .rx-float.mcp-float { width: min(268px, calc(100% - 48px)) !important; } }
/* "Sign in once" tile: an allow-access card in place of the parcel map */
.rx-map.mcp-consent { display: grid; place-items: center; background: #fff; color: #111318; }
.mcp-consent-card { display: flex; flex-direction: column; align-items: center; gap: 4px; padding: 6px 10px; text-align: center; font: 400 9.5px/1.3 var(--sc-font-sans, sans-serif); }
.mcp-consent-logos { display: flex; align-items: center; gap: 6px; margin-bottom: 4px; }
.mcp-consent-logos > span { width: 24px; height: 24px; border-radius: 7px; display: grid; place-items: center; }
.mcp-cl { background: #fbeee8; } .mcp-cl svg { width: 14px; height: 14px; }
.mcp-bl { background: #0b1020; } .mcp-bl svg { width: 19px; height: 6px; }
.mcp-consent-logos > i { width: 22px; border-top: 1.5px dashed #b7bfcc; }
.mcp-consent-card b { font-weight: 600; font-size: 10.5px; color: #111318; }
.mcp-consent-card small { font-size: 9px; color: #7a8090; }
.mcp-consent-btn { margin-top: 5px; padding: 5px 14px; border-radius: 6px; background: #1488FC; color: #fff; font-weight: 600; font-size: 10px; transition: background-color .3s ease .2s; }
.rx-tile--parcel:is(:hover, .is-live) .mcp-consent-btn { background: #0d9b7a; }
/* Bolt as the single b logomark wherever it sits beside Claude */
.mcp-b { display: inline-grid; place-items: center; width: 16px; height: 16px; border-radius: 4px; background: #0b1020; box-shadow: inset 0 0 0 1px rgba(255,255,255,0.12); flex: none; vertical-align: middle; }
.mcp-b svg { width: 9px; height: 9px; }
.mcp-who, .mcp-ui-who { gap: 5px !important; }
.mcp-who .mcp-b, .mcp-ui-who .mcp-b { margin-left: 1px; }
.mcp-ui-who span.mcp-b { background: #0b1020; width: 16px; height: 16px; border-radius: 4px; }
.mcp-ui-who span.mcp-b svg { width: 9px; height: 9px; }
.mcp-window-bar b { display: inline-flex; align-items: center; gap: 6px; line-height: 14px; }   /* the b chip is the status mark: no extra dot */
.mcp-window-bar b .mcp-b { width: 14px; height: 14px; } .mcp-window-bar b .mcp-b svg { width: 8px; height: 8px; }
.mcp-bl svg { width: 12px !important; height: 12px !important; }
#how-it-works .how-header .section-sub { max-width: 560px !important; }   /* staging's measure; production's route sets its own */
/* four steps: the template's timeline is built for three */
@media (min-width: 769px) { .how-steps.how-steps--four { grid-template-columns: repeat(4, 1fr); } }
.how-steps-wrap.line-active .how-step:nth-child(4) .how-step-node { animation: nodePop 0.45s cubic-bezier(0.34,1.56,0.64,1) 1.65s both; }
.how-steps-wrap.line-active .how-step:nth-child(4) .how-step-title { animation: howStepIn 0.9s cubic-bezier(0.25,0.46,0.45,0.94) 1.78s both; }
.how-steps-wrap.line-active .how-step:nth-child(4) .how-step-desc  { animation: howStepIn 0.9s cubic-bezier(0.25,0.46,0.45,0.94) 1.90s both; }
</style>
'''
out = out.replace('</head>', STYLE + '</head>', 1)
# review-only debugging switch (Gary's nav flashes): ?off=hub,chat,tiles,canvas turns suspects off one by one
DEBUG = """<script id="mcp-debug-off">(function(){var o=(new URLSearchParams(location.search).get('off')||'').split(',');o.forEach(function(k){if(k)document.documentElement.classList.add('mcp-off-'+k.trim());});if(new URLSearchParams(location.search).get('tiles')==='bottom')document.documentElement.classList.add('mcp-tiles-bottom');})();</script>
<style id="mcp-debug-off-css">
html.mcp-off-hub .mcp-hub { display: none !important; }
html.mcp-off-chat .mcp-window { display: none !important; }
html.mcp-off-tiles .rx-tile *, html.mcp-off-tiles .rx-tile { transition: none !important; animation: none !important; }
html.mcp-off-tiles .rx-bento { pointer-events: none; }
html.mcp-off-canvas canvas { display: none !important; }
html.mcp-off-canvas .hm-closing-video { display: none !important; }
</style>
"""
out = out.replace('</head>', DEBUG + '</head>', 1)
SCRIPT = """<script id="mcp-page-js">
(function () {
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  /* "Request access" links: land with the form centred on screen and the cursor in the email field (Gary: it stopped
     past the form, under the navbar) */
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href="#request"]'); if (!a) return;
    var strip = document.getElementById('request'); if (!strip) return;
    e.preventDefault();
    var r = strip.getBoundingClientRect();
    window.scrollTo({ top: Math.max(0, scrollY + r.top - (innerHeight - r.height) / 2), behavior: reduce ? 'auto' : 'smooth' });
    var input = strip.querySelector('input[type="email"]');
    if (input) setTimeout(function () { input.focus({ preventScroll: true }); }, reduce ? 0 : 600);
  });
  function fmt(el, v) {
    var f = el.dataset.mcpFmt, n = Math.round(v);
    if (f === 'pct') return n + '%';
    if (f === 'int') return String(n);
    if (f === 'msgs') return n + ' messages';
    return n.toLocaleString('en-US') + ' tokens';
  }
  document.querySelectorAll('.rx-tile').forEach(function (tile) {
    var els = [].slice.call(tile.querySelectorAll('[data-mcp-count]')); if (!els.length) return;
    var t = 0, raf = 0;
    function run(to) {
      cancelAnimationFrame(raf);
      var from = t, start = performance.now(), dur = reduce ? 1 : 1100;
      function step(now) {
        var k = Math.min(1, (now - start) / dur), e = 1 - Math.pow(1 - k, 3); t = from + (to - from) * e;
        els.forEach(function (el) { var r = el.dataset.mcpCount.split(',').map(Number); el.textContent = fmt(el, r[0] + (r[1] - r[0]) * t); });
        if (k < 1) raf = requestAnimationFrame(step);
      }
      raf = requestAnimationFrame(step);
    }
    tile.addEventListener('mouseenter', function () { setTimeout(function () { run(1); }, 150); });
    tile.addEventListener('mouseleave', function () { run(0); });
    tile.addEventListener('rx-live', function (e) { run(e.detail ? 1 : 0); });
  });
})();
/* the hub animates only while it is on screen (an offscreen SVG repainting every frame made the sticky nav drop a frame) */
(function () {
  var hub = document.querySelector('.mcp-hub'); if (!hub || !('IntersectionObserver' in window)) return;
  new IntersectionObserver(function (es) { hub.classList.toggle('is-off', !es[0].isIntersecting); }).observe(hub);
})();
/* the request card at the reading line drives the pinned chat (desktop only: the chat is hidden below 1025) */
(function () {
  var cards = [].slice.call(document.querySelectorAll('.mcp-asked-cards .unlock-card'));
  var chats = [].slice.call(document.querySelectorAll('.mcp-chat'));
  if (!cards.length || !chats.length) return;
  var cur = -1, raf = 0;
  function set(i) {
    if (i === cur) return; cur = i;
    cards.forEach(function (c, k) { c.classList.toggle('is-current', k === i); });
    chats.forEach(function (c, k) { var on = k === i; c.classList.toggle('is-on', on); if (on) c.removeAttribute('aria-hidden'); else c.setAttribute('aria-hidden', 'true'); });
  }
  /* a clicked card holds the chat until the page has scrolled on by ~a card (Gary: clicking a box changes the visual) */
  var heldAt = null;
  function pick() {
    raf = 0;
    if (heldAt !== null) { if (Math.abs(scrollY - heldAt) < 160) return; heldAt = null; }
    /* the last card whose top has passed 40% of the screen; the first one until then */
    var line = innerHeight * 0.4, best = 0;
    cards.forEach(function (c, k) { if (c.getBoundingClientRect().top < line) best = k; });
    set(best);
  }
  cards.forEach(function (c, k) {
    c.setAttribute('role', 'button'); c.setAttribute('tabindex', '0');
    c.setAttribute('aria-label', 'Show this request in the chat: ' + (c.querySelector('.unlock-title') || c).textContent.trim());
    function choose() { heldAt = scrollY; set(k); }
    c.addEventListener('click', choose);
    c.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); choose(); } });
  });
  addEventListener('scroll', function () { if (!raf) raf = requestAnimationFrame(pick); }, { passive: true });
  addEventListener('resize', pick);
  pick();
})();
</script>
"""
out = out.replace('</body>', SCRIPT + '</body>', 1)

dst = os.path.join(ROOT, 'marketing/solutions/bolt-mcp')
os.makedirs(dst, exist_ok=True)
open(os.path.join(dst, 'index.html'), 'w').write(out)
print('wrote marketing/solutions/bolt-mcp/index.html', len(out))
