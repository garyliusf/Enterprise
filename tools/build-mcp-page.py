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
# the pinned visual: an assistant chat replaying each request (illustrative tool calls; Donald's hero uses the same three)
CHATS = [
  [('list_projects', '"bluebird"', 'bluebird-dental'), ('send_prompt', 'bluebird-dental "Move the new-patient form above the hours…"', 'Done · 2 files changed'), ('publish_project', 'bluebird-dental --target preview', 'Preview is up')],
  [('list_projects', '"harbor yoga"', 'harbor-yoga'), ('send_prompt', 'harbor-yoga --plan "Build the class pass spec"', 'Plan ready · 4 steps')],
  [('list_projects', '"ember"', 'ember-and-oak'), ('send_prompt', 'ember-and-oak "January prices from the sheet, closed Dec 26"', 'Done · 3 files changed'), ('publish_project', 'ember-and-oak --target production', 'Live')],
  [('read_conversation', 'northside-bookings', '142 messages read'), ('send_prompt', 'northside-bookings "The booking form doesn’t send. Find out why and fix it"', 'Fixed · 1 file changed'), ('publish_project', 'northside-bookings --target preview', 'Preview is up')],
  [('create_project', '"Studio bookings"', 'studio-bookings'), ('send_prompt', 'studio-bookings "An app from this sheet, sign-in for 2 staff"', 'Done · 9 files')],
]
TOKENS = ['18k tokens', '6k tokens', '21k tokens', '24k tokens', '41k tokens']
REPLIES = ['Done. The new-patient form now sits above the opening hours, and the preview is ready for Bluebird to review.',
           'Here’s Bolt’s plan: a class pass page, a pricing table, checkout and a confirmation email. Approve it and I’ll build it.',
           'January prices are in and the 26th is marked closed. It’s live.',
           'The form was posting to an old address. Fixed. Check the preview before it goes live.',
           'Your bookings app is ready, with sign-in for your two staff and your bookings already in it.']
def chat(i, prompt):
    rows = ''.join('<li class="mcp-step" style="--i:%d"><span class="mcp-call"><b>bolt</b> %s <i>%s</i></span><span class="mcp-ok">✓ %s</span></li>' % (k + 1, E(t), E(arg), E(res)) for k, (t, arg, res) in enumerate(CHATS[i]))
    n = len(CHATS[i])
    return ('<div class="mcp-chat%s" data-chat="%d"%s>' % (' is-on' if i == 0 else '', i, '' if i == 0 else ' aria-hidden="true"')
            + '<p class="mcp-msg mcp-msg--you" style="--i:0"><span>You</span>%s</p>' % E(prompt)
            + '<ul class="mcp-steps">%s</ul>' % rows
            + '<p class="mcp-msg mcp-msg--ai" style="--i:%d"><span>Claude <em>%s</em></span>%s</p>' % (n + 1, E(TOKENS[i]), E(REPLIES[i]))
            + '</div>')
