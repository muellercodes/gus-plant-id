# Field Guide

A field guide of the plants and fungi in your photos — what each one is, whether it's
edible, and which parts are useful. Photos go in, identified entries come out, the
site updates itself.

Open `index.html` locally, or visit the published site once it's deployed.

---

## The loop

```
son drops photos in a shared folder
        ↓  (watcher, every 15 min)
    ingest  →  identify (Claude API)  →  publish  →  git push
        ↓
    GitHub Pages rebuilds — live in about a minute
```

Nobody is in the loop. Add photos, wait, refresh.

## One-time setup

**1. API key** — get one at [console.anthropic.com](https://console.anthropic.com/settings/keys), then:

```bash
echo 'ANTHROPIC_API_KEY=sk-ant-...' > .env
```

`.env` is gitignored. The watcher reads it automatically.

**2. Publish the repo:**

```bash
gh repo create gus-plant-id --public --source=. --remote=origin --push
```

Then turn on Pages — Settings → Pages → Source: **GitHub Actions**. The included
workflow deploys on every push.

**3. Start the watcher**, pointed at whatever folder your son uploads to:

```bash
./scripts/install-watcher.sh ~/Dropbox/plant-photos
```

That's it. It checks every 15 minutes, does nothing when there's nothing new.

```bash
tail -f logs/autopilot.log                                  # watch it work
launchctl unload ~/Library/LaunchAgents/com.mueller.plantguide.plist   # stop it
```

## Doing it by hand

```bash
./scripts/autopilot.sh ~/Dropbox/plant-photos   # the whole loop, once
```

Or step by step:

```bash
python3 scripts/plantdb.py ingest ~/some/folder   # copy in, thumbnail, read EXIF
.venv/bin/python scripts/identify.py --limit 5    # identify (try a few first)
python3 scripts/plantdb.py publish                # build public/ with GPS scrubbed
```

Other commands: `todo` (what's unidentified), `species` (list ids), `build` (regenerate app data).

## What's where

| Path | What it is |
|---|---|
| `index.html` | The whole app — search, filters, species cards, detail sheets |
| `photos/` | Full-size originals. **Gitignored — never published.** |
| `thumbs/` | Web-sized copies; these are what the site serves |
| `data/species.json` | The knowledge base: edibility, usable parts, ID marks, cautions, lookalikes |
| `data/observations.json` | One record per photo: species, confidence, note, date, GPS |
| `scripts/identify.py` | Sends photos to Claude, writes entries back |
| `scripts/autopilot.sh` | ingest → identify → publish → push |
| `public/` | Generated deploy folder. Gitignored; CI rebuilds it. |

Species and observations are separate on purpose: ten goldenrod photos point at one
goldenrod entry, so the write-up exists once.

## Cost

Roughly **2–3 cents per photo** on Claude Opus 5 — about $2.50 for a hundred photos.
To spend less, drop the effort or the model:

```bash
.venv/bin/python scripts/identify.py --effort low
.venv/bin/python scripts/identify.py --model claude-sonnet-5   # ~4x cheaper
```

## Privacy

Phone photos carry GPS accurate to about 10 meters, and yours cluster on the places
your family walks. Since the repo and site are public, three things are enforced:

- **Thumbnails are stripped of EXIF** when they're generated. `sips` copies metadata
  through when it resizes, so a resized photo still knows exactly where it was shot —
  the EXIF/XMP segments are removed explicitly after each resize.
- **Committed coordinates are rounded to two decimals (~1 km)** at ingest, not just at
  publish time. What's in git is what's blurred.
- **Full-resolution originals are gitignored** and never leave your machine. Precise
  coordinates are kept locally in `data/locations-private.json` (also gitignored), and
  in the originals' own EXIF, so nothing is actually lost.

Two commands back this up:

```bash
python3 scripts/plantdb.py verify   # fails if anything tracked has EXIF or precise GPS
python3 scripts/plantdb.py scrub    # fixes it — idempotent, safe to re-run
```

`verify` runs automatically in CI before every deploy and in the watcher before every
push, so a regression fails the build instead of shipping.

## Safety

Everything in this guide is identified by AI from a photograph. Nothing is verified
in hand, and the edibility verdicts are machine-generated. The site says so at the top
of every page.

The identifier is instructed to refuse rather than guess when a photo doesn't show
enough, and it will **never** mark a mushroom edible from a photo — fungi come back as
"unknown" or "toxic" only. That's a floor, not a guarantee.

Before eating anything: confirm with a regional guide keyed to New England, check
several distinguishing features rather than overall impression, and rule out the
lookalikes each entry lists. For anything in the carrot family, and for every mushroom,
get a positive in-hand ID from an experienced local forager — that's where the fatal
mistakes live.

Two worth knowing from the first batch:

- **Poison ivy** was confirmed at the sunny field edge (`8D2A5EC5…`, ~22:49)
- **Queen Anne's lace** is genuinely edible and shares a family with poison hemlock and
  water hemlock. The hairy-stem test is not optional.
