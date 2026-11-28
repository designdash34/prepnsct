#!/usr/bin/env python3
"""Run: python3 build.py   ->  creates dist/ (upload dist/ to any static host)."""
import json, os, shutil, html, datetime, sys, re
from urllib.parse import urlsplit

R = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(R, "dist")
PROMPTS_PDF_NAME = "NSCT-Baddy-Prompts-2027.pdf"
PROMPTS_PDF_SOURCE = os.path.join(R, PROMPTS_PDF_NAME)
PROMPTS_PDF_OUTPUT = os.path.join(OUT, PROMPTS_PDF_NAME)
PROMPTS_PDF_AVAILABLE = os.path.isfile(PROMPTS_PDF_SOURCE) or os.path.isfile(PROMPTS_PDF_OUTPUT)

# ---------------- CHANGE THESE ----------------
CFG = {
    "name": "PrepNSCT",                      # site name (brand)
    "domain": "https://prepnsct.vercel.app",  # your final domain, no trailing slash
    "exam": "HEC National Skill Competency Test",
    "exam_short": "HEC NSCT",
    "email": "mouzan.ai.dev@gmail.com",
    "phone": "03151415267",
    "adsense": "",                           # e.g. "ca-pub-1234567890123456" (after approval)
    "logo": "Prep<em>NSCT</em>",             # logo text; <em> part is shown in the accent italic
    "theme": "#F6F2E8",
}
INDEXNOW_KEY = "d2df546b70234521a146586d9193bfb0"
# ----------------------------------------------

E = html.escape

INLINE_MARKDOWN = re.compile(
    r'(?P<code>`[^`\n]+`)|'
    r'(?P<strong>\*\*[^\s*](?:[^*\n]*[^\s*])?\*\*|(?<![\w])__[^\s_](?:[^_\n]*[^\s_])?__(?![\w]))|'
    r'(?P<em>\*[^\s*](?:[^*\n]*[^\s*])?\*|(?<![\w])_[^\s_](?:[^_\n]*[^\s_])?_(?![\w]))|'
    r'(?P<link>\[(?P<label>[^\]\n]+)\]\((?P<url>https?://[^\s)]+)\))',
    re.IGNORECASE,
)


def markdown_inline(text):
    rendered = []
    cursor = 0
    for match in INLINE_MARKDOWN.finditer(text):
        rendered.append(E(text[cursor:match.start()], quote=False))
        token = match.group(0)
        if match.group("code"):
            rendered.append(f'<code>{E(token[1:-1])}</code>')
        elif match.group("strong"):
            rendered.append(f'<strong>{markdown_inline(token[2:-2])}</strong>')
        elif match.group("em"):
            rendered.append(f'<em>{markdown_inline(token[1:-1])}</em>')
        else:
            label, url = match.group("label"), match.group("url")
            try:
                parsed_url = urlsplit(url)
            except ValueError:
                rendered.append(E(token, quote=False))
            else:
                if parsed_url.scheme.lower() in ("http", "https") and parsed_url.netloc:
                    rendered.append(f'<a href="{E(url)}" rel="noopener noreferrer">{markdown_inline(label)}</a>')
                else:
                    rendered.append(E(token, quote=False))
        cursor = match.end()
    rendered.append(E(text[cursor:], quote=False))
    return "".join(rendered)


def render_markdown(text):
    lines = (text or "").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    blocks, paragraph, list_tag, list_items, code_lines = [], [], None, [], []
    in_code = False

    def flush_paragraph():
        if paragraph:
            blocks.append(f'<p>{markdown_inline(" ".join(paragraph))}</p>')
            paragraph.clear()

    def flush_list():
        nonlocal list_tag, list_items
        if list_items:
            blocks.append(f'<{list_tag}>{"".join(list_items)}</{list_tag}>')
            list_items = []
        list_tag = None

    for line in lines:
        if line.lstrip().startswith("```"):
            flush_paragraph()
            flush_list()
            if in_code:
                blocks.append(f'<pre><code>{E(chr(10).join(code_lines))}</code></pre>')
                code_lines = []
            in_code = not in_code
            continue
        if in_code:
            code_lines.append(line)
            continue
        if not line.strip():
            flush_paragraph()
            flush_list()
            continue

        heading = re.match(r'^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$', line)
        if heading:
            flush_paragraph()
            flush_list()
            level = min(len(heading.group(1)) + 2, 6)
            blocks.append(f'<h{level}>{markdown_inline(heading.group(2))}</h{level}>')
            continue

        item = re.match(r'^\s{0,3}([-+*]|\d+[.)])\s+(.+)$', line)
        if item:
            flush_paragraph()
            marker = item.group(1)
            next_tag = "ol" if marker[0].isdigit() else "ul"
            if list_tag != next_tag:
                flush_list()
                list_tag = next_tag
            list_items.append(f'<li>{markdown_inline(item.group(2))}</li>')
            continue

        quote = re.match(r'^\s{0,3}>\s?(.*)$', line)
        if quote:
            flush_paragraph()
            flush_list()
            blocks.append(f'<blockquote><p>{markdown_inline(quote.group(1))}</p></blockquote>')
            continue

        flush_list()
        paragraph.append(line.strip())

    flush_paragraph()
    flush_list()
    if in_code:
        blocks.append(f'<pre><code>{E(chr(10).join(code_lines))}</code></pre>')
    return "".join(blocks)
SOCIALS = [
    ("X", "https://x.com/MouzanR10223?t=0yYk7eQ9_6rbEq13xMEhzQ&s=09"),
    ("Facebook", "https://web.facebook.com/profile.php?id=61583304937770&rdid=ySvpuW1il62mWB8d&share_url=https%3A%2F%2Fweb.facebook.com%2Fshare%2F1Gt6qAAzhd%2F%3F_rdc%3D1%26_rdr#"),
    ("LinkedIn", "https://www.linkedin.com/in/mouzan-raza-979230385?utm_source=share_via&utm_content=profile&utm_medium=member_android"),
]
ABOUT_SOCIAL_LINKS = "".join(
    f'<a class="about-social-card" href="{E(url)}" target="_blank" rel="noopener noreferrer">'
    f'<span>{E(name)}</span><small>Visit profile</small><span aria-hidden="true">↗</span></a>'
    for name, url in SOCIALS)
FOOTER_SOCIAL_LINKS = "".join(
    f'<a href="{E(url)}" target="_blank" rel="noopener noreferrer">{E(name)}</a>'
    for name, url in SOCIALS)

KIND_LABELS = {
    "conceptual": "Conceptual",
    "scenario": "Scenario-based",
    "comparison": "Comparison",
    "calculation": "Calculation",
    "debugging": "Debugging",
    "code-logic": "Code & logic",
    "visual": "Visual interpretation",
    "unclassified": "Unclassified",
    "other": "Other",
}


def question_kind(value):
    value = (value or "").strip().lower()
    if not value:
        return "unclassified"
    if "scenario" in value:
        return "scenario"
    if "comparison" in value:
        return "comparison"
    if any(term in value for term in ("calculation", "math", "stats")):
        return "calculation"
    if any(term in value for term in ("debug", "error")):
        return "debugging"
    if any(term in value for term in ("code", "logic", "trace", "output", "notation")):
        return "code-logic"
    if any(term in value for term in ("diagram", "visual")):
        return "visual"
    if any(term in value for term in ("conceptual", "technique")):
        return "conceptual"
    return "other"


with open(f"{R}/data/nsct-outline-2027.json", encoding="utf-8") as f:
    subjects = sorted(json.load(f), key=lambda s: s["order"])
