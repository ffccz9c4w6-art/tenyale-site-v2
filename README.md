# Tenyale New Site (template system)

One skeleton, one config per product line. Built per 《Tenyale新站建站任务书-V1》.

## Structure
- `src/config.json` — site config (WhatsApp number, form endpoint, trust numbers)
  + one entry per product line (name, tagline, spec fields, categories,
  WhatsApp prefill, catalogue).
- `src/data/<line>.json` — product data per line (model, slug, category,
  image filename, specs). Specs must come from verified catalogue material.
- `src/build.py` — generator. Emits the static site into `dist/`.
- Site root = contents of `dist/` (copied here for GitHub Pages).

## Add a new product line
1. Add a line entry to `src/config.json` (copy an existing line, change fields).
2. Add `src/data/<line>.json` with the model data; put product images where
   `IMG_SRC` in build.py points (or extend image handling).
3. Run `python3 src/build.py`, copy `dist/` contents to repo root, push.
4. Verify every page returns 200; have Liz check specs against the catalogue.

## Placeholders to replace before launch
- WhatsApp number, form endpoint, trust numbers (config.json, marked PLACEHOLDER).
- English marketing copy (hero, line taglines, factory/quality text).
- Certificate data, catalogue PDFs, per-model spec sheets.
- TV/Ergo/Locks product images; BBQ catalogue crops are ~330px and listed for reshoot.
