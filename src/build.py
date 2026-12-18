#!/usr/bin/env python3
"""Tenyale template-system static site generator.

One skeleton (line landing / list / detail / quote / trust / downloads),
one config per product line (src/config.json) + one data file per line
(src/data/<line>.json). Adding a line = add config entry + data file + rerun.

Output: written straight into the site root (the deploy root = this repo).
  * The root index.html is the hand-built homepage gateway and is NEVER
    generated or overwritten by this script; poc/ is never touched.
  * assets/css/style.css and assets/js/site.js are (re)written from the
    CSS / JS strings below.
  * Product images are converted to WebP from IMG_SRC when available; if the
    source folder is absent, the already-converted WebP files in assets/img/
    are reused as-is.

Visual system (STYLE-SPEC V1, 2026-12-17): every product line carries its own
full visual identity, selected by the line's "theme" in config.json:
  a = BBQ, dark industrial      (near-black, amber #f08c1e, condensed caps)
  b = Mounts / Ergo, editorial  (warm white, deep blue #14467c, serif + italics)
  c = Locks, bold colour blocks (deep blue #0b3c8a, amber #f5a800 diagonals)
  n = shared pages, neutral     (navy #0e2a52 header band on white, amber CTA)
Only the visual layer differs; skeleton, links, quote flow, WhatsApp float,
footer and all product facts are identical across themes.
"""
import json, os, html
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
OUT = ROOT  # site root = deploy root
IMG_SRC = os.path.expanduser("~/workspace/ace-033")
CFG = json.load(open(os.path.join(SRC, "config.json"), encoding="utf-8"))
SITE = CFG["site"]
LINES = CFG["lines"]

# Full-bleed landing hero per visual theme (files live in assets/img/).
THEME_HERO = {"a": "hero-bbq.webp", "b": "hero-mounts.webp", "c": "hero-locks.webp"}

# Web fonts per theme (system fallbacks are declared in the CSS stacks).
THEME_FONTS = {
    "a": "family=Oswald:wght@500;600;700&family=Inter:wght@400;500;600;700",
    "b": "family=Playfair+Display:ital,wght@0,500;0,600;1,500;1,600&family=Inter:wght@400;500;600;700",
    "c": "family=Archivo+Black&family=Inter:wght@400;500;600;700;800",
    "n": "family=Inter:wght@400;500;600;700;800",
}

def esc(s):
    return html.escape(str(s), quote=True)

def emph(text):
    """Escape text and wrap its last word in <em> (visual emphasis only;
    the visible text is unchanged)."""
    s = str(text)
    head, sep, last = s.rpartition(" ")
    if not sep:
        return f"<em>{esc(s)}</em>"
    return f"{esc(head)} <em>{esc(last)}</em>"

def load_data(line):
    if not line.get("data"):
        return []
    return json.load(open(os.path.join(SRC, "data", line["data"]), encoding="utf-8"))

def prefix(depth):
    return "../" * depth

def wa_link(prefill):
    from urllib.parse import quote
    return f"https://wa.me/{SITE['whatsapp_number']}?text={quote(prefill)}"

