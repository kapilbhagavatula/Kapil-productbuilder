"""Builds one standalone, shareable page per live project from index.html.
Run from the repo root after editing a project in index.html:  python3 tools/build_project_pages.py"""
import re, html, pathlib
BASE = 'https://kapilbhagavatula.github.io/Kapil-productbuilder/'
# folder, text that starts the project's article, demo script, one-line description for link previews
PROJECTS = [
 ('ach-file-intelligence', '<article class="feat" id="ach">', 'ach',
  'A plain-English, field-by-field reference to the Nacha ACH file format. Tap any part of a sample payment to see what it means.'),
 ('office-weeks', '<article class="repo rk" id="office-weeks">', 'ow',
  'One-tap office attendance for hybrid workers. See how many weeks you still need and how many you can miss.'),
 ('rsvp-kit', '<article class="repo rk" id="rsvp-kit">', 'rk',
  'Free RSVP pages for any event, set up in under an hour with no coding and no server.'),
]
src = pathlib.Path('index.html').read_text(encoding='utf-8')
def between(a, b, start=0):
    i = src.index(a, start); return src[i:src.index(b, i)]
style = between('<style>', '</style>') + '''
/* standalone project page */
.pp{padding-top:clamp(28px,4vw,56px)}
.pp h1{font-size:clamp(30px,3.6vw,42px);color:var(--navy)}
.pp .feat,.pp .repo{margin-bottom:0}
.by{display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px 32px;margin-top:28px;font-size:15.5px;color:var(--mut)}
.by p{margin:0}.by b{color:var(--ink);font-weight:600}.by a{color:var(--teal-d);font-weight:500;margin-right:18px;display:inline-block;padding:6px 0}
nav b a{font-size:inherit;color:inherit}
@media(max-width:900px){nav b a{display:inline!important}}
@media(max-width:760px){body{padding-bottom:0}.pp{padding-top:18px}.pp .feat h1{margin-bottom:10px}.by{padding:0 2px}}
</style>'''
fonts = between('<link rel="preconnect" href="https://fonts.googleapis.com">', '<style>')
js = src[src.rindex('<script>')+8:src.rindex('</script>')]
def jsb(a, b=None):
    i = js.index(a); return js[i:js.index(b, i) if b else None]
helper = "const $i=q=>document.getElementById(q);\n"
scripts = {
 'ach': jsb('const tb=', '/* record stepper */') + jsb('/* record stepper */', '/* impact segments */'),
 'ow': helper + jsb('/* Office Weeks sample', '/* RSVP Kit sample'),
 'rk': helper + jsb('/* RSVP Kit sample'),
}
for slug, start, key, desc in PROJECTS:
    art = between(start, '</article>') + '</article>'
    art = re.sub(r'<h3>(.*?)</h3>', r'<h1>\1</h1>', art, count=1)
    art = re.sub(r'<a class="own" href="[^"]*">.*?</a>', '', art)
    name = html.unescape(re.search(r'<h1>(.*?)</h1>', art)[1]); url = BASE + slug + '/'
    d = html.escape(desc)
    page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<!-- Generated from index.html by tools/build_project_pages.py. Edit the project there, then run the script. -->
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#101C2C">
<title>{html.escape(name)} | Kapil Bhagavatula</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{html.escape(name)}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{url}link-preview.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="627">
<meta name="twitter:card" content="summary_large_image">
{fonts}{style}
</head>
<body>
<nav><div class="wrap"><b><a href="../">Kapil Bhagavatula</a></b><a class="cta" href="../#built">All projects</a></div></nav>
<main class="band pp"><div class="wrap">
 {art}
 <div class="by"><p>A side project by <b>Kapil Bhagavatula</b>, Payments &amp; Digital Banking Product Leader.</p><p><a href="../">See my portfolio →</a><a href="https://www.linkedin.com/in/vskbhagavatula">LinkedIn →</a></p></div>
</div></main>
<script>
{scripts[key].strip()}
</script>
</body>
</html>
'''
    out = pathlib.Path(slug); out.mkdir(exist_ok=True)
    (out/'index.html').write_text(page, encoding='utf-8'); print(url)
