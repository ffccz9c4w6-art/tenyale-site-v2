#!/usr/bin/env python3
"""Tenyale template-system static site generator.

One skeleton (home / line landing / list / detail / quote / trust / downloads),
one config per product line (src/config.json) + one data file per line
(src/data/<line>.json). Adding a line = add config entry + data file + rerun.
Output: dist/ (deploy root). Images are converted to WebP and lazy-loaded.
"""
import json, os, shutil, html
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
DIST = os.path.join(ROOT, "dist")
IMG_SRC = os.path.expanduser("~/workspace/ace-033")
CFG = json.load(open(os.path.join(SRC, "config.json"), encoding="utf-8"))
SITE = CFG["site"]
LINES = CFG["lines"]

def esc(s):
    return html.escape(str(s), quote=True)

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
:root{--ink:#1e293b;--muted:#64748b;--blue:#1d4ed8;--blue-d:#1e3a8a;--amber:#f59e0b;--bg:#ffffff;--bg2:#f1f5f9;--line:#e2e8f0;--radius:12px}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;color:var(--ink);background:var(--bg);line-height:1.55}
img{max-width:100%;display:block}
a{color:var(--blue);text-decoration:none}
.wrap{max-width:1180px;margin:0 auto;padding:0 18px}
header.site{position:sticky;top:0;z-index:50;background:#fff;border-bottom:1px solid var(--line)}
header.site .bar{display:flex;align-items:center;gap:18px;padding:12px 18px;max-width:1180px;margin:0 auto}
.logo{font-weight:800;font-size:22px;letter-spacing:2px;color:var(--blue-d)}
.logo span{color:var(--amber)}
nav.main{display:flex;gap:16px;flex-wrap:wrap;margin-left:auto}
nav.main a{color:var(--ink);font-size:15px;font-weight:600}
nav.main a:hover{color:var(--blue)}
.btn{display:inline-block;padding:11px 22px;border-radius:8px;font-weight:700;font-size:15px;border:2px solid var(--blue);cursor:pointer}
.btn.primary{background:var(--blue);color:#fff}
.btn.primary:hover{background:var(--blue-d)}
.btn.ghost{background:#fff;color:var(--blue)}
.btn.amber{background:var(--amber);border-color:var(--amber);color:#1e293b}
.btn.small{padding:7px 14px;font-size:14px}
.hero{background:var(--bg2);padding:56px 0 44px}
.hero h1{font-size:34px;line-height:1.2;color:var(--blue-d);max-width:760px}
.hero p.sub{margin:14px 0 24px;color:var(--muted);font-size:17px;max-width:680px}
.cta-row{display:flex;gap:12px;flex-wrap:wrap}
.trustbar{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;padding:26px 0}
.trustbar .t{background:#fff;border:1px solid var(--line);border-radius:var(--radius);padding:16px;text-align:center}
.trustbar .v{font-size:26px;font-weight:800;color:var(--blue-d)}
.trustbar .l{font-size:13px;color:var(--muted)}
section.block{padding:40px 0}
section.block.alt{background:var(--bg2)}
h2.sec{font-size:25px;color:var(--blue-d);margin-bottom:8px}
p.note{color:var(--muted);margin-bottom:20px;max-width:760px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:16px}
.card{background:#fff;border:1px solid var(--line);border-radius:var(--radius);overflow:hidden;display:flex;flex-direction:column}
.card .ph{aspect-ratio:4/3;background:#fff;display:flex;align-items:center;justify-content:center;border-bottom:1px solid var(--line)}
.card .ph img{width:100%;height:100%;object-fit:contain;padding:10px}
.ph-placeholder{text-align:center;color:var(--muted);padding:18px}
.ph-placeholder .t{display:block;font-weight:800;font-size:19px;color:var(--ink)}
.ph-placeholder .s{display:block;font-size:13px;margin-top:4px}
.card .body{padding:14px 16px 16px;display:flex;flex-direction:column;gap:6px;flex:1}
.cat-no{font-size:11px;font-weight:700;letter-spacing:1px;color:var(--amber);text-transform:uppercase}
.card h3{font-size:18px}
.spec{font-size:13.5px;color:var(--muted)}
.card .foot{margin-top:auto;padding-top:8px;display:flex;gap:8px}
.tag{display:inline-block;font-size:12px;color:var(--muted);border:1px solid var(--line);border-radius:20px;padding:2px 10px}
.filters{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:18px}
.filters button{padding:7px 16px;border-radius:20px;border:1px solid var(--line);background:#fff;font-weight:600;cursor:pointer;font-size:14px}
.filters button.active{background:var(--blue);color:#fff;border-color:var(--blue)}
.crumbs{font-size:13.5px;color:var(--muted);padding:16px 0 0}
.detail{display:grid;grid-template-columns:1fr 1fr;gap:32px;padding:24px 0 8px}
.gallery .main{border:1px solid var(--line);border-radius:var(--radius);aspect-ratio:1/1;display:flex;align-items:center;justify-content:center;background:#fff}
.gallery .main img{width:100%;height:100%;object-fit:contain;padding:16px}
.thumbs{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-top:10px}
.thumbs .th{border:1px dashed var(--line);border-radius:8px;aspect-ratio:1/1;display:flex;align-items:center;justify-content:center;color:var(--muted);font-size:12px;text-align:center;padding:6px}
table.spec-table{width:100%;border-collapse:collapse;margin:14px 0}
table.spec-table th,table.spec-table td{border:1px solid var(--line);padding:9px 12px;text-align:left;font-size:14.5px}
table.spec-table th{background:var(--bg2);width:42%;font-weight:600}
.kv{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:14px 0}
.kv .item{background:var(--bg2);border-radius:8px;padding:10px 12px}
.kv .k{font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.5px}
.kv .v{font-weight:700}
form.quote{display:grid;gap:14px;max-width:640px}
form.quote label{font-weight:600;font-size:14.5px;display:grid;gap:6px}
form.quote input,form.quote textarea,form.quote select{padding:11px 12px;border:1px solid var(--line);border-radius:8px;font-size:15px;font-family:inherit;width:100%}
footer.site{background:var(--blue-d);color:#dbeafe;padding:36px 0;margin-top:20px}
footer.site a{color:#fff}
footer.site .cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:24px}
footer.site h4{color:#fff;margin-bottom:10px}
footer.site li{list-style:none;margin:5px 0;font-size:14.5px}
.wa-float{position:fixed;right:18px;bottom:18px;z-index:60;background:#25d366;color:#fff;font-weight:800;border-radius:30px;padding:13px 20px;box-shadow:0 6px 18px rgba(0,0,0,.22);font-size:15px}
.line-hero{display:grid;grid-template-columns:1.2fr .8fr;gap:28px;align-items:center}
.line-hero .imgbox{border:1px solid var(--line);border-radius:var(--radius);background:#fff;aspect-ratio:4/3;display:flex;align-items:center;justify-content:center;overflow:hidden}
.line-hero .imgbox img{width:100%;height:100%;object-fit:contain;padding:14px}
@media(max-width:760px){.hero h1{font-size:27px}.trustbar{grid-template-columns:repeat(2,1fr)}.detail{grid-template-columns:1fr}.line-hero{grid-template-columns:1fr}nav.main{display:none}}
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

def shell(depth, title, body, wa_prefill):
    p = prefix(depth)
    nav = "".join(
        f'<a href="{p}{l["path"]}/index.html">{esc(l["name"])}</a>' for l in LINES)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{esc(title)} | {esc(SITE['brand'])}</title>
<link rel="stylesheet" href="{p}assets/css/style.css" />
</head>
<body>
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
    dest = os.path.join(DIST, rel)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as f:
        f.write(content)
    return len(content.encode("utf-8"))

def convert_image(src_name, dest_rel):
    src = os.path.join(IMG_SRC, src_name)
    dest = os.path.join(DIST, dest_rel)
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

def card_specs_text(line, item):
    pairs = spec_lines_of(line, item)
    if line["card_specs"]:
        pairs = [(k, v) for k, v in pairs if k in line["card_specs"]]
    else:
        pairs = pairs[:3]
    return "<br />".join(f"{esc(k)}: {esc(v)}" for k, v in pairs)

def model_card(line, item, depth, detail_href):
    p = prefix(depth)
    if item.get("image"):
        img = (f'<img src="{p}assets/img/{line["id"]}/{item["slug"]}.webp" '
               f'alt="{esc(item["model"])}" loading="lazy" />')
    else:
        note = "No catalogue image" if item.get("image_status") == "none" else "Catalogue image to be provided"
        img = placeholder(item["model"], note)
    return f"""<article class="card" data-category="{esc(item.get('category',''))}">
<div class="ph">{img}</div>
<div class="body"><span class="cat-no">{esc(item.get('category',''))}</span>
<h3>{esc(item['model'])}</h3>
<p class="spec">{card_specs_text(line, item)}</p>
<div class="foot"><a class="btn ghost small" href="{detail_href}">Details</a>
<a class="btn primary small" href="{p}quote/index.html?model={esc(item['model'])}">Inquiry</a></div>
</div></article>"""

def trust_bar():
    cells = "".join(
        f'<div class="t"><div class="v">{esc(t["value"])}</div><div class="l">{esc(t["label"])}</div></div>'
        for t in SITE["trust_numbers"])
    return f'<div class="wrap"><div class="trustbar">{cells}</div></div>'

def inquiry_band(depth, wa_prefill):
    p = prefix(depth)
    promise = SITE.get("response_promise") or ""
    promise_html = f"<p class=\"note\">{esc(promise)}</p>" if promise else ""
    return f"""<section class="block alt"><div class="wrap">
<h2 class="sec">Request a Quotation</h2>
<p class="note">Send your model, quantity and destination. Our export team will reply with pricing, MOQ and lead time.</p>
{promise_html}
<div class="cta-row"><a class="btn primary" href="{p}quote/index.html">Get a Quote</a>
<a class="btn ghost" href="{esc(wa_link(wa_prefill))}" target="_blank" rel="noopener">Chat on WhatsApp</a></div>
</div></section>"""

def build_home(stats):
    line_cards = ""
    for line in LINES:
        count = stats[line["id"]]
        sub = f"{count} models" if count else "Catalogue in preparation"
        if line.get("hero_image"):
            img = f'<img src="assets/img/{line["id"]}/hero.webp" alt="{esc(line["name"])}" loading="lazy" />'
        else:
            img = placeholder(line["name"], sub)
        line_cards += f"""<article class="card"><div class="ph">{img}</div>
<div class="body"><span class="cat-no">Product Line</span><h3>{esc(line['name'])}</h3>
<p class="spec">{esc(line['tagline'])}</p>
<div class="foot"><a class="btn primary small" href="{line['path']}/index.html">View Products</a></div>
</div></article>"""
    body = f"""<section class="hero"><div class="wrap">
<h1>Manufacturing partner for BBQ &amp; outdoor, TV mounts, ergonomic products and locks.</h1>
<p class="sub">Factory-direct supply for importers, distributors and private-label programs. Send us a model and quantity to get pricing, MOQ and lead time.</p>
<div class="cta-row"><a class="btn primary" href="quote/index.html">Get a Quote</a>
<a class="btn ghost" href="#lines">View Products</a></div>
</div></section>
{trust_bar()}
<section class="block" id="lines"><div class="wrap">
<h2 class="sec">Product Lines</h2>
<p class="note">Four product lines, one factory partner. Each line has its own catalogue, specifications and inquiry channel.</p>
<div class="grid">{line_cards}</div>
</div></section>
<section class="block alt"><div class="wrap">
<h2 class="sec">Factory &amp; OEM/ODM</h2>
<p class="note">Production, quality control and certification information is collected on our factory page. OEM and private-label programs are welcome across all product lines.</p>
<div class="cta-row"><a class="btn primary" href="oem-factory/index.html">OEM/ODM &amp; Factory</a>
<a class="btn ghost" href="resources/index.html">Download Catalogues</a></div>
</div></section>
{inquiry_band(0, 'Hello, I would like a quotation.')}"""
    return write_page("index.html", shell(0, "Home", body, "Hello, I would like a quotation."))

def build_line(line, items, stats):
    depth = 1
    p = prefix(depth)
    if line.get("hero_image"):
        hero_img = f'<img src="{p}assets/img/{line["id"]}/hero.webp" alt="{esc(line["name"])}" />'
    else:
        hero_img = placeholder(line["name"], "Product image to be provided")
    featured = items[:4]
    featured_cards = "".join(
        model_card(line, it, depth, f"{it['slug']}/index.html") for it in featured)
    pending = line.get("subcategories_pending", [])
    pending_html = ""
    if pending:
        chips = "".join(f'<span class="tag">{esc(c)} — catalogue in preparation</span> ' for c in pending)
        pending_html = f"""<section class="block"><div class="wrap">
<h2 class="sec">More Categories</h2>
<p class="note">The following categories are part of this line; model data is being prepared.</p>
<p>{chips}</p></div></section>"""
    if items:
        main_block = f"""<section class="block alt"><div class="wrap">
<h2 class="sec">Featured Models</h2>
<p class="note">{len(items)} models in this line. Open the full list for specifications and inquiry.</p>
<div class="grid">{featured_cards}</div>
<p style="margin-top:18px"><a class="btn primary" href="{line['list_path']}/index.html">View All {len(items)} Models</a></p>
</div></section>"""
    else:
        main_block = f"""<section class="block alt"><div class="wrap">
<h2 class="sec">Catalogue in Preparation</h2>
<p class="note">Model data for this line is being prepared. Contact us for the current range, specifications and pricing.</p>
<div class="cta-row"><a class="btn primary" href="{p}quote/index.html">Get a Quote</a></div>
</div></section>"""
    body = f"""<section class="hero"><div class="wrap"><div class="line-hero">
<div><h1>{esc(line['name'])}</h1>
<p class="sub">{esc(line['tagline'])}</p>
<div class="cta-row"><a class="btn primary" href="{p}quote/index.html">Get a Quote</a>
<a class="btn ghost" href="{line['list_path']}/index.html">View Products</a></div></div>
<div class="imgbox">{hero_img}</div>
</div></div></section>
{trust_bar()}
{main_block}
{pending_html}
{inquiry_band(depth, line['whatsapp_prefill'])}"""
    return write_page(f"{line['path']}/index.html",
                      shell(depth, line["name"], body, line["whatsapp_prefill"]))

def build_list(line, items):
    depth = 2
    p = prefix(depth)
    cats = line.get("categories", [])
    filters = ""
    if len(cats) > 1:
        btns = '<button class="active" data-filter="All">All</button>' + "".join(
            f'<button data-filter="{esc(c)}">{esc(c)}</button>' for c in cats)
        filters = f'<div class="filters">{btns}</div>'
    if items:
        cards = "".join(
            model_card(line, it, depth, f"../{it['slug']}/index.html") for it in items)
        content = f'{filters}<div class="grid">{cards}</div>'
    else:
        content = ('<p class="note">Model data for this line is being prepared. '
                   'Contact us for the current range.</p>')
    body = f"""<div class="wrap"><p class="crumbs"><a href="{p}index.html">Home</a> / <a href="../index.html">{esc(line['name'])}</a> / {esc(line['list_name'])}</p></div>
<section class="block"><div class="wrap">
<h2 class="sec">{esc(line['name'])} — {esc(line['list_name'])}</h2>
<p class="note">{len(items)} models. Specifications as listed in the catalogue.</p>
{content}
</div></section>
{inquiry_band(depth, line['whatsapp_prefill'])}"""
    return write_page(f"{line['path']}/{line['list_path']}/index.html",
                      shell(depth, f"{line['name']} {line['list_name']}", body, line["whatsapp_prefill"]))

def build_detail(line, item, items):
    depth = 2
    p = prefix(depth)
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
        model_card(line, r, depth, f"../{r['slug']}/index.html") for r in related)
    body = f"""<div class="wrap"><p class="crumbs"><a href="{p}index.html">Home</a> / <a href="../index.html">{esc(line['name'])}</a> / <a href="../{line['list_path']}/index.html">{esc(line['list_name'])}</a> / {esc(item['model'])}</p>
<div class="detail">
<div class="gallery"><div class="main">{main_img}</div>
<p class="spec" style="margin-top:8px">{esc(cap)}</p>
<div class="thumbs">{thumbs}</div></div>
<div><span class="cat-no">{esc(item.get('category',''))}</span>
<h1 style="font-size:30px;color:var(--blue-d)">{esc(item['model'])}</h1>
<p class="note">{esc(item.get('type', line['name']))}</p>
<div class="kv">{kv}</div>
<div class="cta-row"><a class="btn primary" href="{p}quote/index.html?model={esc(item['model'])}">Inquiry — {esc(item['model'])}</a>
<a class="btn ghost" href="{esc(wa_link(line['whatsapp_prefill'] + ' Model: ' + item['model']))}" target="_blank" rel="noopener">WhatsApp</a></div>
<h2 class="sec" style="margin-top:26px">Specifications</h2>
<table class="spec-table">{rows}</table>
<h2 class="sec" style="margin-top:22px">Downloads</h2>
<p class="note">Specification sheet for {esc(item['model'])}: to be provided. Full catalogue available in Resources.</p>
</div></div></div>
<section class="block alt"><div class="wrap">
<h2 class="sec">Related Models</h2>
<div class="grid">{related_cards}</div>
</div></section>
{inquiry_band(depth, line['whatsapp_prefill'])}"""
    return write_page(f"{line['path']}/{item['slug']}/index.html",
                      shell(depth, item["model"], body, line["whatsapp_prefill"]))

def cert_table():
    rows = "".join(
        f"<tr><td>{c}</td><td>—</td><td>—</td><td>—</td></tr>"
        for c in ["Certificate 1", "Certificate 2", "Certificate 3"])
    return f"""<table class="spec-table">
<tr><th>Certificate</th><th>Number</th><th>Issuing body</th><th>Valid until</th></tr>
{rows}</table>
<p class="note">Certificate details to be provided. Copies available on request with your inquiry.</p>"""

def build_oem():
    depth = 1
    body = f"""<section class="hero"><div class="wrap">
<h1>OEM/ODM &amp; Factory</h1>
<p class="sub">Factory-direct manufacturing with OEM and private-label programs across all product lines.</p>
<div class="cta-row"><a class="btn primary" href="../quote/index.html">Get a Quote</a></div>
</div></section>
{trust_bar()}
<section class="block"><div class="wrap">
<h2 class="sec">Production</h2>
<p class="note">Production lines, capacity and lead-time information to be provided.</p>
<div class="kv">
<div class="item"><div class="k">Production lines</div><div class="v">—</div></div>
<div class="item"><div class="k">Monthly capacity</div><div class="v">—</div></div>
<div class="item"><div class="k">Standard lead time</div><div class="v">—</div></div>
<div class="item"><div class="k">MOQ</div><div class="v">By model — ask us</div></div>
</div></div></section>
<section class="block alt"><div class="wrap">
<h2 class="sec">Quality Control</h2>
<p class="note">Quality-control process and inspection information to be provided.</p>
</div></section>
<section class="block"><div class="wrap">
<h2 class="sec">Certifications</h2>
{cert_table()}
</div></section>
{inquiry_band(depth, 'Hello, I am interested in OEM/ODM cooperation.')}"""
    return write_page("oem-factory/index.html",
                      shell(depth, "OEM/ODM & Factory", body,
                            "Hello, I am interested in OEM/ODM cooperation."))

def build_quality():
    depth = 1
    body = f"""<section class="hero"><div class="wrap">
<h1>Quality &amp; Certifications</h1>
<p class="sub">Certification and quality information for buyers and compliance teams.</p>
</div></section>
<section class="block"><div class="wrap">
<h2 class="sec">Certificates</h2>
{cert_table()}
<h2 class="sec" style="margin-top:24px">Quality Process</h2>
<p class="note">Inspection process, testing and quality documentation to be provided.</p>
</div></section>
{inquiry_band(depth, 'Hello, please send your certification information.')}"""
    return write_page("quality/index.html",
                      shell(depth, "Quality & Certifications", body,
                            "Hello, please send your certification information."))

def build_resources(stats):
    depth = 1
    rows = ""
    for line in LINES:
        count = stats[line["id"]]
        status = f"{count} models" if count else "In preparation"
        rows += f"""<tr><td>{esc(line['name'])} catalogue</td><td>{status}</td>
<td>Request by email / WhatsApp</td>
<td><a class="btn ghost small" href="../quote/index.html">Request</a></td></tr>"""
    body = f"""<section class="hero"><div class="wrap">
<h1>Resources</h1>
<p class="sub">Product catalogues and specification sheets.</p>
</div></section>
<section class="block"><div class="wrap">
<h2 class="sec">Catalogues</h2>
<p class="note">Full catalogues are sent on request. Leave your email or WhatsApp in the quote form and tell us which line you need.</p>
<table class="spec-table">
<tr><th>Document</th><th>Coverage</th><th>Access</th><th></th></tr>
{rows}</table>
<h2 class="sec" style="margin-top:24px">Specification Sheets</h2>
<p class="note">Per-model specification sheets are being prepared and will be listed here for open download.</p>
</div></section>
{inquiry_band(depth, 'Hello, please send your product catalogue.')}"""
    return write_page("resources/index.html",
                      shell(depth, "Resources", body,
                            "Hello, please send your product catalogue."))

def build_quote():
    depth = 1
    options = "".join(f'<option>{esc(l["name"])}</option>' for l in LINES)
    body = f"""<section class="hero"><div class="wrap">
<h1>Get a Quote</h1>
<p class="sub">Tell us the model, quantity and destination. We reply with pricing, MOQ and lead time.</p>
</div></section>
<section class="block"><div class="wrap">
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
<p class="note" style="margin-top:14px">Prefer chat? Use the WhatsApp button on this page.</p>
</div></section>"""
    return write_page("quote/index.html",
                      shell(depth, "Get a Quote", body, "Hello, I would like a quotation."))

def main():
    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    os.makedirs(os.path.join(DIST, "assets/css"), exist_ok=True)
    os.makedirs(os.path.join(DIST, "assets/js"), exist_ok=True)
    open(os.path.join(DIST, "assets/css/style.css"), "w").write(CSS)
    open(os.path.join(DIST, "assets/js/site.js"), "w").write(JS)
    data = {line["id"]: load_data(line) for line in LINES}
    stats = {lid: len(items) for lid, items in data.items()}
    # images -> webp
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
    pages.append(("index.html", build_home(stats)))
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
    print(f"pages: {len(pages)}  images: {img_count} ({img_bytes} bytes webp)")
    for rel, size in pages:
        print(f"  {rel} {size}")

if __name__ == "__main__":
    main()