CSS = """
/* ==========================================================================
   TENYALE inner pages - STYLE-SPEC V1 (2026-12-17)
   Base skeleton + four visual themes:
   .theme-a BBQ dark industrial | .theme-b Mounts/Ergo bright editorial
   .theme-c Locks bold colour blocks | .theme-n shared pages, neutral brand
   ========================================================================== */
:root{--ink:#1c2733;--muted:#5d6b7a;--blue:#0e2a52;--blue-d:#0a1f3d;--amber:#f5a800;--bg:#ffffff;--bg2:#f4f6f9;--line:#e3e7ed;--radius:3px;
--f-body:"Inter",-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;--f-head:var(--f-body);
--hdr-bg:#ffffff;--hdr-fg:#1c2733;--logo:#0e2a52;--btn-bg:#f5a800;--btn-fg:#0e2a52;--ghost-fg:#0e2a52;--ghost-bd:#0e2a52;--amber-fg:#0e2a52;
--head:#0e2a52;--ft-bg:#0e2a52;--ft-fg:#c3cedd}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-text-size-adjust:100%}
body{font-family:var(--f-body);color:var(--ink);background:var(--bg);line-height:1.6;-webkit-font-smoothing:antialiased}
img{max-width:100%;display:block}
a{color:var(--blue);text-decoration:none}
.wrap{max-width:1200px;margin:0 auto;padding:0 24px}

/* ---- header (structure shared by all themes) ---- */
header.site{position:sticky;top:0;z-index:50;background:var(--hdr-bg);border-bottom:1px solid var(--hdr-line,var(--line));backdrop-filter:saturate(1.2) blur(6px)}
header.site .bar{display:flex;align-items:center;gap:22px;padding:14px 24px;max-width:1200px;margin:0 auto}
.logo{font-family:var(--f-logo,var(--f-body));font-weight:800;font-size:21px;letter-spacing:4px;color:var(--logo)}
.logo span{color:var(--amber)}
nav.main{display:flex;gap:4px 20px;flex-wrap:wrap;margin-left:auto}
nav.main a{color:var(--hdr-fg);font-size:13.5px;font-weight:600;padding:4px 0;border-bottom:2px solid transparent;transition:border-color .2s,color .2s}
nav.main a:hover{border-bottom-color:var(--amber)}

/* ---- buttons ---- */
.btn{display:inline-block;padding:13px 26px;border-radius:var(--radius);font-family:var(--f-btn,var(--f-body));font-weight:700;font-size:13.5px;letter-spacing:1px;text-transform:uppercase;line-height:1.25;border:2px solid var(--btn-bg);cursor:pointer;transition:background .2s,color .2s,border-color .2s,transform .2s}
.btn.primary{background:var(--btn-bg);border-color:var(--btn-bg);color:var(--btn-fg)}
.btn.primary:hover{background:var(--btn-hover,var(--btn-bg));border-color:var(--btn-hover,var(--btn-bg))}
.btn.ghost{background:transparent;color:var(--ghost-fg);border-color:var(--ghost-bd)}
.btn.ghost:hover{border-color:var(--ghost-fg)}
.btn.amber{background:var(--amber);border-color:var(--amber);color:var(--amber-fg)}
.btn.small{padding:8px 15px;font-size:12px;letter-spacing:.8px}
.cta-row{display:flex;gap:14px;flex-wrap:wrap;align-items:center}

/* ---- page hero band (shared pages) ---- */
.hero{position:relative;overflow:hidden;background:var(--hero-bg,var(--bg2));color:var(--hero-fg,var(--ink));padding:84px 0 72px}
.hero h1{font-family:var(--f-head);font-size:clamp(34px,4.6vw,56px);line-height:1.08;max-width:860px;color:inherit;font-weight:800;letter-spacing:-.5px}
.hero p.sub{margin:18px 0 28px;color:var(--hero-sub,var(--muted));font-size:17px;max-width:660px}
.kicker{display:flex;align-items:center;gap:14px;font-size:12px;font-weight:700;letter-spacing:3px;text-transform:uppercase;color:var(--kicker,var(--amber));margin-bottom:22px}
.kicker::before{content:"";width:44px;height:2px;background:currentColor;flex:none}

/* ---- line landing hero: full-bleed image + headline over it ---- */
.lhero{position:relative;isolation:isolate;overflow:hidden;display:flex;align-items:center;min-height:clamp(540px,80vh,760px);background:var(--bg)}
.lhero-bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:right center;z-index:-2}
.lhero-shade{position:absolute;inset:0;z-index:-1;pointer-events:none}
.lhero-in{position:relative;width:100%;padding-top:72px;padding-bottom:84px}
.lhero-copy{max-width:min(580px,46%)}
.lhero h1{font-family:var(--f-head);color:var(--hero-fg,var(--ink));line-height:.98}
.lhero p.sub{margin:24px 0 34px;font-size:18px;color:var(--hero-sub,var(--muted));max-width:470px}

/* ---- list page header ---- */
.lhead{position:relative;overflow:hidden;background:var(--bg);padding:26px 0 60px;border-bottom:1px solid var(--line)}
.lhead h1{position:relative;z-index:1;font-family:var(--f-head);color:var(--head);font-size:clamp(36px,5vw,68px);line-height:1;margin:44px 0 16px;max-width:900px}
.lhead p.note{position:relative;z-index:1;margin-bottom:0}
.bg-num{display:none}

/* ---- trust numbers ---- */
.trust{background:var(--trust-bg,var(--bg));border-bottom:1px solid var(--line)}
.trustbar{display:grid;grid-template-columns:repeat(4,1fr)}
.trustbar .t{position:relative;overflow:hidden;padding:30px 24px;border-left:1px solid var(--line)}
.trustbar .t:first-child{border-left:0}
.trustbar .t-bg{display:none}
.trustbar .v{position:relative;font-family:var(--f-head);font-size:34px;font-weight:800;line-height:1.1;color:var(--trust-v,var(--blue))}
.trustbar .l{position:relative;font-size:12px;letter-spacing:1.4px;text-transform:uppercase;color:var(--muted);margin-top:6px}

/* ---- sections & numbered headings ---- */
section.block{position:relative;padding:80px 0;background:var(--bg)}
section.block.alt{background:var(--bg2)}
.sec-head{position:relative;margin-bottom:14px}
.sec-idx{display:inline-block;font-size:12px;font-weight:700;letter-spacing:2.5px;color:var(--amber);margin-bottom:10px}
h2.sec{font-family:var(--f-head);font-size:clamp(26px,3vw,38px);line-height:1.12;color:var(--head);font-weight:800}
h2.sec em{font-style:normal;color:var(--em,inherit)}
p.note{color:var(--muted);margin-bottom:28px;max-width:720px}
.inq-grid{display:grid;grid-template-columns:1.3fr 1fr;gap:24px 48px;align-items:end}
.inq-grid p.note{margin-bottom:0}
.inq-grid .cta-row{justify-content:flex-end}
.more-row{margin-top:36px}

/* ---- product cards ---- */
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:22px}
.card{position:relative;background:var(--card-bg,#fff);border:1px solid var(--card-bd,var(--line));border-radius:var(--radius);overflow:hidden;display:flex;flex-direction:column;transition:border-color .2s,transform .2s,box-shadow .2s}
.card .ph{aspect-ratio:4/3;background:var(--ph-bg,#fff);display:flex;align-items:center;justify-content:center;overflow:hidden}
.card .ph img{width:100%;height:100%;object-fit:contain;padding:14px}
.ph-placeholder{text-align:center;color:var(--muted);padding:18px}
.ph-placeholder .t{display:block;font-family:var(--f-head);font-weight:800;font-size:22px;color:var(--ink)}
.ph-placeholder .s{display:block;font-size:11px;margin-top:6px;letter-spacing:1.5px;text-transform:uppercase}
.card .body{position:relative;padding:18px 18px 20px;display:flex;flex-direction:column;gap:8px;flex:1}
.card-meta{display:flex;justify-content:space-between;align-items:center;gap:10px}
.card-idx{display:none}
.cat-no{font-size:11px;font-weight:700;letter-spacing:2px;color:var(--amber);text-transform:uppercase}
.card h3{font-family:var(--f-head);font-size:22px;line-height:1.1;color:var(--ink)}
.card .type{font-size:14px;color:var(--muted)}
dl.specs{font-size:13px;margin-top:4px}
dl.specs div{display:flex;justify-content:space-between;gap:12px;padding:6px 0;border-top:1px solid var(--line)}
dl.specs dt{color:var(--muted)}
dl.specs dd{color:var(--ink);font-weight:600;text-align:right}
.card .foot{margin-top:auto;padding-top:12px;display:flex;gap:8px;flex-wrap:wrap}
.tag{display:inline-block;font-size:12.5px;color:var(--muted);border:1px solid var(--line);border-radius:var(--radius);padding:6px 12px;margin:0 4px 10px 0}
.filters{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:30px}
.filters button{padding:8px 16px;border-radius:var(--radius);border:1px solid var(--line);background:transparent;color:var(--ink);font-family:inherit;font-weight:600;cursor:pointer;font-size:13px}
.filters button.active{background:var(--blue);color:#fff;border-color:var(--blue)}
.crumbs{font-size:12.5px;letter-spacing:.4px;color:var(--muted);padding:18px 0 0}
.crumbs a{color:var(--muted);border-bottom:1px solid transparent}
.crumbs a:hover{color:var(--ink);border-bottom-color:var(--amber)}

/* ---- product detail: image left, specs right ---- */
.pd{position:relative;padding:0 0 80px;background:var(--bg)}
.detail{display:grid;grid-template-columns:1.05fr 1fr;gap:56px;padding-top:34px;align-items:start}
.gallery{position:sticky;top:92px}
.gallery .main{border:1px solid var(--line);border-radius:var(--radius);aspect-ratio:1/1;display:flex;align-items:center;justify-content:center;background:var(--ph-bg,#fff);overflow:hidden}
.gallery .main img{width:100%;height:100%;object-fit:contain;padding:28px}
.gallery .cap{margin-top:10px;font-size:12.5px;color:var(--muted)}
.thumbs{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-top:12px}
.thumbs .th{border:1px dashed var(--line);border-radius:var(--radius);aspect-ratio:1/1;display:flex;align-items:center;justify-content:center;color:var(--muted);font-size:11.5px;text-align:center;padding:6px}
.pd-model{font-family:var(--f-head);font-size:clamp(42px,5.4vw,72px);line-height:.98;color:var(--head);margin:12px 0 12px;font-weight:800}
.pd-type{color:var(--muted);font-size:17px;margin-bottom:26px}
.pd-info .sec-head{margin-top:44px}
.pd-info h2.sec{font-size:clamp(22px,2.4vw,28px)}
.pd-info p.note{margin-bottom:0}
table.spec-table{width:100%;border-collapse:collapse;margin:16px 0 8px}
table.spec-table th,table.spec-table td{padding:12px 14px;text-align:left;font-size:14.5px;border-bottom:1px solid var(--line);vertical-align:top}
table.spec-table th{font-weight:600;color:var(--muted)}
table.spec-table tbody th{width:42%}
table.spec-table td{color:var(--ink);font-weight:600}
table.spec-table thead th{font-size:11.5px;letter-spacing:2px;text-transform:uppercase;color:var(--th-fg,var(--blue));border-bottom:2px solid var(--th-line,var(--amber))}
.kv{display:grid;grid-template-columns:1fr 1fr;border-top:1px solid var(--line);margin:0 0 28px}
.kv .item{padding:14px 16px 14px 0;border-bottom:1px solid var(--line)}
.kv .item:nth-child(even){padding-left:16px;border-left:1px solid var(--line)}
.kv .k{font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:1.5px}
.kv .v{font-weight:700;font-size:16px;color:var(--ink);margin-top:2px}

/* ---- quote form ---- */
form.quote{display:grid;gap:18px;max-width:680px}
form.quote label{font-weight:600;font-size:13px;letter-spacing:.3px;display:grid;gap:7px;color:var(--ink)}
form.quote input,form.quote textarea,form.quote select{padding:13px 14px;border:1px solid #cfd6df;border-radius:var(--radius);font-size:15px;font-family:inherit;width:100%;background:#fff;color:#1c2733}
form.quote input:focus,form.quote textarea:focus,form.quote select:focus{outline:2px solid var(--blue);outline-offset:1px;border-color:var(--blue)}
form.quote button{justify-self:start}

/* ---- footer (structure shared by all themes) ---- */
footer.site{background:var(--ft-bg);color:var(--ft-fg);padding:56px 0 44px}
footer.site a{color:#fff}
footer.site a:hover{color:var(--amber)}
footer.site .cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:28px}
footer.site h4{font-family:var(--f-body);font-size:12px;letter-spacing:2.5px;text-transform:uppercase;color:#fff;margin-bottom:14px}
footer.site li{list-style:none;margin:6px 0;font-size:14.5px}
.wa-float{position:fixed;right:18px;bottom:18px;z-index:60;background:#25d366;color:#fff;font-weight:800;border-radius:30px;padding:13px 20px;box-shadow:0 6px 18px rgba(0,0,0,.22);font-size:15px}

/* ==========================================================================
   A - BBQ: dark industrial
   ========================================================================== */
body.theme-a{--ink:#f2f0eb;--muted:#a7a49c;--blue:#f08c1e;--blue-d:#c86f10;--amber:#f08c1e;--bg:#101114;--bg2:#17181c;--line:#2a2b30;--radius:2px;
--f-head:"Oswald","Bebas Neue","Arial Narrow","Roboto Condensed",Impact,sans-serif;--f-btn:var(--f-head);--f-logo:var(--f-head);
--hdr-bg:rgba(16,17,20,.94);--hdr-fg:#d9d6cf;--hdr-line:#24252a;--logo:#f2f0eb;
--btn-bg:#f08c1e;--btn-fg:#101114;--btn-hover:#ffa43d;--ghost-fg:#f2f0eb;--ghost-bd:#4a4b52;--amber-fg:#101114;
--head:#f2f0eb;--em:#f08c1e;--hero-fg:#f2f0eb;--hero-sub:#a7a49c;--kicker:#f08c1e;--trust-v:#f08c1e;--trust-bg:#17181c;
--card-bg:#1a1b20;--card-bd:#2a2b30;--ph-bg:radial-gradient(120% 95% at 50% 35%,#efebe3 0%,#c6c0b4 100%);--th-fg:#f08c1e;--th-line:#f08c1e;
--ft-bg:#0a0b0d;--ft-fg:#8f8c85;--m-ratio:1/1;--m-shade:linear-gradient(0deg,#101114 0%,rgba(16,17,20,0) 45%)}
body.theme-a h1,body.theme-a h2,body.theme-a h3,body.theme-a .pd-model,body.theme-a .trustbar .v{text-transform:uppercase;letter-spacing:-.01em;font-weight:700}
body.theme-a .logo{letter-spacing:5px;font-weight:700}
body.theme-a nav.main a{text-transform:uppercase;letter-spacing:1px;font-size:12.5px}
body.theme-a .btn{letter-spacing:1.5px;font-weight:600;font-size:14.5px}
body.theme-a .btn.small{font-size:12.5px}
body.theme-a .btn.ghost:hover{border-color:#f08c1e;color:#f08c1e}
body.theme-a .lhero-shade{background:linear-gradient(90deg,#101114 0%,#101114 42%,rgba(16,17,20,.9) 52%,rgba(16,17,20,.25) 72%,rgba(16,17,20,0) 86%),linear-gradient(0deg,#101114 0%,rgba(16,17,20,0) 30%)}
body.theme-a .lhero h1{font-size:clamp(54px,7.4vw,108px);line-height:.9}
body.theme-a .lhero h1 em{display:block;font-style:normal;color:#f08c1e}
body.theme-a .lhero-in::after{content:"";position:absolute;left:24px;bottom:40px;width:min(560px,60%);height:2px;background:linear-gradient(90deg,#f08c1e,rgba(240,140,30,0))}
body.theme-a section.block{border-top:1px solid #222328}
body.theme-a section.block::before{content:"";position:absolute;left:0;top:-1px;width:min(460px,40%);height:2px;background:linear-gradient(90deg,#f08c1e,rgba(240,140,30,0))}
body.theme-a section.block.inq{background:radial-gradient(55% 140% at 100% 100%,rgba(240,140,30,.20),rgba(240,140,30,0) 70%),#17181c}
body.theme-a .sec-idx{font-family:var(--f-head);font-size:13px;letter-spacing:3px;color:#f08c1e}
body.theme-a .sec-idx::after{content:"";display:inline-block;width:36px;height:2px;background:#f08c1e;vertical-align:middle;margin-left:12px}
body.theme-a h2.sec{font-size:clamp(32px,3.8vw,50px);line-height:1}
body.theme-a .trust{border-bottom:1px solid #222328}
body.theme-a .trustbar .t{border-left-color:#26272c}
body.theme-a .trustbar .v{font-size:44px}
body.theme-a .lhead{background:radial-gradient(60% 130% at 100% 100%,rgba(240,140,30,.22),rgba(240,140,30,0) 62%),#101114;border-bottom:1px solid #222328}
body.theme-a .lhead::after{content:"";position:absolute;left:0;bottom:-1px;width:min(460px,40%);height:2px;background:linear-gradient(90deg,#f08c1e,rgba(240,140,30,0))}
body.theme-a .lhead h1{font-size:clamp(44px,6.4vw,92px);line-height:.92}
body.theme-a .lhead h1 em,body.theme-a h2.sec em{font-style:normal;color:#f08c1e}
body.theme-a .card{border-radius:2px}
body.theme-a .card:hover{border-color:#f08c1e;transform:translateY(-3px);box-shadow:0 14px 30px rgba(0,0,0,.45),0 0 0 1px #f08c1e}
body.theme-a .card .ph{border-bottom:1px solid #2a2b30}
body.theme-a .card .ph img,body.theme-a .gallery .main img{mix-blend-mode:multiply}
body.theme-a .card .ph{padding:14px}
body.theme-a .card .ph img{padding:0;clip-path:inset(2% 1% 3% 1%)}
body.theme-a .card h3{font-size:42px;line-height:.92;margin-top:2px}
body.theme-a .ph-placeholder .t{color:#101114}
body.theme-a .ph-placeholder .s{color:#4a4842}
body.theme-a .filters button{border-color:#34353b;color:#d9d6cf;font-family:var(--f-head);text-transform:uppercase;letter-spacing:1.5px;font-weight:500}
body.theme-a .filters button.active{background:#f08c1e;border-color:#f08c1e;color:#101114}
body.theme-a .tag{border-color:#34353b;color:#c9c6be;background:#141519}
body.theme-a .gallery .main{border-color:#2a2b30}
body.theme-a .gallery .main{padding:20px}
body.theme-a .gallery .main img{padding:0;clip-path:inset(2% 1% 3% 1%)}
body.theme-a .thumbs .th{border-color:#34353b;background:#141519;color:#6f6c66}
body.theme-a .pd-model{font-size:clamp(56px,7vw,96px);line-height:.9}
body.theme-a .kv{gap:8px;border:0}
body.theme-a .kv .item{background:#1a1b20;border:0;border-left:2px solid #f08c1e;padding:12px 14px}
body.theme-a table.spec-table th,body.theme-a table.spec-table td{border-bottom-color:#26272c}
body.theme-a table.spec-table tbody tr:nth-child(even) th,body.theme-a table.spec-table tbody tr:nth-child(even) td{background:#15161a}
body.theme-a table.spec-table thead th{font-family:var(--f-head);font-size:13px;letter-spacing:2.5px}
body.theme-a footer.site{border-top:1px solid #222328}

/* ==========================================================================
   B - TV Mounts / Ergo: bright editorial
   ========================================================================== */
body.theme-b{--ink:#22303c;--muted:#6b7680;--blue:#14467c;--blue-d:#0e335c;--amber:#14467c;--bg:#faf9f6;--bg2:#ffffff;--line:#dcd8d0;--radius:1px;
--f-head:"Playfair Display","Source Serif Pro","Noto Serif",Georgia,"Times New Roman",serif;
--hdr-bg:rgba(250,249,246,.96);--hdr-fg:#22303c;--hdr-line:#dcd8d0;--logo:#14467c;
--btn-bg:#14467c;--btn-fg:#ffffff;--btn-hover:#0e335c;--ghost-fg:#14467c;--ghost-bd:#14467c;--amber-fg:#ffffff;
--head:#22303c;--em:#14467c;--hero-fg:#22303c;--hero-sub:#6b7680;--kicker:#14467c;--trust-v:#22303c;--trust-bg:#faf9f6;
--card-bg:transparent;--card-bd:transparent;--ph-bg:#efece6;--th-fg:#22303c;--th-line:#22303c;
--ft-bg:#1d2a36;--ft-fg:#aab3bb;--m-ratio:4/5;--m-shade:linear-gradient(0deg,#faf9f6 0%,rgba(250,249,246,0) 40%)}
body.theme-b h1,body.theme-b h2,body.theme-b .pd-model,body.theme-b .card .type,body.theme-b .trustbar .v{font-weight:500;letter-spacing:-.02em}
body.theme-b h1 em,body.theme-b h2 em{font-style:italic;color:#14467c}
body.theme-b .logo{letter-spacing:6px}
body.theme-b nav.main a{font-weight:500}
body.theme-b nav.main a:hover{border-bottom-color:#14467c}
body.theme-b .btn{letter-spacing:1.8px;font-weight:600;font-size:12.5px;border-width:1px}
body.theme-b .btn.ghost{border-color:transparent;border-bottom-color:#14467c;padding-left:0;padding-right:0;border-radius:0}
body.theme-b .btn.ghost::after{content:"\\2192";margin-left:10px}
body.theme-b .btn.ghost:hover{border-bottom-color:#22303c;color:#22303c}
body.theme-b .lhero-bg{object-position:right top}
body.theme-b .lhero-shade{background:linear-gradient(90deg,#faf9f6 0%,#faf9f6 44%,rgba(250,249,246,.86) 54%,rgba(250,249,246,0) 70%),linear-gradient(0deg,#faf9f6 0%,rgba(250,249,246,0) 28%)}
body.theme-b .lhero h1{font-size:clamp(50px,6.2vw,92px);line-height:1}
body.theme-b .kicker{font-weight:600;letter-spacing:3.5px;font-size:11.5px}
body.theme-b .kicker::before{height:1px;width:56px}
body.theme-b section.block{padding:100px 0;border-top:1px solid #dcd8d0}
body.theme-b .sec-head{margin-bottom:18px}
body.theme-b .sec-idx{display:flex;align-items:center;gap:16px;font-size:12px;font-weight:600;letter-spacing:3px;color:#14467c;margin-bottom:22px}
body.theme-b .sec-idx::after{content:"";flex:1;height:1px;background:#dcd8d0}
body.theme-b h2.sec{font-size:clamp(34px,4.2vw,56px);line-height:1.05}
body.theme-b .trustbar .t{padding:36px 28px}
body.theme-b .trustbar .v{font-size:44px}
body.theme-b .trustbar .l{letter-spacing:2px;font-size:11px}
body.theme-b .lhead{padding-bottom:72px}
body.theme-b .lhead h1{font-size:clamp(44px,6vw,84px);line-height:1.02}
body.theme-b .grid{gap:64px 40px}
body.theme-b .card{border:0;border-top:1px solid #22303c;border-radius:0;padding-top:22px;overflow:visible}
body.theme-b .card:hover .ph{background:#e8e4dc}
body.theme-b .card .ph{transition:background .2s}
body.theme-b .card .ph img,body.theme-b .gallery .main img{mix-blend-mode:multiply}
body.theme-b .card .body{padding:20px 0 0;gap:10px}
body.theme-b .card-idx{display:block;font-size:11px;letter-spacing:2px;color:#9aa2a9;font-weight:600}
body.theme-b .card h3{font-family:var(--f-body);font-size:12px;font-weight:700;letter-spacing:2.5px;text-transform:uppercase;color:#14467c}
body.theme-b .card.no-type h3{font-family:var(--f-head);font-size:30px;font-weight:500;letter-spacing:-.02em;text-transform:none;color:#22303c}
body.theme-b .card .type{font-family:var(--f-head);font-size:27px;line-height:1.12;color:#22303c}
body.theme-b .card .cat-no{color:#6b7680;letter-spacing:2.5px}
body.theme-b .ph-placeholder .t{font-style:italic;font-weight:500;font-size:30px;color:#22303c}
body.theme-b .ph-placeholder .s{color:#8a939b}
body.theme-b .filters{gap:30px;border-bottom:1px solid #dcd8d0;margin-bottom:48px}
body.theme-b .filters button{background:none;border:0;border-bottom:2px solid transparent;border-radius:0;padding:12px 0;margin-bottom:-1px;color:#6b7680;font-size:12px;letter-spacing:2px;text-transform:uppercase}
body.theme-b .filters button.active{background:none;color:#14467c;border-bottom-color:#14467c}
body.theme-b .tag{border:0;border-bottom:1px solid #dcd8d0;border-radius:0;padding:8px 2px;margin-right:22px;font-size:14px;color:#22303c}
body.theme-b .gallery .main{border:0}
body.theme-b .thumbs .th{border-style:solid;border-color:#e4e0d8;color:#9aa2a9}
body.theme-b .pd-model{font-size:clamp(48px,6vw,84px);line-height:1}
body.theme-b .pd-type{font-family:var(--f-head);font-style:italic;color:#14467c;font-size:22px}
body.theme-b table.spec-table th,body.theme-b table.spec-table td{padding:14px 0;border-bottom:1px solid #dcd8d0;font-size:15px}
body.theme-b table.spec-table thead th{border-bottom:1px solid #22303c;font-weight:600}
body.theme-b table.spec-table td{font-weight:500}

/* ==========================================================================
   C - Locks: bold colour blocks
   ========================================================================== */
body.theme-c{--ink:#ffffff;--muted:#b9c9e6;--blue:#f5a800;--blue-d:#d99500;--amber:#f5a800;--bg:#0b3c8a;--bg2:#08306f;--line:rgba(255,255,255,.18);--radius:0;
--f-head:"Archivo Black","Arial Black","Helvetica Neue",Impact,sans-serif;--f-logo:var(--f-head);
--hdr-bg:#0b3c8a;--hdr-fg:#ffffff;--hdr-line:rgba(255,255,255,.14);--logo:#ffffff;
--btn-bg:#f5a800;--btn-fg:#0b3c8a;--btn-hover:#ffbb1f;--ghost-fg:#ffffff;--ghost-bd:rgba(255,255,255,.6);--amber-fg:#0b3c8a;
--head:#ffffff;--em:#f5a800;--hero-fg:#ffffff;--hero-sub:#c9d7f0;--kicker:#f5a800;--trust-v:#0b3c8a;--trust-bg:#f5a800;
--card-bg:#ffffff;--card-bd:#ffffff;--ph-bg:#ffffff;--th-fg:#0b3c8a;--th-line:#f5a800;
--ft-bg:#062a63;--ft-fg:#b9c9e6;--m-ratio:4/5;--m-shade:linear-gradient(0deg,#0b3c8a 0%,rgba(11,60,138,0) 40%)}
body.theme-c h1,body.theme-c h2,body.theme-c h3,body.theme-c .pd-model,body.theme-c .trustbar .v{text-transform:uppercase;font-weight:400;letter-spacing:-.01em}
body.theme-c .logo{font-weight:400;letter-spacing:3px}
body.theme-c nav.main a{text-transform:uppercase;letter-spacing:.8px;font-size:12.5px;font-weight:700}
body.theme-c .btn{font-weight:800;letter-spacing:1.2px}
body.theme-c .btn.ghost:hover{background:#ffffff;color:#0b3c8a;border-color:#ffffff}
body.theme-c .lhero-shade{background:linear-gradient(90deg,#0b3c8a 0%,#0b3c8a 44%,rgba(11,60,138,.86) 54%,rgba(11,60,138,0) 70%)}
body.theme-c .lhero::after{content:"";position:absolute;left:0;right:0;bottom:-1px;height:64px;background:#f5a800;clip-path:polygon(0 100%,100% 0,100% 100%)}
body.theme-c .lhero h1{font-size:clamp(54px,7.2vw,106px);line-height:.92}
body.theme-c .lhero h1 em{display:block;font-style:normal;color:#f5a800}
body.theme-c .kicker{color:#0b3c8a;background:#f5a800;display:inline-flex;padding:7px 14px 7px 12px;clip-path:polygon(0 0,100% 0,calc(100% - 10px) 100%,0 100%)}
body.theme-c .kicker::before{display:none}
body.theme-c section.block{overflow:hidden;padding:96px 0}
body.theme-c section.block.alt::before{content:"";position:absolute;top:0;right:0;width:min(520px,42%);height:44px;background:#f5a800;clip-path:polygon(44px 0,100% 0,100% 100%,0 100%)}
body.theme-c .sec-head{padding-top:30px}
body.theme-c .sec-idx{position:absolute;left:-8px;top:-40px;font-family:var(--f-head);font-size:clamp(120px,15vw,200px);line-height:1;letter-spacing:-4px;font-weight:400;color:#ffffff;opacity:.08;margin:0;pointer-events:none}
body.theme-c h2.sec{position:relative;font-size:clamp(32px,4.4vw,58px);line-height:.98}
body.theme-c .trust{border:0}
body.theme-c .trustbar .t{border-left-color:rgba(11,60,138,.25);padding:34px 26px}
body.theme-c .trustbar .t-bg{display:block;position:absolute;right:6px;bottom:-30px;font-family:var(--f-head);font-size:130px;line-height:1;color:#0b3c8a;opacity:.1;pointer-events:none}
body.theme-c .trustbar .v{font-size:52px;line-height:1}
body.theme-c .trustbar .l{color:#0b3c8a;font-weight:700}
body.theme-c .lhead{border:0}
body.theme-c .lhead::after{content:"";position:absolute;top:0;right:0;bottom:0;width:30%;background:#f5a800;clip-path:polygon(34% 0,100% 0,100% 100%,0 100%)}
body.theme-c .lhead .bg-num{display:block;position:absolute;right:31%;bottom:-52px;font-family:var(--f-head);font-size:clamp(160px,22vw,300px);line-height:1;color:#ffffff;opacity:.08;pointer-events:none}
body.theme-c .lhead h1{font-size:clamp(44px,6.4vw,92px);line-height:.92;max-width:66%}
body.theme-c .lhead h1 em{font-style:normal;color:#f5a800}
body.theme-c .crumbs a{color:#ffffff}
body.theme-c .card{border:0;border-top:6px solid #f5a800;color:#0b3c8a}
body.theme-c .card:hover{transform:translateY(-4px);box-shadow:0 18px 34px rgba(3,20,52,.45)}
body.theme-c .card .ph{border-bottom:1px solid #e2e8f3}
body.theme-c .card-idx{display:block;position:absolute;right:10px;top:-14px;font-family:var(--f-head);font-size:110px;line-height:1;color:#0b3c8a;opacity:.07;pointer-events:none}
body.theme-c .card h3{color:#0b3c8a;font-size:36px;line-height:.95}
body.theme-c .card .type,body.theme-c dl.specs dt{color:#5b6b8c}
body.theme-c dl.specs dd{color:#0b3c8a}
body.theme-c dl.specs div{border-top-color:#e2e8f3}
body.theme-c .card .btn.ghost{color:#0b3c8a;border-color:#0b3c8a}
body.theme-c .ph-placeholder .t{color:#0b3c8a}
body.theme-c .ph-placeholder .s{color:#5b6b8c}
body.theme-c .filters button{color:#ffffff;border-color:rgba(255,255,255,.5);text-transform:uppercase;letter-spacing:1px;font-weight:800}
body.theme-c .filters button.active{background:#f5a800;border-color:#f5a800;color:#0b3c8a}
body.theme-c .tag{color:#ffffff;border:2px solid rgba(255,255,255,.55);font-weight:700}
body.theme-c .gallery .main{border:0;border-top:6px solid #f5a800}
body.theme-c .thumbs .th{border-color:rgba(255,255,255,.35);color:#c9d7f0}
body.theme-c .cat-no{color:#f5a800}
body.theme-c .card .cat-no{color:#0b3c8a}
body.theme-c .pd-model{font-size:clamp(56px,7.4vw,104px);line-height:.9}
body.theme-c .pd-type{color:#f5a800;text-transform:uppercase;letter-spacing:1.5px;font-weight:800;font-size:14px}
body.theme-c .pd-info .sec-idx{font-size:120px;top:-30px}
body.theme-c .kv{gap:8px;border:0}
body.theme-c .kv .item{background:rgba(255,255,255,.07);border:0;border-top:3px solid #f5a800;padding:12px 14px}
body.theme-c table.spec-table th,body.theme-c table.spec-table td{border:0}
body.theme-c table.spec-table thead th{background:#f5a800;color:#0b3c8a;font-weight:800}
body.theme-c table.spec-table tbody tr:nth-child(odd) th,body.theme-c table.spec-table tbody tr:nth-child(odd) td{background:#ffffff;color:#0b3c8a}
body.theme-c table.spec-table tbody tr:nth-child(even) th,body.theme-c table.spec-table tbody tr:nth-child(even) td{background:#134a9e;color:#ffffff}
body.theme-c footer.site{border-top:6px solid #f5a800}

/* ==========================================================================
   N - shared pages (OEM / Quality / Resources / Quote): neutral brand
   navy #0e2a52 header band on white, amber CTA, restrained
   ========================================================================== */
body.theme-n{--hero-bg:#0e2a52;--hero-fg:#ffffff;--hero-sub:#b8c4d6;--btn-hover:#ffb81f}
body.theme-n .hero h1::before{content:"";display:block;width:48px;height:3px;background:#f5a800;margin-bottom:24px}
body.theme-n .hero .btn.ghost{color:#ffffff;border-color:rgba(255,255,255,.5)}
body.theme-n .sec-idx{display:none}
body.theme-n h2.sec{font-size:clamp(24px,2.6vw,32px);letter-spacing:-.3px}
body.theme-n section.block.inq{background:#f1f3f6;border-top:1px solid #e3e7ed}
body.theme-n .btn.ghost:hover{background:#0e2a52;color:#ffffff}
body.theme-n form.quote{background:#ffffff;border:1px solid #e3e7ed;border-top:4px solid #f5a800;padding:36px;box-shadow:0 10px 30px rgba(14,42,82,.06)}
body.theme-n table.spec-table thead th{color:#0e2a52}

/* ==========================================================================
   responsive
   ========================================================================== */
@media(max-width:900px){
.detail{grid-template-columns:1fr;gap:36px}
.gallery{position:static}
.inq-grid{grid-template-columns:1fr}
.inq-grid .cta-row{justify-content:flex-start}
.lhero-copy{max-width:100%}
body.theme-c .lhead h1{max-width:100%}
}
@media(max-width:760px){
nav.main{display:none}
header.site .bar>.btn{margin-left:auto}
.wrap{padding:0 20px}
section.block{padding:60px 0!important}
.hero{padding:56px 0 50px}
.trustbar{grid-template-columns:repeat(2,1fr)}
.trustbar .t{padding:22px 16px}
.trustbar .t:nth-child(3){border-left:0}
.trustbar .t:nth-child(n+3){border-top:1px solid var(--line)}
body.theme-c .trustbar .t:nth-child(n+3){border-top-color:rgba(11,60,138,.25)}
.lhero{display:block;min-height:0}
.lhero-bg{position:relative;height:auto;aspect-ratio:var(--m-ratio,1/1);object-position:100% center;z-index:auto}
.lhero-shade{bottom:auto;aspect-ratio:var(--m-ratio,1/1);z-index:1;background:var(--m-shade)!important}
.lhero-in{z-index:2;margin-top:-72px;padding-top:0;padding-bottom:64px}
body.theme-a .lhero-in::after{left:20px;bottom:30px}
body.theme-c .lhero::after{height:36px}
body.theme-a .lhero h1,body.theme-c .lhero h1{font-size:clamp(46px,13vw,64px)}
body.theme-b .lhero h1{font-size:clamp(42px,11vw,58px)}
.lhead{padding-bottom:44px}
.lhead h1{margin-top:30px}
body.theme-c .lhead::after{width:22%}
body.theme-b .grid{gap:48px}
.kv .item{padding-right:10px}
.kv .item:nth-child(even){padding-left:12px}
table.spec-table th,table.spec-table td{font-size:13.5px;padding:10px}
body.theme-b table.spec-table th,body.theme-b table.spec-table td{padding:12px 0}
body.theme-n form.quote{padding:22px}
.resp-table{overflow-x:auto}
}
"""

