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
DESC = 'Bolt MCP connects to Claude, ChatGPT, Cursor, Codex and more, so you can ask for changes right in the chat. Bolt applies them, shows you what it did, and publishes when you’re ready.'
sub1(r'<title>.*?</title>', '<title>%s — staging</title>' % E(TITLE))
out = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', lambda m: m.group(1) + E(DESC), out)
out = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(TITLE), out)

# ── hero ──
sub1(r'<h1 class="hero-h1">.*?</h1>\s*<p class="hero-subtitle">.*?</p>',
     '<h1 class="hero-h1">Bolt, inside the <span class="hero-h1-kw">assistant</span> you already use</h1>  <p class="hero-subtitle">%s</p>' % E(DESC))
sub1(r'(<div class="hero-cta-stack">\s*<div class="hero-btn-group">\s*<a href=")[^"]*(" class="hero-btn-primary">.*?<span>)[^<]*(</span><span>)[^<]*', lambda m: m.group(1) + '#request' + m.group(2) + 'Request access' + m.group(3) + 'Request access')
# collage: two people at work + the deck = three client sites, each prompt a request sent from the assistant
imgs = list(re.finditer(r'<img class="hero-uc-img" src="[^"]*" alt="[^"]*" style="object-position:[^"]*"', out))
assert len(imgs) == 2
for m, (img, alt, pos) in reversed(list(zip(imgs, [('collage-desk', 'A freelancer at her desk with an assistant chat open', '50% 30%'), ('founder-coffee', 'A studio owner checking a site update on his laptop', '50% 25%')]))):
    out = out[:m.start()] + '<img class="hero-uc-img" src="%s%s.webp" alt="%s" style="object-position:%s"' % (PEOPLE, img, E(alt), pos) + out[m.end():]
sub1(r'aria-label="Three client projects[^"]*"', 'aria-label="Three client sites updated from an assistant chat with Bolt MCP"')
DECK = [('sol-bellavista', 0.5, 'Read my notes from the Bella Vista call and add their private dining menu to the site.'),
        ('sol-pilates', 0.5, 'Here’s the spec we just finished. Build the class pass page in my studio project, and show me the plan first.'),
        ('sol-ember', 0.5, 'Prices go up in January. Update the shop to match the price sheet I just shared.')]
cards = re.findall(r'          <div class="re-deck-card".*?</div>\n', out)
assert len(cards) == 3
for old, (img, scroll, prompt) in zip(cards, DECK):
    out = out.replace(old, '          <div class="re-deck-card" data-scroll="%s" data-prompt="%s"><img src="%s%s.webp" alt="" decoding="async"></div>\n' % (scroll, E(prompt), SHOTS, img), 1)
sub1(r'(<p class="re-deck-prompt-text" id="re-deck-prompt-text">)[^<]*', lambda m: m.group(1) + E(DECK[0][2]))
# floating cards: a request arrives from Claude, the board moves a project from preview to live
crm = ('          <div class="hv-tile hv-tile--apps hv-tile--crm rx-ui rx-crm" data-new-name="Bella Vista" data-new-sub="New request">\n            <div class="rx-cols">\n'
       '              <div class="rx-col"><p><span class="rx-stage-dot" style="--d:#F59E0B"></span>Preview <span class="rx-n"><i>2</i><i>1</i></span></p><div class="rx-deal rx-deal--hot"><span class="rx-deal-txt"><b>Bluebird Dental</b><small><span class="rx-sw"><i>2 files changed</i><i>Published</i></span></small></span></div><div class="rx-deal"><span class="rx-deal-txt"><b>Harbor Yoga</b><small>Plan ready</small></span></div></div>\n'
       '              <div class="rx-col"><p><span class="rx-stage-dot" style="--d:#0d9b7a"></span>Live <span class="rx-n"><i>1</i><i>2</i></span></p><div class="rx-deal"><span class="rx-deal-txt"><b>Ember &amp; Oak</b><small>Prices updated</small></span></div></div>\n'
       '            </div>\n          </div>\n')
sub1(r'          <div class="hv-tile hv-tile--apps.*?\n          </div>\n(?=          <div class="hv-tile hv-toast)', crm)
sub1(r'(<div class="hv-tile hv-toast hv-tile--inq"><b>)[^<]*', lambda m: m.group(1) + 'Claude')

# ── example prompts: Donald's five (captures are stand-ins until real ones exist) ──
PROMPTS = [('After a client call', 'Read the notes from my call with Bluebird Dental and make the changes on their site.', 'sol-bellavista'),
           ('From a finished spec', 'Here’s the spec we just finished. Build it in my Harbor Yoga project, and show me the plan first.', 'sol-pilates'),
           ('When prices change', 'Prices go up in January and we’re closed on the 26th. Update the site to match the price sheet I just shared.', 'sol-ember'),
           ('When a customer reports a bug', 'A customer says the booking form doesn’t send. Find out why, fix it, and show me before it goes live.', 'sol-attendly'),
           ('From a spreadsheet you already keep', 'Here’s the spreadsheet I track bookings in. Turn it into an app my two staff can sign in to.', 'sol-kitchen')]