with open(f"{R}/data/master-resources-2027.json", encoding="utf-8") as f:
    master_resources = json.load(f)
with open(f"{R}/data/nsct-prompts-2027.json", encoding="utf-8") as f:
    prompts = json.load(f)
with open(f"{R}/data/mcqs_data.json", encoding="utf-8") as f:
    raw_questions = json.load(f)
today = datetime.date.today().isoformat()
sub = {s["slug"]: s for s in subjects}

def subject_key(value):
    return "".join(char.casefold() for char in (value or "") if char.isalnum())


subject_aliases = {}
for s in subjects:
    for alias in (s["slug"], s["name"], s.get("full", "")):
        if alias:
            subject_aliases[subject_key(alias)] = s["slug"]
assert len(sub) == len(subjects), "duplicate subject slug in outline"
assert sum(s["weight"] for s in subjects) == 100, "weights must total 100"

questions = []
excluded_questions = []
seen_source_ids = set()
for raw in raw_questions:
    source_id = str(raw.get("id", ""))
    assert source_id and source_id not in seen_source_ids, f"missing or duplicate MCQ id {source_id}"
    seen_source_ids.add(source_id)
    source_subject = subject_aliases.get(subject_key(raw.get("subject", "")))
    if not source_subject:
        raise ValueError(f"MCQ {source_id}: unknown subject {raw.get('subject')!r}")
    options = raw.get("options")
    answer = str(raw.get("correct_answer") or "").strip().upper()
    reason = ""
    if not isinstance(raw.get("question"), str) or not raw["question"].strip() or \
            not isinstance(raw.get("explanation"), str) or not raw["explanation"].strip():
        reason = "missing question or explanation"
    elif not isinstance(options, dict) or set(options) != set("ABCD") or any(
            options[k] is None or not str(options[k]).strip() for k in "ABCD"):
        reason = "missing or malformed answer option"
    elif len(answer) != 1 or answer not in "ABCD":
        reason = "missing correct answer"
    if reason:
        excluded_questions.append((source_id, reason))
        continue
    questions.append({
        "id": f"nsct-2027-{source_id}",
        "s": source_subject,
        "kind": question_kind(raw.get("difficulty")),
        "q": raw["question"].strip(),
        "o": [str(options[k]).strip() for k in "ABCD"],
        "a": "ABCD".index(answer),
        "e": raw["explanation"].strip(),
    })

n_topics = sum(len(s["topics"]) for s in subjects)
n_q = len(questions)
kind_counts = {kind: sum(q["kind"] == kind for q in questions) for kind in KIND_LABELS}
used_kinds = [kind for kind in KIND_LABELS if kind_counts[kind]]
NAME, DOM = CFG["name"], CFG["domain"]


def write(path, content):
    p = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(content)


def ad():
    if not CFG["adsense"]:
        return ""
    return ('<div class="ad"><ins class="adsbygoogle" style="display:block" '
            f'data-ad-client="{CFG["adsense"]}" data-ad-format="auto" '
            'data-full-width-responsive="true"></ins>'
            '<script>(adsbygoogle=window.adsbygoogle||[]).push({});</script></div>')


PAGES = []  # for sitemap


def layout(url, title, desc, body, app=False, ld=None, index=True):
    if index:
        PAGES.append(url)
    ld_tags = "".join(f'<script type="application/ld+json">{json.dumps(x)}</script>' for x in (ld or []))
    ads = (f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={CFG["adsense"]}" crossorigin="anonymous"></script>'
           if CFG["adsense"] else "")
    og_img = (f'<meta property="og:image" content="{DOM}/og-image.png"><meta name="twitter:image" content="{DOM}/og-image.png">'
              if os.path.exists(f"{R}/static/og-image.png") else "")
    scripts = '<script src="/assets/nav.js" defer></script>'
    if url == "/":
        scripts += '<script src="/assets/home.js" defer></script>'
    if app == "subject":
        scripts += '<script src="/assets/subject.js" defer></script>'
    elif app == "prompts":
        scripts += '<script src="/assets/prompts.js" defer></script>'
    elif app:
        scripts += '<script src="/assets/questions.js"></script><script src="/assets/app.js" defer></script>'
    nav = "".join(
        f'<a href="{h}"{" aria-current=\"page\"" if h == url else ""}>{t}</a>'
        for h, t in (("/", "Home"), ("/syllabus/", "Syllabus"), ("/resources/", "Resources"), ("/prompts/", "Prompts"),
                     ("/practice/", "Practice"), ("/dashboard/", "Your progress")))
    return f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{DOM}{url}">