visual = ('<div class="mcp-window sc-on-dark" aria-label="An assistant chat replaying the request in view"><div class="mcp-window-bar"><i></i><i></i><i></i><span>Claude · Bolt MCP connected</span></div>'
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
/* "What people do with it": header + an assistant chat pinned on the left, the five request cards scroll on the right;
   the chat replays whichever card sits in the middle of the screen (Gary, 2026-11-30) */
.mcp-asked .unlocks-visual { display: none; }
.mcp-asked-layout { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 0 72px; align-items: stretch; }
.mcp-asked-side { display: flex; flex-direction: column; gap: 40px; min-width: 0; }
.mcp-asked-cards { align-self: start; }
.mcp-asked .unlocks-header { margin: 0; }
.mcp-asked-cards { display: flex !important; flex-direction: column; gap: 20px; }
.mcp-asked .unlock-card { transition: border-color .35s ease, background-color .35s ease; }
.mcp-asked .unlock-card.is-current { border-color: rgba(20,136,252,0.45); }
.mcp-window { position: sticky; top: max(calc(69px + 24px), calc(50vh - 190px)); border-radius: 12px; overflow: hidden; background: #0e0f12; border: 1px solid rgba(255,255,255,0.08); box-shadow: 0 30px 60px -28px rgba(10,20,40,0.55); color: #fff; }
.mcp-window-bar { display: flex; align-items: center; gap: 6px; padding: 11px 14px; border-bottom: 1px solid rgba(255,255,255,0.07); background: #15161a; }
.mcp-window-bar i { width: 8px; height: 8px; border-radius: 50%; background: rgba(255,255,255,0.16); flex: none; }
.mcp-window-bar span { margin-left: 8px; font: 500 12px/1 var(--sc-font-sans, sans-serif); color: rgba(255,255,255,0.5); }
.mcp-window-bar span::before { content: ''; display: inline-block; width: 6px; height: 6px; margin-right: 7px; border-radius: 50%; background: #2dd4a7; vertical-align: 1px; }
.mcp-window-body { position: relative; display: grid; grid-template-columns: minmax(0, 1fr); padding: 22px 22px 24px; min-height: 340px; }
.mcp-chat { grid-area: 1 / 1; min-width: 0; display: flex; flex-direction: column; gap: 14px; visibility: hidden; }
.mcp-chat.is-on { visibility: visible; }
.mcp-chat > *, .mcp-step { opacity: 0; transform: translateY(8px); transition: opacity .35s ease, transform .45s cubic-bezier(0.22,1,0.36,1); }
.mcp-chat.is-on > *, .mcp-chat.is-on .mcp-step { opacity: 1; transform: none; transition-delay: calc(var(--i, 0) * 0.32s + 0.05s); }
.mcp-chat.is-on .mcp-steps { transition-delay: 0.2s; }
.mcp-msg { margin: 0; font: 400 14px/1.55 var(--sc-font-sans, sans-serif); color: rgba(255,255,255,0.86); }
.mcp-msg span { display: block; margin-bottom: 4px; font: 700 11px/1 var(--sc-font-label, sans-serif); letter-spacing: 1px; text-transform: uppercase; color: rgba(255,255,255,0.4); }
.mcp-msg em { font-style: normal; margin-left: 8px; padding: 2px 6px; border-radius: 999px; background: rgba(20,136,252,0.18); color: #7cbfff; letter-spacing: 0; text-transform: none; font: 600 11px/1 var(--sc-font-sans, sans-serif); }
.mcp-msg--you { align-self: flex-end; max-width: 88%; padding: 12px 14px; border-radius: 12px 12px 4px 12px; background: #1d1f25; }
.mcp-steps { list-style: none; margin: 0; padding: 12px 14px; border-radius: 10px; background: #090a0c; border: 1px solid rgba(255,255,255,0.06); display: flex; flex-direction: column; gap: 10px; font: 400 12px/1.5 ui-monospace, SFMono-Regular, Menlo, monospace; }
.mcp-step { display: flex; flex-direction: column; gap: 2px; }
.mcp-call { color: rgba(255,255,255,0.75); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.mcp-call b { font-weight: 400; color: #7cbfff; }
.mcp-call i { font-style: normal; color: rgba(255,255,255,0.38); }
.mcp-ok { color: #2dd4a7; }
@media (prefers-reduced-motion: reduce) { .mcp-chat > *, .mcp-step { transition: none; } }
@media (max-width: 1024px) {
  .mcp-asked-layout { grid-template-columns: 1fr; }
  .mcp-asked-side { gap: 0; }
  .mcp-window { display: none; }   /* tablets + phones: the cards alone */
  .mcp-asked-cards { margin-top: 32px; gap: 16px; }
}
/* four steps: the template's timeline is built for three */
@media (min-width: 769px) { .how-steps.how-steps--four { grid-template-columns: repeat(4, 1fr); } }
.how-steps-wrap.line-active .how-step:nth-child(4) .how-step-node { animation: nodePop 0.45s cubic-bezier(0.34,1.56,0.64,1) 1.65s both; }
.how-steps-wrap.line-active .how-step:nth-child(4) .how-step-title { animation: howStepIn 0.9s cubic-bezier(0.25,0.46,0.45,0.94) 1.78s both; }
.how-steps-wrap.line-active .how-step:nth-child(4) .how-step-desc  { animation: howStepIn 0.9s cubic-bezier(0.25,0.46,0.45,0.94) 1.90s both; }
</style>
'''
out = out.replace('</head>', STYLE + '</head>', 1)
SCRIPT = """<script id="mcp-page-js">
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
  function pick() {
    raf = 0;
    /* the last card whose top has passed 40% of the screen; the first one until then */
    var line = innerHeight * 0.4, best = 0;
    cards.forEach(function (c, k) { if (c.getBoundingClientRect().top < line) best = k; });
    set(best);
  }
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