btns = ''.join('<button type="button" class="uc2-pg-item%s" role="tab" aria-selected="%s" aria-controls="uc2-pg-panel" data-prompt="%s" data-shot="%s%s.webp"><i class="uc2-pg-timer" aria-hidden="true"></i><span class="uc2-pg-label">%s</span><span class="uc2-pg-body"><span class="uc2-pg-text">%s</span></span></button>'
               % (' is-active' if i == 0 else '', 'true' if i == 0 else 'false', E(p), SHOTS, shot, E(l), E(p)) for i, (l, p, shot) in enumerate(PROMPTS))
sub1(r'(<div class="uc2-pg-list"[^>]*>).*?(</div>\s*<div class="uc2-pg-panel")', lambda m: m.group(1) + btns + m.group(2))
sub1(r'(<img class="uc2-pg-shot" src=")[^"]*(" alt=")[^"]*', lambda m: m.group(1) + SHOTS + PROMPTS[0][2] + '.webp' + m.group(2) + 'Example built with Bolt: ' + E(PROMPTS[0][0]))
sub1(r'(<textarea id="uc2-pg-input"[^>]*data-example=")[^"]*(">)[^<]*', lambda m: m.group(1) + E(PROMPTS[0][1]) + m.group(2) + E(PROMPTS[0][1]))
sub1(r'(<section class="section uc2-pg" id="example-prompts">.*?<p class="section-eyebrow[^"]*">)[^<]*(</p>\s*<h2 class="section-headline">)[^<]*',
     lambda m: m.group(1) + 'What people do with it' + m.group(2) + 'Say it once, where you already said it')
sub1(r'(<section class="section uc2-pg" id="example-prompts">.*?<h2 class="section-headline">[^<]*</h2>)',
     lambda m: m.group(1) + '\n      <p class="section-sub">The notes, specs and spreadsheets your assistant already has are the prompt. Here’s what early users asked for.</p>')

# ── no stats strip, template rail or customer stories (private beta) ──
cut('<section class="section why-section">', '</section>')
cut('<section class="section tmpl-section" id="templates">', '</section>')
cut('<section class="section hm-stories">', '</section>')
cut('<div class="why-who-transition" aria-hidden="true">', '</div>')

# ── the six tiles = what it unlocks ──
def t(d): return d
TILES = [
  dict(kind='web', href='', title='Find any project', desc='Look up any project by name. One call returns its editor link, its preview and its live site.',
       photo=('agencies-middle', '50% 25%'), domain='bluebird-dental.bolt.host', shot='sol-bellavista',
       toast=('#D97757', 'C', 'list_projects &middot; 1 match', 'bluebird-dental &middot; editor, preview, live')),
  dict(kind='app', href='', title='Publish on your say-so', desc='Push to preview or straight to production. Publishing is a separate step with an explicit target every time.',
       photo=('founder-agency', '50% 20%'), notif=('Claude', 'Publish bluebird-dental to production?'), bg=('sol-bellavista', '50% 3%'),
       price='Production', name='bluebird-dental', loc='Target chosen by you', cta=('Approve &amp; publish', 'Live &check;')),
  dict(kind='crm', href='', title='Ask for a change', desc='Send Bolt’s agent a prompt, the same way you would in the app. Want to see the plan first? Ask for it.',
       photo=('smb-middle', '50% 20%'), cols=[
         ('Asked', None, [('#D97757', 'C', 'Holiday hours', 'From Claude &middot; now')]),
         ('Plan ready', '#F59E0B', [('#0d9b7a', 'NP', 'New-patient form', ('Plan &middot; 3 steps', 'Approved')), ('#EC4899', 'PS', 'Price sheet', 'Plan &middot; 1 step')], (2, 1)),
         ('Done', '#1488FC', [('#1488FC', 'BF', 'Booking fix', '2 files changed')], (1, 2))]),
  dict(kind='calc', href='', title='See the result, know the cost', desc='Each task comes back with Bolt’s reply plus the tokens it spent. No surprises on the bill.',
       photo=('collage-laptop', '50% 30%'), head='Task complete', big_lbl='Bolt’s reply', big='Done &middot; 2 files',
       r1=('Tokens used', '0.8,1.2', 'pct', '0.8%', 30), r2=('Read / change', '80,65', 'split', '80 / 20', 80), net=('Plan left this month', '99.2,98.8', 'pct', '99.2%')),
  dict(kind='list', href='', title='Read the whole project', desc='Your assistant reads the project’s files plus its full conversation with Bolt, so it starts with the whole picture.',
       photo=('re-middle', '50% 18%'), head='bluebird-dental', chip='Full history', rows=[
         ('#1488FC', 'TS', 'src/pages/Home.tsx', 'Edited 2 hours ago', ('ok', 'Read')),
         ('#0d9b7a', 'CH', 'Chat with Bolt', '142 messages &middot; read <span class="rx-sw"><i>96</i><i>142</i></span>', ('flip', 'Reading', 'Read'))]),
  dict(kind='map', href='', title='Sign in once', desc='Connect with your Bolt account in the browser, the same sign-in you already use. No API keys to copy around.',
       photo=('agencies-right', '50% 12%'), card=('Bolt account', [('Claude', 'Connected'), ('Cursor', 'Connected'), ('API keys', 'None')])),
]
tiles = []
bento_src = re.search(r'<section class="section re-uc-section" id="use-cases">.*?</section>', out, re.S).group(0)
parcel = re.search(r'      <a class="rx-tile rx-tile--parcel".*?</a>\n', bento_src, re.S).group(0)
for d in TILES:
    if d['kind'] == 'map':
        m = parcel
        m = re.sub(r'src="[^"]*" alt="" loading="lazy" decoding="async" style="object-position:[^"]*"', 'src="%s%s.webp" alt="" loading="lazy" decoding="async" style="object-position:%s"' % (PEOPLE, d['photo'][0], d['photo'][1]), m, count=1)
        m = re.sub(r'<div class="rx-parcel-card">.*?</div>', '<div class="rx-parcel-card"><b>%s</b><dl>%s</dl></div>' % (d['card'][0], ''.join('<dt>%s</dt><dd>%s</dd>' % r for r in d['card'][1])), m, flags=re.S)
        m = re.sub(r'<h3 class="rx-title">[^<]*</h3><p class="rx-desc">[^<]*</p>', '<h3 class="rx-title">%s</h3><p class="rx-desc">%s</p>' % (d['title'], d['desc']), m)
        tiles.append(m)
    else:
        tiles.append(tb.tile(d))