JS = """
document.addEventListener('DOMContentLoaded',function(){
  var params=new URLSearchParams(location.search);
  var model=params.get('model');
  if(model){var f=document.getElementById('f-product');if(f&&!f.value)f.value=model;}
  document.querySelectorAll('.filters').forEach(function(bar){
    bar.addEventListener('click',function(e){
      if(e.target.tagName!=='BUTTON')return;
      bar.querySelectorAll('button').forEach(function(b){b.classList.remove('active')});
      e.target.classList.add('active');
      var cat=e.target.getAttribute('data-filter');
      document.querySelectorAll('[data-category]').forEach(function(card){
        card.style.display=(cat==='All'||card.getAttribute('data-category')===cat)?'':'none';
      });
    });
  });
});
"""

def shell(depth, title, body, wa_prefill, theme="n"):
    p = prefix(depth)
    nav = "".join(
        f'<a href="{p}{l["path"]}/index.html">{esc(l["name"])}</a>' for l in LINES)
    fonts = THEME_FONTS.get(theme, THEME_FONTS["n"])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{esc(title)} | {esc(SITE['brand'])}</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link rel="stylesheet" href="{esc('https://fonts.googleapis.com/css2?' + fonts + '&display=swap')}" />
<link rel="stylesheet" href="{p}assets/css/style.css" />
</head>
<body class="theme-{theme}">
<header class="site"><div class="bar">
<a class="logo" href="{p}index.html">{esc(SITE['brand'])}<span>.</span></a>
<nav class="main">
<a href="{p}index.html">Home</a>{nav}
<a href="{p}oem-factory/index.html">OEM/ODM &amp; Factory</a>
<a href="{p}quality/index.html">Quality &amp; Certifications</a>
<a href="{p}resources/index.html">Resources</a>
</nav>
<a class="btn amber small" href="{p}quote/index.html">Get a Quote</a>
</div></header>
{body}
<footer class="site"><div class="wrap"><div class="cols">
<div><h4>{esc(SITE['brand'])}</h4><ul><li>Manufacturer &amp; exporter</li><li>OEM / ODM programs welcome</li></ul></div>
<div><h4>Product Lines</h4><ul>{''.join(f'<li><a href="{p}{l["path"]}/index.html">{esc(l["name"])}</a></li>' for l in LINES)}</ul></div>
<div><h4>Company</h4><ul>
<li><a href="{p}oem-factory/index.html">OEM/ODM &amp; Factory</a></li>
<li><a href="{p}quality/index.html">Quality &amp; Certifications</a></li>
<li><a href="{p}resources/index.html">Resources</a></li>
<li><a href="{p}quote/index.html">Get a Quote</a></li></ul></div>
</div></div></footer>
<a class="wa-float" href="{esc(wa_link(wa_prefill))}" target="_blank" rel="noopener">WhatsApp</a>
<script src="{p}assets/js/site.js"></script>
</body>
</html>
"""

def write_page(rel, content):
    if rel == "index.html":
        raise RuntimeError("root index.html is the hand-built gateway; refusing to overwrite")
    dest = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as f:
        f.write(content)
    return len(content.encode("utf-8"))

def convert_image(src_name, dest_rel):
    src = os.path.join(IMG_SRC, src_name)
    dest = os.path.join(OUT, dest_rel)
    if not os.path.exists(src):
        if os.path.exists(dest):
            return os.path.getsize(dest)  # reuse the WebP already in the site tree
        raise FileNotFoundError(f"image source missing and no WebP in site tree: {src_name} -> {dest_rel}")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    im = Image.open(src).convert("RGB")
    im.save(dest, "WEBP", quality=82)
    return os.path.getsize(dest)

def placeholder(model, sub):
    return (f'<div class="ph-placeholder"><span class="t">{esc(model)}</span>'
            f'<span class="s">{esc(sub)}</span></div>')

def spec_lines_of(line, item):
    """Return list of (label, value) per line spec-field config or raw lines."""
    if line["spec_fields"] and item.get("specs"):
        return [(f, item["specs"][f]) for f in line["spec_fields"] if f in item["specs"]]
    out = []
    for s in item.get("spec_lines", []):
        if " " in s:
            label, _, value = s.rpartition(" ")
            # keep label only when it looks like a field name (has a letter, no digit start)
            if label and not label[0].isdigit():
                out.append((label, value))
                continue
        out.append(("Specification", s))
    return out

def card_spec_pairs(line, item):
    pairs = spec_lines_of(line, item)
    if line["card_specs"]:
        return [(k, v) for k, v in pairs if k in line["card_specs"]]
    return pairs[:3]

def card_specs_html(line, item):
    pairs = card_spec_pairs(line, item)
    if not pairs:
        return ""
    rows = "".join(f"<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>" for k, v in pairs)
    return f'<dl class="specs">{rows}</dl>'

def model_card(line, item, depth, detail_href, idx=None):
    p = prefix(depth)
    if item.get("image"):
        img = (f'<img src="{p}assets/img/{line["id"]}/{item["slug"]}.webp" '
               f'alt="{esc(item["model"])}" loading="lazy" />')
    else:
        note = "No catalogue image" if item.get("image_status") == "none" else "Catalogue image to be provided"
        img = placeholder(item["model"], note)
    typ = item.get("type")
    type_html = f'<p class="type">{esc(typ)}</p>' if typ else ""
    idx_html = f'<span class="card-idx" aria-hidden="true">{idx:02d}</span>' if idx else ""
    cls = "card" if typ else "card no-type"
    return f"""<article class="{cls}" data-category="{esc(item.get('category',''))}">