<meta name="robots" content="{'index, follow, max-image-preview:large' if index else 'noindex, follow'}">
<meta name="theme-color" content="{CFG['theme']}">
<meta property="og:type" content="website"><meta property="og:site_name" content="{E(NAME)}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{DOM}{url}"><meta name="twitter:card" content="summary_large_image">{og_img}
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,500;0,9..144,700;1,9..144,500&family=DM+Sans:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css">
{ld_tags}{ads}
</head><body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap bar">
<a class="logo" href="/"><span class="brand-mark" aria-hidden="true">P</span><span>{CFG['logo']}</span></a>
<button class="nav-toggle" type="button" aria-label="Open navigation menu" aria-controls="primary-nav" aria-expanded="false">
<span class="nav-toggle-label">Menu</span><span class="nav-toggle-icon" aria-hidden="true"><span></span><span></span><span></span></span></button>
<nav id="primary-nav" aria-label="Main navigation">{nav}</nav></div></header>
<main id="main">{body}</main>
<footer class="foot"><div class="wrap foot-grid">
<div class="foot-brand"><a class="logo" href="/"><span class="brand-mark" aria-hidden="true">P</span><span>{CFG['logo']}</span></a>
<p>Practice for the {E(CFG['exam'])}.</p>
<p class="small">Independent study site. Not affiliated with any examination authority.</p></div>
<div><h2>Study</h2><a href="/syllabus/">Syllabus</a><a href="/resources/">Resources</a><a href="/prompts/">Prompts</a><a href="/practice/">Practice</a><a href="/dashboard/">Your progress</a></div>
<div><h2>Information</h2><a href="/exam-guide/">Exam guide</a><a href="/about/">About</a><a href="/contact/">Contact</a><a href="/privacy/">Privacy</a><a href="/terms/">Terms</a></div>
<div class="foot-connect"><h2>Connect</h2><a href="mailto:{E(CFG['email'])}">{E(CFG['email'])}</a><a href="tel:{E(CFG['phone'])}">{E(CFG['phone'])}</a>
<div class="foot-socials" role="group" aria-label="Social profiles">{FOOTER_SOCIAL_LINKS}</div></div>
</div><div class="wrap small copy">© {datetime.date.today().year} {E(NAME)}. All rights reserved.</div></footer>
{scripts}
</body></html>"""


# ---------- HOME ----------
top4 = subjects_sorted = sorted(subjects, key=lambda s: -s["weight"])[:4]
weights = "".join(f'<li><span>{E(s["name"])}</span><b>{s["weight"]}%</b></li>' for s in top4)
hero_weights = "".join(
    f'<li><span>{E(s["name"])}</span><i><b style="width:{s["weight"]}%"></b></i><strong>{s["weight"]}%</strong></li>'
    for s in top4)
ticker_items = "".join(
    f'<span class="ticker-item">{E(s["name"])} <b>{s["weight"]}%</b></span>'
    for s in subjects)
max_kind_count = max(kind_counts.values(), default=0)
kind_bars = "".join(
    f'<div class="level-row {kind}"><span>{E(KIND_LABELS[kind])}</span><i><b style="width:{round(count * 100 / max_kind_count) if max_kind_count else 0}%"></b></i><strong>{count}</strong></div>'
    for kind, count in kind_counts.items() if count)
featured_subject = max(subjects, key=lambda s: s["weight"])
max_subject_weight = max(s["weight"] for s in subjects)


def subject_code(s):
    words = [word.strip(",/&-") for word in s["name"].split()]
    words = [word for word in words if word]
    if words and words[0].isupper() and len(words[0]) > 1:
        return words[0][:3]
    if len(words) == 1:
        return words[0][:2].upper()
    return "".join(word[0] for word in words[:3]).upper()


weight_chart = "".join(
    f'<button type="button" class="weight-column{" is-focus" if s is featured_subject else ""}" '
    f'data-weight-subject="{s["slug"]}" aria-pressed="{str(s is featured_subject).lower()}" '
    f'aria-label="Select {E(s["name"])}, {s["weight"]}%" title="{E(s["name"])}: {s["weight"]}%">'
    f'<span class="weight-column-value">{s["weight"]}%</span>'
    f'<i class="weight-column-bar" style="height:{round(s["weight"] * 100 / max_subject_weight)}px"></i>'
    f'<small>{E(subject_code(s))}</small></button>'
    for s in subjects)
weight_chart_description = ", ".join(f'{s["name"]} {s["weight"]}%' for s in subjects)
active_subject = subjects[0]
rows = "".join(
    f'<li><a href="/subjects/{s["slug"]}/" data-subject="{s["slug"]}"{" aria-current=\"true\"" if s is active_subject else ""}><span class="n">{i:02d}</span>'
    f'<span class="subject-info"><span class="nm">{E(s["name"])}</span>'
    f'<span class="subject-track"><i style="width:{round(s["weight"] * 100 / max_subject_weight)}%"></i></span></span>'
    f'<span class="w">{s["weight"]}%</span><span class="subject-arrow" aria-hidden="true">→</span></a></li>'
    for i, s in enumerate(subjects, 1))
def subject_preview(s):
    shown_topics = s["topics"][:6]
    tags = "".join(f'<span>{E(topic)}</span>' for topic in shown_topics)
    remaining = len(s["topics"]) - len(shown_topics)
    if remaining > 0:
        tags += f'<span class="topic-more">+{remaining} more</span>'
    if not tags:
        tags = '<span class="topic-more">No topics listed</span>'
    full = s.get("full", "")
    description = E(full) if full and full != s["name"] else 'Practice questions from this area.'
    question_count = sum(q["s"] == s["slug"] for q in questions)
    topic_count = len(s["topics"])
    topic_label = f'{topic_count} topic{"s" if topic_count != 1 else ""} · {question_count} practice question{"s" if question_count != 1 else ""}'
    return (
        f'<div class="subject-preview-metric"><strong>{s["weight"]}</strong><span>%<small>of the paper</small></span></div>'
        f'<h3>{E(s["name"])}</h3><p class="subject-full">{description}</p>'
        f'<p class="subject-topic-label">{topic_label}</p>'
        f'<div class="subject-topic-tags">{tags}</div>'
        f'<div class="subject-preview-actions"><a class="subject-practice" href="/practice/?subject={s["slug"]}">Practise {E(s["name"])} <span aria-hidden="true">→</span></a>'
        f'<a class="subject-all-topics" href="/subjects/{s["slug"]}/">All topics</a></div>'
    )
sample_q = questions[0] if questions else None
answer_example = (
    f'<div class="answer-proof"><span class="answer-check" aria-hidden="true">✓</span>'
    f'<p><b>{E(sample_q["q"])}</b><br>{E(sample_q["e"])}</p></div>'
    if sample_q else '<p class="answer-proof-empty">Every question includes an explanation to help you understand the answer.</p>')
topic_tiles = "".join("<i></i>" for _ in range(40))
feat = sub[subjects[-1]["slug"]]
hero_title_words = CFG["exam_short"].rsplit(" ", 1)
hero_exam_title = (E(hero_title_words[0]) + " " if len(hero_title_words) > 1 else "") + f"<em>{E(hero_title_words[-1])}</em>"
faq = [
    ("What can I practise on PrepNSCT?",
     f"Practise {n_q:,} MCQs with explanations across {len(subjects)} competency areas from the NSCT 2027 outline."),
    ("How are weighted mock questions selected?",
     "All-subject sets follow the outline's area weights. Counts are rounded for shorter sets, so their exact split is approximate."),
    ("Are question styles the same as difficulty levels?",
     "No. Labels such as conceptual, scenario-based and code & logic describe question styles; the source data does not rate questions as easy or hard."),
    ("Is practice timed?",
     "Subject-only practice is untimed. All-subject sets with at least 20 matching questions are timed at one minute per question."),
    ("Do I need an account to save progress?",
     "No account is needed. Your practice progress is saved in this browser and is not synced between devices."),
    ("Is PrepNSCT an official HEC resource?",
     "No. PrepNSCT is an independent study site, not affiliated with HEC. Check official notices for exam rules and updates."),
]
faq_items = "".join(
    f'<details class="home-faq-item" open><summary>{E(question)}</summary><p>{E(answer)}</p></details>'
    for question, answer in faq)
home = f"""
<section class="wrap hero">
 <div class="hero-copy">
  <p class="kicker"><span class="status-dot"></span>{E(CFG['exam'])}</p>
  <h1><span>Prepare</span><span>for the</span><span>{hero_exam_title}</span></h1>
  <p class="lede">Subject-wise MCQs with explanations, and timed mocks weighted like the real paper.</p>
  <div class="cta"><a class="btn" href="/practice/">Start practice</a><a class="btn ghost" href="/syllabus/">View syllabus</a></div>
  <dl class="stats">
   <div><dt>competency areas</dt><dd>{len(subjects)}</dd></div>
   <div><dt>outline topics</dt><dd>{n_topics}</dd></div>
   <div><dt>explained MCQs</dt><dd>{n_q:,}</dd></div>
   <div><dt>question styles</dt><dd>{len(used_kinds)}</dd></div>
  </dl>
 </div>
 <div class="hero-stage">
  <div class="hero-weight" aria-label="Paper weightage preview">
   <p>Paper weightage</p><ul>{hero_weights}</ul><span>+ {len(subjects)-4} more areas</span>
  </div>
  <p class="hero-timer"><span aria-hidden="true">◷</span> Timed weighted mocks</p>
  <aside class="card tryq" id="tryq" aria-live="polite">
   <noscript><p>Turn on JavaScript to try a question.</p></noscript>
  </aside>
 </div>
</section>
<section class="weight-ticker" aria-label="Paper subject weightage">
 <div class="ticker-marquee"><div class="ticker-group">{ticker_items}</div><div class="ticker-group" aria-hidden="true">{ticker_items}</div></div>
</section>
<section class="work-section">
 <div class="wrap">
  <p class="work-kicker"><span></span>Why it works</p>
  <h2 class="work-title"><span>Built around how</span><span>the paper is <em>marked</em></span></h2>
  <div class="work-grid">
   <article class="work-card weighted-card">
    <span class="work-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v17M6 6h12M7 6l-4 7h8L7 6Zm10 0-4 7h8l-4-7ZM8 20h8"/></svg></span>
    <h3>Mocks weighted like the paper</h3>
    <p>Every all-subject mock follows the official split, so the big areas get the questions they deserve.</p>
    <div class="weight-chart" role="group" aria-label="Select an area to see its paper weightage: {E(weight_chart_description)}">{weight_chart}</div>
    <div class="weighted-foot"><span>{E(featured_subject["name"])}</span><b>{featured_subject["weight"]}%</b></div>
   </article>
   <article class="work-card question-style-card">
    <span class="work-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="m12 3 9 5-9 5-9-5 9-5Z"/><path d="m3 12 9 5 9-5M3 16l9 5 9-5"/></svg></span>
    <h3>Different question styles</h3>
    <p>Practise conceptual, scenario-based, calculation and code questions, or mix them together.</p>
    <div class="level-bars">{kind_bars}</div>
   </article>
  </div>
 </div>
