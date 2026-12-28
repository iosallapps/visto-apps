#!/usr/bin/env python3
"""The kids app section of vistoapps.com: /kids/ (EN) and /ro/kids/ (RO).

    python3 tools/kids.py [<Atlas repo>/docs/legal]

The privacy policy and terms are the app's own documents, the same text the app shows inside it.
With a path, the four Markdown files are first copied from the app repo into tools/kids/legal,
so the site never drifts from the app. The pages are noindex until the app is live and named.
Run tools/build.py first when css/js changed: this script reuses the versioned asset links it wrote.
"""
import html
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "tools/kids/legal"
SECTION = "kids"
APP = "Minitopia"
EMAIL = "iosallapps@icloud.com"

TEXT = {
    "en": {
        "tagline": "Calm learning games for children aged 2 to 5, on iPhone and iPad.",
        "intro": f"{APP} is a collection of short learning games for young children, with a separate area for parents. There are no ads and no tracking, and your child's progress stays on your device.",
        "privacy": "Privacy Policy", "terms": "Terms of Use", "support": "Support",
        "docs": "Documents", "contact": "Contact",
        "contact_text": f'Questions or problems? Write to <a href="mailto:{EMAIL}">{EMAIL}</a>. Please do not send your child\'s full name or photos.',
        "support_title": f"{APP} support",
        "faq": [
            ("I forgot the parent PIN",
             "On the PIN screen, tap Forgot PIN?, confirm with Face ID, Touch ID or the device passcode, then choose a new PIN. The old PIN keeps working until the new one is saved. If the device has no passcode, set one first in the Settings app."),
            ("How do I get my plan back on a new device?",
             "In the parent area, under Subscription, tap Restore purchases. Use the same Apple Account you bought the plan with."),
            ("How do I cancel a subscription?",
             f"Open the Settings app, tap your name, then Subscriptions, then {APP}. Deleting the app does not cancel a subscription. After you cancel, access continues until the end of the paid period."),
            ("How do I ask for a refund?",
             'Apple handles payments and refunds. Ask at <a href="https://reportaproblem.apple.com" rel="noopener">reportaproblem.apple.com</a>.'),
            ("Where is my child's progress?",
             "Progress is stored on your device, not on our servers. We cannot see it or recover it. Back up your device so that progress is not lost when the device is reset or replaced."),
        ],
    },
    "ro": {
        "tagline": "Jocuri liniștite de învățare pentru copii de 2-5 ani, pe iPhone și iPad.",
        "intro": f"{APP} este o colecție de jocuri scurte de învățare pentru copiii mici, cu o zonă separată pentru părinți. Nu are reclame și nu urmărește utilizatorii, iar progresul copilului rămâne pe dispozitivul dumneavoastră.",
        "privacy": "Politica de confidențialitate", "terms": "Termeni de utilizare", "support": "Suport",
        "docs": "Documente", "contact": "Contact",
        "contact_text": f'Întrebări sau probleme? Scrieți-ne la <a href="mailto:{EMAIL}">{EMAIL}</a>. Vă rugăm să nu trimiteți numele complet sau fotografii ale copilului.',
        "support_title": f"Suport {APP}",
        "faq": [
            ("Am uitat PIN-ul de părinte",
             "Pe ecranul PIN, atingeți Ai uitat PIN-ul?, confirmați cu Face ID, Touch ID sau codul dispozitivului, apoi alegeți un PIN nou. PIN-ul vechi funcționează până când îl salvați pe cel nou. Dacă dispozitivul nu are cod de acces, setați-l întâi din aplicația Configurări."),
            ("Cum îmi recuperez planul pe un dispozitiv nou?",
             "În zona pentru părinți, la Abonament, atingeți Restaurează achizițiile. Folosiți același cont Apple cu care ați cumpărat planul."),
            ("Cum anulez abonamentul?",
             f"Deschideți aplicația Configurări, atingeți numele dumneavoastră, apoi Abonamente, apoi {APP}. Ștergerea aplicației nu anulează abonamentul. După anulare, accesul continuă până la sfârșitul perioadei plătite."),
            ("Cum cer o rambursare?",
             'Apple se ocupă de plăți și rambursări. Cereți-o la <a href="https://reportaproblem.apple.com" rel="noopener">reportaproblem.apple.com</a>.'),
            ("Unde este progresul copilului?",
             "Progresul este păstrat pe dispozitivul dumneavoastră, nu pe serverele noastre. Nu îl putem vedea și nu îl putem recupera. Faceți copii de siguranță ale dispozitivului ca progresul să nu se piardă la resetare sau înlocuire."),
        ],
    },
}

URL = re.compile(r"(?<![\"'>])(https?://[^\s)<]+[^\s)<.,;:])")


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = URL.sub(lambda m: '<a href="%s" rel="noopener">%s</a>' % (m.group(1), m.group(1)), s)
    s = re.sub(r"([\w.+-]+@[\w-]+\.[\w.]+\w)", r'<a href="mailto:\1">\1</a>', s)
    return s