<div class="ph">{img}</div>
<div class="body"><div class="card-meta"><span class="cat-no">{esc(item.get('category',''))}</span>{idx_html}</div>
<h3>{esc(item['model'])}</h3>
{type_html}{card_specs_html(line, item)}
<div class="foot"><a class="btn ghost small" href="{detail_href}">Details</a>
<a class="btn primary small" href="{p}quote/index.html?model={esc(item['model'])}">Inquiry</a></div>
</div></article>"""

def sec_head(title, n=None):
    """Section heading with numbered label (01 / 02 ...). Each theme renders
    the number differently: amber tick (A), hairline label (B), giant
    translucent numeral (C), hidden (N)."""
    idx = f'<span class="sec-idx" aria-hidden="true">{n:02d}</span>' if n else ""
    return f'<div class="sec-head">{idx}<h2 class="sec">{emph(title)}</h2></div>'

def trust_bar():
    cells = ""
    for i, t in enumerate(SITE["trust_numbers"], 1):
        v = str(t["value"])
        # giant translucent background figure: the real value once filled in,
        # otherwise just the cell index (no invented figures)
        bg = v if any(ch.isdigit() for ch in v) else f"{i:02d}"
        cells += (f'<div class="t"><span class="t-bg" aria-hidden="true">{esc(bg)}</span>'
                  f'<div class="v">{esc(v)}</div><div class="l">{esc(t["label"])}</div></div>')
    return f'<div class="trust"><div class="wrap"><div class="trustbar">{cells}</div></div></div>'

def inquiry_band(depth, wa_prefill, n=None):
    p = prefix(depth)
    promise = SITE.get("response_promise") or ""
    promise_html = f"<p class=\"note\">{esc(promise)}</p>" if promise else ""
    return f"""<section class="block alt inq"><div class="wrap"><div class="inq-grid">