</section>
{ad()}
<section class="feature-section">
 <div class="wrap feature-grid">
  <article class="feature-card">
   <span class="feature-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18h6M10 22h4M8.2 14.5A6 6 0 1 1 15.8 14.5c-.9.7-1.3 1.5-1.5 2.5h-4.6c-.2-1-.6-1.8-1.5-2.5Z"/></svg></span>
   <h3>An explanation<br>for every answer</h3>{answer_example}
  </article>
  <article class="feature-card">
   <span class="feature-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 1.5M9 2h6"/></svg></span>
   <h3>Timed or untimed</h3>
   <p>Practise a subject at your own pace, or race the clock in a full mock.</p>
   <svg class="clock-art" viewBox="0 0 100 100" fill="none" aria-hidden="true"><circle cx="50" cy="50" r="39" stroke="#DED7C7" stroke-width="7"/><path d="M50 11a39 39 0 0 1 38 30" stroke="#080808" stroke-width="7" stroke-linecap="round"/><path d="M50 50V26" stroke="#C8F20A" stroke-width="3"/><circle cx="50" cy="50" r="6" fill="#080808"/></svg>
  </article>
  <article class="feature-card">
   <span class="feature-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/></svg></span>
   <h3>See what is left to do</h3>
   <p>Your dashboard tracks accuracy by question style and flags the ones to revisit.</p>
   <div class="topic-grid-art" aria-hidden="true">{topic_tiles}</div>
  </article>
 </div>
</section>
<section class="wrap areas">
 <div class="areas-heading">
  <div><p class="work-kicker"><span></span>Start with a subject</p><h2>{len(subjects)} areas, one <em>plan</em></h2></div>
  <p class="areas-intro">Weightage and topics from the NSCT 2027 outline. Pick an area to see its study focus, then practise it.</p>
 </div>
 <div class="areas-layout">
  <ol class="arealist">{rows}</ol>
  <aside class="area-feature subject-preview" id="subject-preview" aria-live="polite" aria-label="Selected subject details">
   {subject_preview(active_subject)}
  </aside>
 </div>
</section>
<section class="how-section">
 <p class="work-kicker"><span></span>How it works</p>
 <h2>Three <em>steps</em></h2>
 <ol class="steps">
  <li><h3>Choose</h3><p>One subject or all of them, a question style, and 10 to 100 questions.</p></li>
  <li><h3>Practise</h3><p>Untimed by subject, or a timed mock weighted like the paper.</p></li>
  <li><h3>Review</h3><p>Read each explanation and see which question styles need more practice.</p></li>
 </ol>
</section>
<section class="home-faq" aria-labelledby="home-faq-title">
 <div class="wrap home-faq-layout">
  <div class="home-faq-intro">
   <p class="work-kicker"><span></span>Frequently asked</p>
   <h2 id="home-faq-title">A few useful <em>answers</em></h2>
   <p>How practice works, what the question labels mean, and where this outline comes from.</p>
  </div>
  <div class="home-faq-list">{faq_items}</div>
 </div>
</section>
<section class="wrap endcta">
 <div class="endcta-copy">
  <h2>Start with your<br><em>weakest</em> subject.</h2>
  <p>Your dashboard tracks completed questions and accuracy as you go.</p>
 </div>
 <a class="btn" href="/practice/">Start practice <span aria-hidden="true">→</span></a>