bento = re.sub(r'(<div class="rx-bento">\n).*(    </div>\n  </div>\n</section>)$', lambda m: m.group(1) + ''.join(tiles) + m.group(2), bento_src, flags=re.S)
bento = re.sub(r'href="https://bolt\.new/use-cases/[^"]*"', 'href="#how-it-works"', bento)
bento = re.sub(r'(<p class="section-eyebrow[^"]*">)[^<]*(</p>\s*<h2 class="section-headline">)[^<]*(</h2>\s*<p class="section-sub">)[^<]*',
               lambda m: m.group(1) + 'What it unlocks' + m.group(2) + 'Your assistant gets a seat in Bolt' + m.group(3) + 'One sign-in unlocks fourteen tools, all of them a message away in the chat you already have open.', bento)
assert bento.count('<a class="rx-tile') == 6
out = out.replace(bento_src, bento, 1)

# ── how it works: Donald's four steps (the template's classic timeline) ──
STEPS = [('Request access', 'Drop us the email on your Bolt account below. We’ll be in touch with an invite.'),
         ('Get your invite', 'You get a link that adds Bolt to Claude in one click, plus setup steps for Claude Code, Codex and Cursor.'),
         ('Approve once', 'Sign in with your Bolt account in the browser and allow the connection. That’s the whole setup.'),
         ('Ask for a change', 'Open a project, say what you need, check the result, publish. Then tell us what worked and what didn’t.')]
how = ('<section class="section how-section" id="how-it-works"> <div class="section-inner"> <div class="how-header dsa-reveal"> <p class="section-eyebrow eyebrow-scramble">Getting in</p> <h2 class="section-headline">Four steps to your first change</h2> <p class="section-sub">We’re inviting people in batches. Here’s what happens once you request access.</p> </div> '
       '<div class="how-steps-wrap"> <div class="how-line-track"></div> <div class="how-line-fill"></div> <div class="how-line-glow"></div> <div class="how-steps how-steps--four"> '
       + ''.join('<div class="how-step"> <div class="how-step-node"><span class="how-step-number">%02d</span></div> <h3 class="how-step-title">%s</h3> <p class="how-step-desc">%s</p> </div>' % (i + 1, E(a), E(b)) for i, (a, b) in enumerate(STEPS))
       + ' </div> </div> </div> </section>')
sub1(r'<section class="section how-section section--bordered hm-steps uc2-hiw".*?</section>', how)