<div>{sec_head("Request a Quotation", n)}
<p class="note">Send your model, quantity and destination. Our export team will reply with pricing, MOQ and lead time.</p>
{promise_html}</div>
<div class="cta-row"><a class="btn primary" href="{p}quote/index.html">Get a Quote</a>
<a class="btn ghost" href="{esc(wa_link(wa_prefill))}" target="_blank" rel="noopener">Chat on WhatsApp</a></div>
</div></div></section>"""

def build_line(line, items, stats):
    depth = 1
    p = prefix(depth)
    theme = line.get("theme", "b")
    hero_file = THEME_HERO.get(theme)
    hero_bg = (f'<img class="lhero-bg" src="{p}assets/img/{hero_file}" alt="" '
               f'aria-hidden="true" fetchpriority="high" />') if hero_file else ""
    kicker = " · ".join(line.get("categories") or []) or SITE["brand"]
    n = 0
    featured = items[:4]
    featured_cards = "".join(
        model_card(line, it, depth, f"{it['slug']}/index.html", i)
        for i, it in enumerate(featured, 1))
    if items:
        n += 1
        main_block = f"""<section class="block alt"><div class="wrap">
{sec_head("Featured Models", n)}
<p class="note">{len(items)} models in this line. Open the full list for specifications and inquiry.</p>
<div class="grid">{featured_cards}</div>
<p class="more-row"><a class="btn primary" href="{line['list_path']}/index.html">View All {len(items)} Models</a></p>
</div></section>"""
    else:
        n += 1
        main_block = f"""<section class="block alt"><div class="wrap">
{sec_head("Catalogue in Preparation", n)}
<p class="note">Model data for this line is being prepared. Contact us for the current range, specifications and pricing.</p>
<div class="cta-row"><a class="btn primary" href="{p}quote/index.html">Get a Quote</a></div>
</div></section>"""
    pending = line.get("subcategories_pending", [])
    pending_html = ""
    if pending:
        n += 1
        chips = "".join(f'<span class="tag">{esc(c)} — catalogue in preparation</span> ' for c in pending)
        pending_html = f"""<section class="block"><div class="wrap">
{sec_head("More Categories", n)}
<p class="note">The following categories are part of this line; model data is being prepared.</p>
<p>{chips}</p></div></section>"""
    body = f"""<section class="lhero">{hero_bg}<div class="lhero-shade"></div>