</section>
"""
ld_home = [{"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": DOM + "/",
            "description": f"{CFG['exam_short']} MCQs with explanations and weighted mock tests."},
           {"@context": "https://schema.org", "@type": "EducationalOrganization", "name": NAME, "url": DOM + "/",
            "description": f"Independent study resource for the {CFG['exam_short']}, with subject-wise practice MCQs and weighted mock tests.",
            "email": CFG["email"], "telephone": CFG["phone"]},
           {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
               {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]
write("index.html", layout("/", f"{CFG['exam_short']} MCQs and Mock Tests | {NAME}",
      f"{CFG['exam_short']} preparation: {n_q:,} subject-wise MCQs with explanations and timed mock tests weighted like the real paper. Track progress across all {len(subjects)} areas.",
      home, app=True, ld=ld_home))

# ---------- PRACTICE / DASHBOARD (JS apps) ----------
write("practice/index.html", layout("/practice/", f"{CFG['exam_short']} Practice MCQs and Mock Tests | {NAME}",
      f"Practise {CFG['exam_short']} MCQs by subject and question style, or take a timed mock weighted like the real paper.",
      f'<section class="wrap page practice-page"><header class="practice-intro">'
      f'<p class="work-kicker"><span></span>Practice</p><h1>Build your set</h1>'
      f'<p class="lede">Pick a subject, a question style and a length. Subject practice is untimed; all-subject sets of 20 or more are timed mocks weighted like the paper.</p>'
      f'</header><div class="practice-divider"></div><div id="practice-app">'
      f'<noscript><p>This page needs JavaScript. You can also read questions on the <a href="/subjects/">subject pages</a>.</p></noscript>'
      f'</div></section>',
      app=True))
write("dashboard/index.html", layout("/dashboard/", f"Your Progress | {NAME}", "See which question styles you have practised and which to revisit. Saved in this browser only.",
      '<section class="wrap page dashboard-page"><header class="dashboard-intro">'
      '<div><p class="work-kicker"><span></span>Progress log</p><h1>Your progress</h1>'
      '<p class="lede">See how your practice is adding up and where to focus next.</p></div>'
      '<p class="dashboard-private"><span aria-hidden="true"></span>Saved in this browser</p>'
      '</header><div id="dash-app"><noscript><p>This page needs JavaScript to show your saved progress.</p></noscript></div></section>',
      app=True, index=False))

# ---------- SYLLABUS ----------
def topic_list(s):
    if not s["topics"]:
        return '<p class="subject-topics-empty">Topic list coming soon.</p>'
    return (
        '<ol class="subject-topics">'
        + "".join(f'<li><span>{i:02d}</span>{E(topic)}</li>' for i, topic in enumerate(s["topics"], 1))
        + '</ol>'
    )

max_syllabus_weight = max(s["weight"] for s in subjects)
syl_weight_blocks = "".join(
    f'<div role="listitem"><button class="syl-weight-block" type="button" data-syllabus="{s["slug"]}" '
    f'aria-pressed="{"true" if index == 1 else "false"}" aria-controls="syl-card">'
    f'<span class="syl-weight-label"><span>{E(s["name"])}</span><b>{s["weight"]}%</b></span>'
    f'<span class="syl-weight-track" aria-hidden="true"><i style="width:{round(s["weight"] * 100 / max_syllabus_weight)}%"></i></span>'
    f'</button></div>' for index, s in enumerate(subjects, 1))


def syllabus_card(s, index):
    topics = "".join(
        f'<li><span>{i:02d}</span>{E(topic)}</li>'
        for i, topic in enumerate(s["topics"], 1))
    if not topics:
        topics = '<li class="syl-topic-empty">No topics are listed for this area.</li>'
    details = E(s.get("full", "")) if s.get("full") != s["name"] else ""
    subtitle = f'{len(s["topics"])} outline topics'
    if details:
        subtitle += f' · {details}'
    courses = ", ".join(E(course) for course in s.get("vu_courses", []))
    metadata = (
        f'<div class="syl-card-meta"><span>{s["estimated_mcqs"]} estimated MCQs</span>'
        f'<span>Exam priority: {E(s["priority"])}</span>'
        f'<span>VU courses: {courses}</span></div>'
    )
    return (
        f'<article class="syl-card"><header class="syl-card-head">'
        f'<div class="syl-card-title"><span class="syl-card-number">{index:02d}</span>'
        f'<div><h2>{E(s["name"])}</h2><p>{subtitle}</p></div></div>'
        f'<div class="syl-card-weight"><strong>{s["weight"]}<small>%</small></strong>'
        f'<span>of the paper</span><i><b style="width:{round(s["weight"] * 100 / max_syllabus_weight)}%"></b></i></div>'
        f'</header>{metadata}<aside class="syl-study-focus"><b>Study focus</b><p>{E(s["study_focus"])}</p></aside>'
        f'<div class="syl-card-topics"><h3>Topics</h3><ol>{topics}</ol></div>'
        f'<footer class="syl-card-footer"><a class="btn" href="/practice/?subject={s["slug"]}">Practise {E(s["name"])} <span aria-hidden="true">→</span></a>'
        f'<a href="/subjects/{s["slug"]}/">Questions and details</a></footer></article>'
    )


def syllabus_content_link(s, index):
    current = ' aria-current="true"' if index == 1 else ""
    return (
        f'<li><a href="/subjects/{s["slug"]}/" data-syllabus="{s["slug"]}"{current}>'
        f'<span class="syl-content-num">{index:02d}</span><span class="syl-content-name">{E(s["name"])}</span>'
        f'<span class="syl-content-weight">{s["weight"]}%</span></a></li>'
    )


contents = "".join(syllabus_content_link(s, i) for i, s in enumerate(subjects, 1))
initial_syllabus_card = syllabus_card(subjects[0], 1)
write("syllabus/index.html", layout("/syllabus/", f"{CFG['exam_short']} Syllabus: All Areas and Topics | {NAME}",
      f"{CFG['exam_short']} 2027 outline with {len(subjects)} competency areas, {n_topics} named topics and paper weightage.",
      f'<section class="wrap syl-page">'
      f'<header class="syl-intro"><p class="work-kicker"><span></span>The syllabus</p>'
      f'<h1>{E(CFG["exam_short"])} <em>syllabus</em></h1>'
      f"<p class=\"lede\">{len(subjects)} competency areas, {n_topics} named topics, with each area's share of the paper.</p>"
      f'<p class="syl-source">NSCT 2027 outline · {n_q:,} usable MCQs</p></header>'
      f'<header class="syl-weightage-head"><div><p class="syl-weightage-kicker">Exam structure</p><h2>Paper weightage</h2></div>'
      f"<p>Bars compare each area's share of the paper.</p></header>"
      f'<div class="syl-weightage" role="list" aria-label="Paper weightage by competency area">{syl_weight_blocks}</div>'
      f'<p class="syl-weightage-note">Choose an area below to explore its topics and study focus.</p>'
      f'<div class="syl-browser"><nav class="syl-contents" aria-label="Syllabus areas"><p>Contents</p><ol>{contents}</ol></nav>'
      f'<div id="syl-card" tabindex="-1" aria-live="polite">{initial_syllabus_card}</div></div></section>', app=True))

# ---------- SUBJECT PAGES (server-rendered MCQs = crawlable content) ----------
for s in subjects:
    qs = [q for q in questions if q["s"] == s["slug"]]
    items = "".join(
        f'<details class="qa"><summary><span class="qa-index">{i:02d}</span>'
        f'<span class="question-kind">{E(KIND_LABELS[q["kind"]])}</span>'
        f'<span class="qa-question">{E(q["q"])}</span><span class="qa-toggle" aria-hidden="true"></span></summary>'
        '<div class="qa-answer"><ol type="A" class="opts">'
        + "".join(f'<li{" class=\"ok\"" if option_index == q["a"] else ""}>{E(option)}</li>'
                  for option_index, option in enumerate(q["o"]))
        + f'</ol><p class="qa-correct"><b>Correct answer: {"ABCD"[q["a"]]}</b></p>'
        + f'<div class="qa-explanation">{render_markdown(q["e"])}</div></div></details>'
        for i, q in enumerate(qs, 1))
    body = (
        f'<section class="wrap page subject-page">'
        f'<p class="crumb"><a href="/syllabus/">Syllabus</a><span aria-hidden="true">/</span><span aria-current="page">{E(s["name"])}</span></p>'
        f'<header class="subject-hero"><div class="subject-hero-copy">'
        f'<p class="subject-eyebrow"><span>Subject {s["order"]:02d}</span><span>{E(CFG["exam_short"])} · 2027</span></p>'
        f'<h1>{E(s["name"])}<span>Practice set</span></h1>'
        f'<p class="subject-lede">Build confidence in {E(s.get("full", s["name"]))} with focused practice and clear explanations.</p>'
        f'<div class="subject-actions"><a class="btn" href="/practice/?subject={s["slug"]}">Start practising <span aria-hidden="true">→</span></a>'
        f'<a href="/syllabus/">Back to syllabus <span aria-hidden="true">↗</span></a></div></div>'
        f'<aside class="subject-weight" aria-label="{s["weight"]}% paper weightage">'
        f'<span class="subject-weight-label">Paper weight</span><p><strong>{s["weight"]}</strong><span>%</span></p>'
        f'<span class="subject-weight-track" aria-hidden="true"><i style="width:{s["weight"]}%"></i></span>'
        f'<dl><div><dt>Estimated on exam</dt><dd>{s["estimated_mcqs"]} MCQs</dd></div>'
        f'<div><dt>Practice bank</dt><dd>{len(qs):,} questions</dd></div></dl></aside></header>'
        f'<section class="subject-focus" aria-labelledby="subject-focus-title">'
        f'<span class="subject-section-number">01</span><div><p class="subject-section-kicker">Your study focus</p>'
        f'<h2 id="subject-focus-title">What to keep in mind</h2><p>{E(s["study_focus"])}</p></div></section>'
        f'<section class="subject-topics-section" aria-labelledby="subject-topics-title">'
        f'<header class="subject-section-head"><div><p class="subject-section-kicker">The outline</p>'
        f'<h2 id="subject-topics-title">Topics to cover</h2></div>'
        f'<span>{len(s["topics"])} topics</span></header>{topic_list(s)}</section>'
        f'{ad()}<section class="subject-questions" aria-labelledby="subject-questions-title">'
        f'<header class="subject-section-head"><div><p class="subject-section-kicker">Test your understanding</p>'
        f'<h2 id="subject-questions-title">Practice questions</h2></div>'
        f'<span>{len(qs):,} questions</span></header>'
        f'<p class="subject-questions-hint">Open a question to reveal its answer and explanation.</p>'
        f'<div class="subject-question-list" id="subject-question-list">'
        f'{items or "<p class=muted>Questions coming soon.</p>"}</div>'
        f'<div class="subject-question-controls"><p class="subject-question-count" id="subject-question-count" aria-live="polite"></p>'
        f'<button class="subject-more" id="subject-more" type="button" hidden>Show more questions</button></div>'
        f'</section></section>'
    )
    subject_title = f"{s['name']} MCQs for {CFG['exam_short']} with Answers | {NAME}"
    if s["slug"] in {"programming", "software-engineering"}:
        subject_title = f"{s['name']} MCQs | {CFG['exam_short']} | {NAME}"
    write(f"subjects/{s['slug']}/index.html", layout(f"/subjects/{s['slug']}/",
          subject_title,
          f"{s['name']} practice for {CFG['exam_short']}: topics, {s['weight']}% weightage and MCQs with explanations.",
          body, app="subject"))

# ---------- STATIC INFO PAGES ----------
def info(url, title, desc, h1, content, ld=None, page_class="prose", app=False):
    write(url.strip("/") + "/index.html", layout(url, f"{title} | {NAME}", desc,
          f'<section class="wrap page {page_class}"><h1>{h1}</h1>{content}</section>', app=app, ld=ld))

prompt_index = "".join(
    f'<li><a href="#prompt-{i}"><span class="prompt-index-number">{i:02d}</span>'
    f'<span class="prompt-index-title">{E(prompt["title"])}</span>'
    f'<span class="prompt-index-meta">{E(prompt["weightage"])}</span></a></li>'
    for i, prompt in enumerate(prompts, 1))
prompt_entries = "".join(
    f'<details class="prompt-entry" id="prompt-{i}">'
    f'<summary><span class="prompt-entry-number">{i:02d}</span>'
    f'<span class="prompt-entry-heading"><strong>{E(prompt["title"])}</strong>'
    f'<small>{E(prompt["weightage"])}</small></span>'
    '<span class="prompt-toggle"><span>Open</span><span>Close</span></span></summary>'
    '<div class="prompt-entry-body"><div class="prompt-entry-actions">'
    '<button class="prompt-copy" type="button">Copy prompt</button>'
    '<span class="prompt-copy-status" role="status" aria-live="polite"></span></div>'
    f'<pre class="prompt-text">{E(prompt["text"])}</pre></div></details>'
    for i, prompt in enumerate(prompts, 1))
info("/prompts/", "NSCT 2027 Prompts",
     "Browse and copy 10 subject-wise NSCT 2027 study prompts and a full mock-test prompt.",
     "NSCT 2027 prompts",
     '<p class="prompt-page-intro">Choose a subject prompt to study one area at a time, or open the final prompt for a complete mock test. Copy any prompt into a new AI chat to begin.</p>'
     + (f'<p class="prompt-source">Source: <a href="/{PROMPTS_PDF_NAME}">{PROMPTS_PDF_NAME}</a> by Muhammad Akhtar.</p>'
        if PROMPTS_PDF_AVAILABLE else
        '<p class="prompt-source">Prompt collection by Muhammad Akhtar.</p>')
     + '<nav class="prompt-index" aria-label="All prompts"><ol>' + prompt_index + '</ol></nav>'
     '<section class="prompt-list" aria-labelledby="prompt-list-title">'
     '<h2 id="prompt-list-title">Choose a prompt</h2>' + prompt_entries + '</section>',
     page_class="prompt-page", app="prompts")

resource_index = "".join(
    f'<li><a href="#resource-{E(subject["slug"])}"><span>{i:02d}</span>'
    f'<strong>{E(subject["name"])}</strong><b>{subject["weight"]}%</b></a></li>'
    for i, subject in enumerate(master_resources, 1))
resource_sections = []
for i, subject in enumerate(master_resources, 1):
    resource_groups = []
    for group in subject["groups"]:
        resource_items = []
        for item in group["items"]:
            item_details = f'<p>{E(item["title"])}</p>' if item["title"] else ""
            if item["description"]:
                item_details += f'<p class="resource-item-description">{E(item["description"])}</p>'
            resource_items.append(
                f'<li>{item_details}<a href="{E(item["url"])}" target="_blank" '
                f'rel="noopener noreferrer">{E(item["link"])}'
                '<span aria-hidden="true"> ↗</span></a></li>')
        resource_items = "".join(resource_items)
        group_description = (
            f'<p class="resource-group-description">{E(group["description"])}</p>'
            if group.get("description") else "")
        resource_groups.append(
            f'<article class="resource-group"><p class="resource-category">{E(group["category"])}</p>'
            f'<h3>{E(group["heading"])}</h3>{group_description}'
            f'<ul>{resource_items}</ul></article>')
    resource_sections.append(
        f'<section class="resource-subject" id="resource-{E(subject["slug"])}" '
        f'aria-labelledby="resource-heading-{E(subject["slug"])}">'
        f'<header><p>File {i:02d} <span aria-hidden="true">/</span> {subject["weight"]}% of the paper</p>'
        f'<h2 id="resource-heading-{E(subject["slug"])}">{E(subject["name"])}</h2></header>'
        f'<div class="resource-grid">{"".join(resource_groups)}</div></section>')
info("/resources/", "NSCT Study Resources",
     "Direct video courses and practice links for all 10 NSCT subjects, in English and Hindi or Urdu.",
     "Study resources for every subject",
     '<p class="resources-lede">Video courses and practice links for all 10 subjects, grouped by language and topic.</p>'
     '<p class="resource-source">These direct links come from File 00. Topic-specific references are also listed in each subject file. '
     '<a href="/NSCT_File_00_Master-Resources.pdf" download>Download the original PDF</a>.</p>'
     '<nav class="resource-index" aria-label="Jump to a subject"><h2>Jump to a subject</h2>'
     f'<ol>{resource_index}</ol></nav>'
     + "".join(resource_sections),
     page_class="resources-page")

info("/exam-guide/", "Exam Guide and FAQ", f"How to prepare for the {CFG['exam_short']} with this site: study approach and common questions.",
     "Exam guide",
     f'<section class="guide-hero" aria-labelledby="guide-hero-title"><div class="guide-hero-copy">'
     f'<p class="guide-eyebrow">NSCT 2027 · Study plan</p><h2 id="guide-hero-title">Know the outline. Practise with purpose.</h2>'
     f'<p>Use the {E(NAME)} outline and question explanations to plan focused study. Confirm exam dates, format and rules through official announcements.</p>'
     '<div class="guide-actions"><a class="btn" href="/syllabus/">Explore the syllabus <span aria-hidden="true">→</span></a>'
     '<a class="btn ghost" href="/practice/">Start practice</a></div></div>'
     f'<div class="guide-figures" aria-label="Study resources"><div><strong>{len(subjects)}</strong><span>competency areas</span></div>'
     f'<div><strong>{n_topics}</strong><span>named outline topics</span></div>'
     f'<div><strong>{n_q:,}</strong><span>usable practice MCQs</span></div></div></section>'
     '<section class="guide-plan" aria-labelledby="guide-plan-title"><header class="guide-section-head">'
     '<div><p class="guide-eyebrow">A practical rhythm</p><h2 id="guide-plan-title">Four steps from outline to review</h2></div>'
     '<p>Use the official outline to decide what to study, then let practice show you what to revisit.</p></header>'
     '<ol class="guide-steps">'
     '<li><span>01</span><div><h3>Map the paper</h3><p>Open the <a href="/syllabus/">syllabus</a>, compare area weights and mark topics that need more attention.</p></div></li>'
     '<li><span>02</span><div><h3>Build understanding</h3><p>Practise one subject at a time without a timer. Read each explanation before moving on.</p></div></li>'
     '<li><span>03</span><div><h3>Mix question styles</h3><p>Try conceptual, scenario, calculation and code questions to get comfortable with different ways of testing a topic.</p></div></li>'
     '<li><span>04</span><div><h3>Test and refine</h3><p>When ready, take an all-subject set of 20 or more questions for a timed, weighted mock. Use your progress dashboard to spot low-accuracy styles and practise them again.</p></div></li>'
     '</ol></section>'
     '<section class="guide-faq" aria-labelledby="guide-faq-title"><header class="guide-section-head">'
     '<div><p class="guide-eyebrow">Quick answers</p><h2 id="guide-faq-title">Frequently asked questions</h2></div>'
     '<p>Details about question sets, timing and how this independent study site works.</p></header>'
     '<div class="guide-faq-grid">' + "".join(
         f'<article><h3>{E(q)}</h3><p>{E(a)}</p></article>' for q, a in faq) + '</div></section>'
     '<section class="guide-next"><div><p class="guide-eyebrow">Ready to begin?</p><h2>Start with one area.</h2>'
     '<p>Choose a subject, practise at your own pace, and come back to review your progress.</p></div>'
     '<a class="btn" href="/practice/">Build a practice set <span aria-hidden="true">→</span></a></section>',
     ld=[{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
         {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}],
     page_class="prose exam-guide-page")
info("/about/", "About", f"About {NAME}: free practice for the {CFG['exam_short']}.", f"About {E(NAME)}",
     f'<section class="guide-hero" aria-labelledby="about-hero-title"><div class="guide-hero-copy">'
     f'<p class="guide-eyebrow">About the project</p><h2 id="about-hero-title">A focused place to prepare for the {E(CFG["exam_short"])}.</h2>'
     f'<p>{E(NAME)} brings the outline, subject-wise MCQs with explanations, weighted mocks and a private progress dashboard together in one study space.</p>'
     '<div class="guide-actions"><a class="btn" href="/syllabus/">Explore the syllabus <span aria-hidden="true">→</span></a>'
     '<a class="btn ghost" href="/practice/">Build a practice set</a></div></div>'
     f'<div class="guide-figures" aria-label="Study resources"><div><strong>{len(subjects)}</strong><span>competency areas</span></div>'
     f'<div><strong>{n_topics}</strong><span>named outline topics</span></div>'
     f'<div><strong>{n_q:,}</strong><span>usable practice MCQs</span></div></div></section>'
     '<section class="about-values" aria-labelledby="about-values-title"><header class="guide-section-head">'
     '<div><p class="about-kicker">How it helps</p><h2 id="about-values-title">Study, practise, review.</h2></div>'
     '<p>Use the outline to choose a focus, then use questions and saved progress to guide your next step.</p></header>'
     '<div class="about-values-grid">'
     '<article><span>01</span><h3>Follow the outline</h3><p>See competency areas, their paper weights and the named topics listed for study.</p></article>'
     '<article><span>02</span><h3>Learn from practice</h3><p>Answer subject-wise MCQs, read explanations and try different question styles.</p></article>'
     '<article><span>03</span><h3>Review your progress</h3><p>Track answered questions in this browser and revisit styles that need more practice.</p></article>'
     '</div></section>'
     '<section class="about-note"><div><p class="about-kicker">Independent study resource</p><h2>Official announcements come first.</h2></div>'
     '<p>PrepNSCT is not affiliated with any examination authority. Confirm exam dates, format and rules through official notices. Questions and explanations are written and reviewed by the site owner; if you find a mistake, <a href="/contact/">please let us know</a>.</p></section>'
     '<section class="about-connect"><header><p class="about-kicker">Connect</p><h2>Find me online</h2>'
     '<p>Follow along or get in touch about the site.</p></header>'
     f'<div class="about-social-grid">{ABOUT_SOCIAL_LINKS}</div></section>'
     '<section class="about-contact"><h2>Contact directly</h2>'
     f'<a href="mailto:{E(CFG["email"])}">{E(CFG["email"])}</a>'
     f'<a href="tel:{E(CFG["phone"])}">{E(CFG["phone"])}</a></section>',
     page_class="prose about-page")
info("/contact/", "Contact", f"Contact {NAME} to report a wrong answer or suggest a topic.", "Contact",
     '<section class="contact-hero"><div><p class="contact-kicker">Get in touch</p>'
     '<h2>Help make PrepNSCT better.</h2>'
     '<p>Found a wrong answer, spotted a typo, or have a topic suggestion? Reach out directly and include a little context.</p></div>'
     '<div class="contact-hero-mark" aria-hidden="true"><span>QUESTIONS</span><strong>WELCOME</strong><i></i><small>PrepNSCT · Contact</small></div></section>'
     '<div class="contact-layout"><div class="contact-methods" aria-label="Contact options">'
     f'<a class="contact-method" href="mailto:{E(CFG["email"])}"><span class="contact-method-icon" aria-hidden="true">@</span>'
     f'<span class="contact-method-main"><small>Email</small><strong>{E(CFG["email"])}</strong><span>Corrections, typos and suggestions</span></span>'
     '<span class="contact-method-arrow" aria-hidden="true">→</span></a>'
     f'<a class="contact-method" href="tel:{E(CFG["phone"])}"><span class="contact-method-icon" aria-hidden="true">TEL</span>'
     f'<span class="contact-method-main"><small>Phone</small><strong>{E(CFG["phone"])}</strong><span>Call directly</span></span>'
     '<span class="contact-method-arrow" aria-hidden="true">→</span></a></div>'
     '<aside class="contact-brief"><p class="contact-kicker">For a useful report</p><h2>Send a little context</h2>'
     '<p>These details make it easier to find and check the issue.</p>'
     '<ol><li>The question text or page link</li><li>What seems incorrect</li><li>A suggested correction or source, if available</li></ol></aside></div>'
     '<section class="contact-next"><div><p class="contact-kicker">Keep preparing</p><h2>Back to your study plan?</h2>'
     '<p>Browse the outline or build a question set whenever you are ready.</p></div>'
     '<div><a class="btn ghost" href="/syllabus/">View syllabus</a><a class="btn" href="/practice/">Start practice <span aria-hidden="true">→</span></a></div></section>',
     page_class="prose contact-page")
info("/privacy/", "Privacy Policy", f"How {NAME} handles data, cookies and advertising.", "Privacy policy",
     f'<section class="privacy-hero"><div><p class="privacy-eyebrow">Privacy, clearly</p>'
     '<h2>Your study progress stays in your browser.</h2>'
     f'<p>{E(NAME)} has no account system. This page explains what the practice tools save and how advertising may use cookies.</p>'
     f'<span class="privacy-updated">Last updated {today}</span></div>'
     '<span class="privacy-hero-mark" aria-hidden="true">PRIVATE<br><b>BY DESIGN</b></span></section>'
     '<div class="privacy-summary" aria-label="Privacy at a glance">'
     '<article><span>01</span><h2>No account</h2><p>The practice tools do not ask for your name or email.</p></article>'
     '<article><span>02</span><h2>Browser storage</h2><p>Answers and progress stay in this browser and do not sync across devices.</p></article>'
     '<article><span>03</span><h2>Ad cookies</h2><p>Google and its partners may use cookies if ads are shown.</p></article></div>'
     '<div class="privacy-layout"><nav class="privacy-nav" aria-label="Privacy policy sections"><p>On this page</p>'
     '<a href="#privacy-accounts">Accounts and information</a><a href="#privacy-progress">Saved progress</a>'
     '<a href="#privacy-ads">Advertising and cookies</a><a href="#privacy-contact">Contact</a></nav>'
     '<div class="privacy-policy-content">'
     f'<section id="privacy-accounts"><p class="privacy-section-label">01 / Information</p><h2>No accounts or practice profile</h2>'
     f'<p>{E(NAME)} has no sign-up or login. The practice tools do not ask for your name or email, and we do not collect those details through the practice tools.</p></section>'
     '<section id="privacy-progress"><p class="privacy-section-label">02 / Local storage</p><h2>Your progress stays on this device</h2>'
     '<p>Answers and progress are saved in this browser using local storage. They are not synced to an account, and the site owner cannot see your saved answers.</p>'
     '<p>Clearing this browser\'s site data removes the saved progress. It also will not appear automatically if you switch browsers or devices.</p></section>'
     '<section id="privacy-ads"><p class="privacy-section-label">03 / Advertising</p><h2>Ads and cookies</h2>'
     '<p>We may show ads served by Google AdSense. Google and its partners may use cookies to serve ads based on your visits to this and other sites.</p>'
     '<p>You can manage personalised ads in <a href="https://adssettings.google.com" rel="noopener">Google Ad Settings</a> and read more in '
     '<a href="https://policies.google.com/technologies/ads" rel="noopener">Google\'s advertising policy</a>.</p></section>'
     f'<section id="privacy-contact"><p class="privacy-section-label">04 / Questions</p><h2>Contact</h2>'
     f'<p>Questions about this policy? Email <a href="mailto:{E(CFG["email"])}">{E(CFG["email"])}</a> or call '
     f'<a href="tel:{E(CFG["phone"])}">{E(CFG["phone"])}</a>.</p></section></div></div>',
     page_class="prose privacy-page")
info("/terms/", "Terms and Disclaimer", f"Terms of use and disclaimer for {NAME}.", "Terms and disclaimer",
     f'<section class="terms-hero"><div><p class="terms-eyebrow">Terms and disclaimer</p>'
     '<h2>A study resource, not an official promise.</h2>'
     f'<p>{E(NAME)} is provided free for study purposes. Use it to support your preparation, and check official notices for exam information.</p>'
     '</div><span class="terms-hero-mark" aria-hidden="true">STUDY<br><b>WITH CARE</b></span></section>'
     '<section class="terms-principles" aria-label="Important terms">'
     '<article><span>01</span><h2>For study use</h2><p>The site and its materials are provided free for study purposes.</p></article>'
     '<article><span>02</span><h2>Use with care</h2><p>Content is offered as is, without a guarantee of accuracy or exam results.</p></article>'
     '<article><span>03</span><h2>Independent resource</h2><p>PrepNSCT is not affiliated with, endorsed by, or connected to an examination authority.</p></article>'
     '</section>'
     '<section class="terms-official"><div><p class="terms-eyebrow">The official source</p>'
     '<h2>Follow official announcements for exam decisions.</h2>'
     '<p>Exam rules, dates and syllabus changes should be confirmed through official notices.</p></div>'
     '<a class="btn" href="/syllabus/">View the study outline <span aria-hidden="true">→</span></a></section>'
     '<section class="terms-reuse"><p class="terms-eyebrow">Content and reuse</p><h2>Please do not republish questions in bulk.</h2>'
     '<p>You may not copy or republish PrepNSCT questions and explanations in bulk without permission. For questions about the site, <a href="/contact/">contact us</a>.</p></section>',
     page_class="prose terms-page")

write("404.html", layout("/404.html", f"Page not found | {NAME}", "Page not found.",
      '<section class="wrap not-found-page" aria-labelledby="not-found-title">'
      '<div class="not-found-mark" aria-hidden="true"><span>404</span><small>NO MATCH FOUND</small></div>'
      '<div class="not-found-copy"><h1 id="not-found-title">This page isn\'t here.</h1>'
      '<p class="lede">The link may have changed, or the address may be mistyped. Head back to a useful part of your NSCT preparation.</p>'
      '<div class="not-found-actions"><a class="btn" href="/">Go to homepage</a>'
      '<a class="btn ghost" href="/syllabus/">Browse the syllabus</a></div>'
      '<p class="not-found-next">Ready to practise? <a href="/practice/">Build a question set.</a></p></div></section>', index=False))

# ---------- ASSETS ----------
shutil.copytree(f"{R}/static", OUT, dirs_exist_ok=True)
shutil.copytree(f"{R}/public", OUT, dirs_exist_ok=True)
if os.path.isfile(PROMPTS_PDF_SOURCE):
    shutil.copy2(PROMPTS_PDF_SOURCE, PROMPTS_PDF_OUTPUT)
master_resources_pdf = os.path.join(R, "NSCT_File_00_Master-Resources.pdf")
if os.path.isfile(master_resources_pdf):
    shutil.copy2(master_resources_pdf, os.path.join(OUT, "NSCT_File_00_Master-Resources.pdf"))
js_q = [{
    "id": q["id"], "s": q["s"], "kind": q["kind"], "q": q["q"],
    "o": q["o"], "a": q["a"], "e": q["e"], "eh": render_markdown(q["e"]),
} for q in questions]
js_s = [{
    "slug": s["slug"], "name": s["name"], "weight": s["weight"], "full": s.get("full", ""),
    "topics": s["topics"], "estimated_mcqs": s["estimated_mcqs"], "priority": s["priority"],
    "study_focus": s["study_focus"], "vu_courses": s["vu_courses"],
} for s in subjects]
write("assets/questions.js", "window.SUBJECTS=" + json.dumps(js_s, ensure_ascii=False) + ";window.QUESTIONS=" + json.dumps(js_q, ensure_ascii=False) + ";")
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' +
      "".join(f"<url><loc>{DOM}{u}</loc><lastmod>{today}</lastmod></url>" for u in PAGES) + "</urlset>")
write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {DOM}/sitemap.xml\n")
write(f"{INDEXNOW_KEY}.txt", INDEXNOW_KEY + "\n")
subject_links = "\n".join(
    f"- [{s['name']} practice]({DOM}/subjects/{s['slug']}/): topics, paper weightage, MCQs and explanations."
    for s in subjects)
write("llms.txt", f"""# {NAME}