def markdown(md):
    """The subset the legal files use: # and ## headings, paragraphs, '- ' lists, **bold**, bare links."""
    out, items, title = [], [], ""

    def flush():
        if items:
            out.append("<ul>" + "".join("<li>%s</li>" % inline(i) for i in items) + "</ul>")
            items.clear()

    for line in md.splitlines():
        line = line.rstrip()
        if line.startswith("- "):
            items.append(line[2:])
            continue
        flush()
        if line.startswith("## "):
            out.append('<h2 class="h3">%s</h2>' % inline(line[3:]))
        elif line.startswith("# "):
            title = line[2:]
        elif line:
            out.append("<p>%s</p>" % inline(line))
    flush()
    return title, "\n".join(out)


def head_assets():
    """The versioned stylesheet and script links tools/build.py last wrote into privacy.html."""
    src = (ROOT / "privacy.html").read_text()
    css = re.search(r'<link rel="stylesheet" href="([^"]+)">', src).group(1)
    scripts = re.findall(r'<script src="([^"]+)"></script>', src)
    return css, scripts


def page(lang, file, title, body, css, scripts):
    base = "/ro/" if lang == "ro" else "/"
    alt = {"en": "/%s/%s" % (SECTION, file), "ro": "/ro/%s/%s" % (SECTION, file)}
    alt = {k: v.replace("index.html", "") for k, v in alt.items()}
    crumb = "" if file == "index.html" else f'      <p class="muted"><a href="{base}{SECTION}/">{APP}</a></p>\n'
    return f"""<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{html.escape(title)} | Visto Apps</title>
  <meta name="description" content="{html.escape(TEXT[lang]['tagline'], quote=True)}">
  <meta name="theme-color" content="#10285a">
  <meta name="robots" content="noindex">
  <link rel="alternate" hreflang="en" href="https://vistoapps.com{alt['en']}">
  <link rel="alternate" hreflang="ro" href="https://vistoapps.com{alt['ro']}">
  <link rel="icon" href="/assets/logo/favicon-32.png" sizes="32x32" type="image/png">
  <link rel="apple-touch-icon" href="/assets/logo/apple-touch-icon.png">
  <link rel="stylesheet" href="{css}">
</head>
<body data-page="{SECTION}">
  <div class="backdrop" aria-hidden="true"></div>
  <header class="site-header" id="site-header">
  </header>

  <main class="container">
    <article class="legal">
{crumb}{body}
    </article>
  </main>

  <footer class="site-footer" id="site-footer"></footer>
{"".join('  <script src="%s"></script>%s' % (s, chr(10)) for s in scripts)}</body>
</html>
"""


def nav(lang):
    t, base = TEXT[lang], ("/ro/" if lang == "ro" else "/") + SECTION + "/"
    links = [("privacy.html", t["privacy"]), ("terms.html", t["terms"]), ("support.html", t["support"])]
    return "<ul>" + "".join('<li><a href="%s%s">%s</a></li>' % (base, f, n) for f, n in links) + "</ul>"


def build(source=None):
    if source:
        for name in ("PRIVACY_EN", "PRIVACY_RO", "TERMS_EN", "TERMS_RO"):
            shutil.copyfile(Path(source) / (name + ".md"), SRC / (name + ".md"))
    css, scripts = head_assets()
    for lang in ("en", "ro"):
        t = TEXT[lang]
        out = ROOT / ("ro" if lang == "ro" else "") / SECTION
        out.mkdir(parents=True, exist_ok=True)
        pages = {}
        pages["index.html"] = (APP, f'<h1 class="h2">{APP}</h1>\n<p>{t["tagline"]}</p>\n<p>{t["intro"]}</p>\n'
                               f'<h2 class="h3">{t["docs"]}</h2>\n{nav(lang)}\n<h2 class="h3">{t["contact"]}</h2>\n<p>{t["contact_text"]}</p>')
        for kind in ("privacy", "terms"):
            title, body = markdown((SRC / ("%s_%s.md" % (kind.upper(), lang.upper()))).read_text())
            pages[kind + ".html"] = (f"{title} | {APP}", f'<h1 class="h2">{html.escape(title)}</h1>\n{body}')
        faq = "\n".join(f'<h2 class="h3">{html.escape(q)}</h2>\n<p>{a}</p>' for q, a in t["faq"])
        pages["support.html"] = (t["support_title"], f'<h1 class="h2">{t["support_title"]}</h1>\n<p>{t["contact_text"]}</p>\n{faq}')
        for file, (title, body) in pages.items():
            (out / file).write_text(page(lang, file, title, body, css, scripts))
    print("built /%s/ and /ro/%s/: 4 pages x 2 languages" % (SECTION, SECTION))


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else None)