<div class="wrap lhero-in"><div class="lhero-copy">
<p class="kicker">{esc(kicker)}</p>
<h1>{emph(line['name'])}</h1>
<p class="sub">{esc(line['tagline'])}</p>
<div class="cta-row"><a class="btn primary" href="{p}quote/index.html">Get a Quote</a>
<a class="btn ghost" href="{line['list_path']}/index.html">View Products</a></div>
</div></div></section>
{trust_bar()}
{main_block}
{pending_html}
{inquiry_band(depth, line['whatsapp_prefill'], n + 1)}"""
    return write_page(f"{line['path']}/index.html",
                      shell(depth, line["name"], body, line["whatsapp_prefill"], theme))

def build_list(line, items):
    depth = 2
    p = prefix(depth)
    theme = line.get("theme", "b")
    cats = line.get("categories", [])
    filters = ""
    if len(cats) > 1:
        btns = '<button class="active" data-filter="All">All</button>' + "".join(
            f'<button data-filter="{esc(c)}">{esc(c)}</button>' for c in cats)
        filters = f'<div class="filters">{btns}</div>'
    if items:
        cards = "".join(
            model_card(line, it, depth, f"../{it['slug']}/index.html", i)
            for i, it in enumerate(items, 1))
        content = f'{filters}<div class="grid">{cards}</div>'
    else:
        content = ('<p class="note">Model data for this line is being prepared. '
                   'Contact us for the current range.</p>')
    bg_num = f'<span class="bg-num" aria-hidden="true">{len(items):02d}</span>' if items else ""
    body = f"""<section class="lhead"><div class="wrap">