# ── FAQ ──
FAQ = [('Which assistants does it work with?', 'Claude, ChatGPT, Claude Code, Codex and Cursor. If it can add an MCP server, it can connect to Bolt.'),
       ('Does it use my Bolt tokens?', 'Yes, the same way the app does. Asking for a change or starting a new project uses tokens from your plan. Reading projects, files and history is free, and every task tells you what it spent.'),
       ('Can it publish without asking me?', 'Publishing is its own step, and you choose preview or production each time. Assistants like Claude check with you before running anything marked as making changes, and publishing is marked that way. Nothing goes live until you say so.'),
       ('Which plan do I need?', 'Any paid Bolt plan during the beta. Free plans join at the public release.'),
       ('How do I get an invite?', 'Request access below with the email on your Bolt account. We’re letting people in a batch at a time and we’ll reach out when your spot opens.'),
       ('What if I hit a bug?', 'Tell us. That’s what a beta is for, and it’s the fastest way to get the rough edges fixed.')]
item = re.search(r'<div class="ms-faq-item">.*?</div></div>\s*</div>', out, re.S).group(0)
icon = re.search(r'<span class="ms-faq-icon">.*?</span>', item, re.S).group(0)
items = ' '.join('<div class="ms-faq-item"> <button class="ms-faq-q">%s%s</button>  <div class="ms-faq-a"><div class="ms-faq-a-inner"><p>%s</p>\n</div></div> </div>' % (E(q), icon, E(a)) for q, a in FAQ)
sub1(r'(<div class="ms-faq-list">).*?(</div>\s*</div>\s*</div>\s*</section>)', lambda m: m.group(1) + ' ' + items + ' ' + m.group(2))
sub1(r'(<p class="ms-faq-eyebrow eyebrow-scramble">FAQ</p>)\s*(</div>)', lambda m: m.group(1) + ' <h2 class="ms-faq-headline">Everything you need to know</h2> ' + m.group(2))

# ── closing band: request access (Donald's HubSpot strip; staging does not submit) ──
strip = ('<div class="card-form-strip is-carded js-hs-email-strip hm-closing-strip" id="request" data-hs-form="5e4c3bbf-7d84-450d-a81b-471bea85dee1"> <div class="card-strip-text"><p class="card-strip-sub">Request private beta access</p></div> '
         '<div class="hero-form-row"> <input type="email" class="hero-email-input" placeholder="Your work email" aria-label="Your work email"> <button class="hero-cta-button" type="submit"> <div class="btn-bg-hover"></div> <div class="btn-text-wrap"><div class="btn-text-inner"><span>Request access</span><span>Request access</span></div></div> </button> </div> </div>')
sub1(r'(<section class="hm-closing"> <p class="footer-eyebrow eyebrow-scramble">)[^<]*(</p> <div class="dsa-reveal"><h2 class="footer-headline">)[^<]*(</h2></div> <p class="hm-closing-sub">)[^<]*(</p> )<div class="re-prompt-shell hm-closing-prompt">.*?</div> </div> (<ul class="hm-trust">).*?(</ul>)',
     lambda m: m.group(1) + 'Want in?' + m.group(2) + 'Save your seat' + m.group(3) + 'Works with Claude, ChatGPT, Cursor, Codex and more. Send the email on your Bolt account and we’ll save you a seat in the beta.' + m.group(4) + strip + ' ' + m.group(5) + '<li>Private beta</li><li>No API keys required</li>' + m.group(6))

STYLE = '''<style id="mcp-page">/* Bolt MCP page (staging): the request-access strip sits where the closing band's prompt box was */
.hm-closing-strip { width: min(640px, 100%); margin: 32px auto 0; }
.hm-closing-strip .hero-form-row { display: flex; }
.hm-closing-strip .hero-email-input { flex: 1 1 auto; min-width: 0; }
@media (max-width: 768px) { .hm-closing-strip { margin-top: 24px; } }
/* four steps: the template's timeline is built for three */
@media (min-width: 769px) { .how-steps.how-steps--four { grid-template-columns: repeat(4, 1fr); } }
.how-steps-wrap.line-active .how-step:nth-child(4) .how-step-node { animation: nodePop 0.45s cubic-bezier(0.34,1.56,0.64,1) 1.65s both; }
.how-steps-wrap.line-active .how-step:nth-child(4) .how-step-title { animation: howStepIn 0.9s cubic-bezier(0.25,0.46,0.45,0.94) 1.78s both; }
.how-steps-wrap.line-active .how-step:nth-child(4) .how-step-desc  { animation: howStepIn 0.9s cubic-bezier(0.25,0.46,0.45,0.94) 1.90s both; }
</style>
'''
out = out.replace('</head>', STYLE + '</head>', 1)

dst = os.path.join(ROOT, 'marketing/solutions/bolt-mcp')
os.makedirs(dst, exist_ok=True)
open(os.path.join(dst, 'index.html'), 'w').write(out)
print('wrote marketing/solutions/bolt-mcp/index.html', len(out))