> Independent study resource for the {CFG['exam_short']}. Provides {n_q:,} subject-wise practice MCQs with explanations, the {len(subjects)}-area outline, and weighted mock tests. Not affiliated with an examination authority.

## Main pages
- [Home]({DOM}/): Overview of study resources and how practice works.
- [Syllabus]({DOM}/syllabus/): Competency areas, named topics and paper weightage.
- [Resources]({DOM}/resources/): Video courses and practice links for all 10 NSCT subjects.
- [Practice]({DOM}/practice/): Build subject-wise or timed mixed practice sets.
- [Exam guide]({DOM}/exam-guide/): Study approach and common questions.
- [About]({DOM}/about/): About the independent study project.
- [Contact]({DOM}/contact/): Report an answer issue or suggest a topic.

## Subject practice
{subject_links}

## Notes
- Question pages include answers and explanations in their HTML.
- Confirm exam dates, format and rules through official announcements.
- Student progress is stored in the user's browser; no account is required.
""")
if CFG["adsense"]:
    write("ads.txt", f"google.com, {CFG['adsense'].replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n")
if excluded_questions:
    skipped = ", ".join(f"{question_id} ({reason})" for question_id, reason in excluded_questions)
    print(f"WARNING: excluded {len(excluded_questions)} invalid source MCQs: {skipped}")
pdf_topic_count = sum(s.get("topic_count_in_pdf_table", 0) for s in subjects)
if pdf_topic_count and pdf_topic_count != n_topics:
    print(f"WARNING: outline topic arrays contain {n_topics} names; PDF-table metadata reports {pdf_topic_count}. Site lists named topics only.")
print(f"OK: {len(PAGES)} indexable pages, {n_q} questions, {n_topics} topics -> {OUT}")