<p class="crumbs"><a href="{p}index.html">Home</a> / <a href="../index.html">{esc(line['name'])}</a> / {esc(line['list_name'])}</p>
<h1>{esc(line['name'])} — <em>{esc(line['list_name'])}</em></h1>
<p class="note">{len(items)} models. Specifications as listed in the catalogue.</p>
</div>{bg_num}</section>
<section class="block list"><div class="wrap">
{content}
</div></section>
{inquiry_band(depth, line['whatsapp_prefill'], 1)}"""
    return write_page(f"{line['path']}/{line['list_path']}/index.html",
                      shell(depth, f"{line['name']} {line['list_name']}", body, line["whatsapp_prefill"], theme))

def build_detail(line, item, items):
    depth = 2
    p = prefix(depth)
    theme = line.get("theme", "b")
    if item.get("image"):
        main_img = (f'<img src="{p}assets/img/{line["id"]}/{item["slug"]}.webp" '
                    f'alt="{esc(item["model"])}" />')
        cap = "Catalogue photo. Additional angles to be provided."
    else:
        note = "No catalogue image" if item.get("image_status") == "none" else "Catalogue image to be provided"
        main_img = placeholder(item["model"], note)
        cap = note + "."
    thumbs = "".join(
        f'<div class="th">{label}</div>'
        for label in ["Angle view", "Detail view", "In use", "Packaging"])
    pairs = spec_lines_of(line, item)
    kv = "".join(
        f'<div class="item"><div class="k">{esc(k)}</div><div class="v">{esc(v)}</div></div>'
        for k, v in pairs[:4])
    rows = "".join(f"<tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>" for k, v in pairs)
    idx = items.index(item)
    related = [items[(idx + k) % len(items)] for k in range(1, 5)] if len(items) > 1 else []
    related_cards = "".join(
        model_card(line, r, depth, f"../{r['slug']}/index.html", i)
        for i, r in enumerate(related, 1))
    body = f"""<section class="pd"><div class="wrap"><p class="crumbs"><a href="{p}index.html">Home</a> / <a href="../index.html">{esc(line['name'])}</a> / <a href="../{line['list_path']}/index.html">{esc(line['list_name'])}</a> / {esc(item['model'])}</p>
<div class="detail">
<div class="gallery"><div class="main">{main_img}</div>
<p class="cap">{esc(cap)}</p>
<div class="thumbs">{thumbs}</div></div>
<div class="pd-info"><span class="cat-no">{esc(item.get('category',''))}</span>
<h1 class="pd-model">{esc(item['model'])}</h1>
<p class="pd-type">{esc(item.get('type', line['name']))}</p>
<div class="kv">{kv}</div>
<div class="cta-row"><a class="btn primary" href="{p}quote/index.html?model={esc(item['model'])}">Inquiry — {esc(item['model'])}</a>
<a class="btn ghost" href="{esc(wa_link(line['whatsapp_prefill'] + ' Model: ' + item['model']))}" target="_blank" rel="noopener">WhatsApp</a></div>
{sec_head("Specifications", 1)}
<table class="spec-table"><thead><tr><th>Parameter</th><th>{esc(item['model'])}</th></tr></thead><tbody>{rows}</tbody></table>
{sec_head("Downloads", 2)}
<p class="note">Specification sheet for {esc(item['model'])}: to be provided. Full catalogue available in Resources.</p>
</div></div></div></section>
<section class="block alt"><div class="wrap">
{sec_head("Related Models", 3)}
<div class="grid">{related_cards}</div>
</div></section>
{inquiry_band(depth, line['whatsapp_prefill'], 4)}"""
    return write_page(f"{line['path']}/{item['slug']}/index.html",
                      shell(depth, item["model"], body, line["whatsapp_prefill"], theme))

def cert_table():
    rows = "".join(
        f"<tr><td>{c}</td><td>—</td><td>—</td><td>—</td></tr>"
        for c in ["Certificate 1", "Certificate 2", "Certificate 3"])
    return f"""<div class="resp-table"><table class="spec-table">
<thead><tr><th>Certificate</th><th>Number</th><th>Issuing body</th><th>Valid until</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<p class="note">Certificate details to be provided. Copies available on request with your inquiry.</p>"""

def page_hero(title, sub, cta_html=""):
    return f"""<section class="hero"><div class="wrap">
<h1>{esc(title)}</h1>
<p class="sub">{esc(sub)}</p>
{cta_html}
</div></section>"""

def build_oem():
    depth = 1
    body = f"""{page_hero("OEM/ODM & Factory",
        "Factory-direct manufacturing with OEM and private-label programs across all product lines.",
        '<div class="cta-row"><a class="btn primary" href="../quote/index.html">Get a Quote</a></div>')}
{trust_bar()}
<section class="block"><div class="wrap">
{sec_head("Production", 1)}
<p class="note">Production lines, capacity and lead-time information to be provided.</p>
<div class="kv">
<div class="item"><div class="k">Production lines</div><div class="v">—</div></div>
<div class="item"><div class="k">Monthly capacity</div><div class="v">—</div></div>
<div class="item"><div class="k">Standard lead time</div><div class="v">—</div></div>
<div class="item"><div class="k">MOQ</div><div class="v">By model — ask us</div></div>
</div></div></section>
<section class="block alt"><div class="wrap">
{sec_head("Quality Control", 2)}
<p class="note">Quality-control process and inspection information to be provided.</p>
</div></section>
<section class="block"><div class="wrap">
{sec_head("Certifications", 3)}
{cert_table()}
</div></section>
{inquiry_band(depth, 'Hello, I am interested in OEM/ODM cooperation.', 4)}"""
    return write_page("oem-factory/index.html",
                      shell(depth, "OEM/ODM & Factory", body,
                            "Hello, I am interested in OEM/ODM cooperation.", "n"))

def build_quality():
    depth = 1
    body = f"""{page_hero("Quality & Certifications",
        "Certification and quality information for buyers and compliance teams.")}
<section class="block"><div class="wrap">
{sec_head("Certificates", 1)}
{cert_table()}
<div style="height:28px"></div>
{sec_head("Quality Process", 2)}
<p class="note">Inspection process, testing and quality documentation to be provided.</p>
</div></section>
{inquiry_band(depth, 'Hello, please send your certification information.', 3)}"""
    return write_page("quality/index.html",
                      shell(depth, "Quality & Certifications", body,
                            "Hello, please send your certification information.", "n"))

def build_resources(stats):
    depth = 1
    rows = ""
    for line in LINES:
        count = stats[line["id"]]
        status = f"{count} models" if count else "In preparation"
        rows += f"""<tr><td>{esc(line['name'])} catalogue</td><td>{status}</td>
<td>Request by email / WhatsApp</td>
<td><a class="btn ghost small" href="../quote/index.html">Request</a></td></tr>"""
    body = f"""{page_hero("Resources", "Product catalogues and specification sheets.")}
<section class="block"><div class="wrap">
{sec_head("Catalogues", 1)}
<p class="note">Full catalogues are sent on request. Leave your email or WhatsApp in the quote form and tell us which line you need.</p>
<div class="resp-table"><table class="spec-table">
<thead><tr><th>Document</th><th>Coverage</th><th>Access</th><th></th></tr></thead>
<tbody>{rows}</tbody></table></div>
<div style="height:28px"></div>
{sec_head("Specification Sheets", 2)}
<p class="note">Per-model specification sheets are being prepared and will be listed here for open download.</p>
</div></section>
{inquiry_band(depth, 'Hello, please send your product catalogue.', 3)}"""
    return write_page("resources/index.html",
                      shell(depth, "Resources", body,
                            "Hello, please send your product catalogue.", "n"))

def build_quote():
    depth = 1
    options = "".join(f'<option>{esc(l["name"])}</option>' for l in LINES)
    body = f"""{page_hero("Get a Quote",
        "Tell us the model, quantity and destination. We reply with pricing, MOQ and lead time.")}
<section class="block alt"><div class="wrap">
<form class="quote" method="post" action="{esc(SITE.get('form_endpoint',''))}">
<label>Your name<input name="name" required autocomplete="name" /></label>
<label>Company<input name="company" autocomplete="organization" /></label>
<label>Email or WhatsApp<input name="contact" required autocomplete="email" /></label>
<label>Product line<select name="line">{options}</select></label>
<label>Model<input id="f-product" name="model" placeholder="e.g. JY-114" /></label>
<label>Quantity<input name="quantity" placeholder="e.g. 500 pcs / 1 x 40HQ" /></label>
<label>Message<textarea name="message" rows="4" placeholder="Destination port, packaging, private label requirements..."></textarea></label>
<label>Attachment<input type="file" name="attachment" /></label>
<button class="btn primary" type="submit">Send Inquiry</button>
</form>
<p class="note" style="margin-top:18px">Prefer chat? Use the WhatsApp button on this page.</p>
</div></section>"""
    return write_page("quote/index.html",
                      shell(depth, "Get a Quote", body, "Hello, I would like a quotation.", "n"))

def count_html(root):
    total = 0
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if not d.startswith(".")]
        total += sum(1 for f in fn if f.endswith(".html"))
    return total

def main():
    os.makedirs(os.path.join(OUT, "assets/css"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "assets/js"), exist_ok=True)
    with open(os.path.join(OUT, "assets/css/style.css"), "w", encoding="utf-8") as f:
        f.write(CSS)
    with open(os.path.join(OUT, "assets/js/site.js"), "w", encoding="utf-8") as f:
        f.write(JS)
    for hero in sorted(set(THEME_HERO.values())):
        if not os.path.exists(os.path.join(OUT, "assets/img", hero)):
            raise FileNotFoundError(f"landing hero missing: assets/img/{hero}")
    data = {line["id"]: load_data(line) for line in LINES}
    stats = {lid: len(items) for lid, items in data.items()}
    # images -> webp (or reuse the WebP already in assets/img/)
    img_count, img_bytes = 0, 0
    for line in LINES:
        if line.get("hero_image"):
            img_bytes += convert_image(line["hero_image"], f"assets/img/{line['id']}/hero.webp")
            img_count += 1
        for item in data[line["id"]]:
            if item.get("image"):
                img_bytes += convert_image(item["image"],
                                           f"assets/img/{line['id']}/{item['slug']}.webp")
                img_count += 1
    pages = []
    # NOTE: root index.html (homepage gateway) is hand-built and never generated.
    for line in LINES:
        items = data[line["id"]]
        pages.append((f"{line['path']}/index.html", build_line(line, items, stats)))
        pages.append((f"{line['path']}/{line['list_path']}/index.html", build_list(line, items)))
        for item in items:
            pages.append((f"{line['path']}/{item['slug']}/index.html",
                          build_detail(line, item, items)))
    pages.append(("oem-factory/index.html", build_oem()))
    pages.append(("quality/index.html", build_quality()))
    pages.append(("resources/index.html", build_resources(stats)))
    pages.append(("quote/index.html", build_quote()))
    gateway = os.path.exists(os.path.join(OUT, "index.html"))
    print(f"generated inner pages: {len(pages)}  images: {img_count} ({img_bytes} bytes webp)")
    print(f"site pages: {len(pages) + (1 if gateway else 0)} "
          f"(inner pages + root gateway index.html {'preserved' if gateway else 'MISSING'})")
    print(f"total HTML files in workdir (incl. poc/): {count_html(OUT)}")
    for rel, size in pages:
        print(f"  {rel} {size}")

if __name__ == "__main__":
    main()
