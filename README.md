# Field Guide

A self-updating field guide to the plants and fungi you photograph. Drop photos in a
folder; they're identified, written up, and published to a searchable web page — what
each one is, whether it's edible, and which parts are useful.

**[View the example guide →](https://muellercodes.github.io/gus-plant-id/)** (61 photos
from an August walk in central Maine)

Nobody is in the loop. Add photos, wait, refresh.

> **Read the safety section before using this for anything you intend to eat.**
> Identifications are AI-generated from photographs and are not verified by a human.

---

## How it works

```
photos land in a watched folder
        ↓  (every 15 minutes)
   ingest  →  identify (Claude API)  →  scrub  →  publish  →  push
        ↓
   GitHub Pages rebuilds — live in about a minute
```

`ingest` copies photos in, makes web-sized thumbnails, strips EXIF, and reads capture
date and location. `identify` sends each new photo to Claude and writes back a species
entry. `publish` assembles the static site. The whole chain is one script.

## Requirements

- **macOS** — thumbnailing uses the built-in `sips`. On Linux, swap `make_thumb()` in
  `scripts/plantdb.py` for ImageMagick; nothing else is platform-specific.
- **Python 3.9+**
- An **[Anthropic API key](https://console.anthropic.com/settings/keys)**
- **[GitHub CLI](https://cli.github.com/)** (`gh`), if you want it published

## Setup

**1. Clone and install the SDK**

```bash
git clone https://github.com/muellercodes/gus-plant-id.git my-field-guide
cd my-field-guide
python3 -m venv .venv && .venv/bin/pip install anthropic
```

**2. Add your API key**

```bash
echo 'ANTHROPIC_API_KEY=sk-ant-...' > .env
```

`.env` is gitignored. The watcher reads it automatically.

**3. Start from your own photos**

The repo ships with an example dataset. To begin fresh:

```bash
rm -rf photos/* thumbs/* && echo '[]' > data/observations.json
python3 scripts/plantdb.py ingest ~/Pictures/my-plant-photos
.venv/bin/python scripts/identify.py --limit 5   # sample a few first
```

Keeping `data/species.json` is worthwhile — it's a hand-written reference for 41 common
northeastern species, and the identifier reuses those entries rather than duplicating
them. Delete it if you're somewhere with a different flora.

**4. Publish it** (optional — it works fine as a local page)

```bash
gh repo create my-field-guide --public --source=. --remote=origin --push
gh api -X POST repos/OWNER/my-field-guide/pages -f build_type=workflow
```

The second command enables Pages with Actions as the source. Doing it via the API
matters: the workflow's own token isn't allowed to create a Pages site, so
`enablement: true` in the workflow fails on a fresh repo.

**5. Automate it**

```bash
./scripts/install-watcher.sh ~/Dropbox/plant-photos
```

Point it at any folder that syncs to your machine — Dropbox, Google Drive, an iCloud
shared album's export folder. Anyone you share that folder with can add photos from
their phone without touching the repo. It checks every 15 minutes and does nothing when
there's nothing new.

```bash
tail -f logs/autopilot.log                                             # watch it work
launchctl unload ~/Library/LaunchAgents/com.mueller.plantguide.plist   # stop it
```

## Commands

```bash
./scripts/autopilot.sh ~/some/folder    # the whole loop, once

python3 scripts/plantdb.py ingest DIR   # copy in, thumbnail, strip EXIF, read capture data
python3 scripts/plantdb.py publish      # build public/
python3 scripts/plantdb.py verify       # privacy check — fails on EXIF or precise GPS
python3 scripts/plantdb.py scrub        # fix whatever verify finds
python3 scripts/plantdb.py todo         # photos not yet identified
python3 scripts/plantdb.py species      # list species ids

.venv/bin/python scripts/identify.py --limit 5    # identify, a few at a time
```

Set your region so identifications are keyed to the right flora — it defaults to the
northeastern US:

```bash
echo 'PLANT_REGION=the Pacific Northwest' >> .env
```

`ingest` is safe to re-run on the same folder — photos already in the library are
matched by content hash and skipped.

## Layout

| Path | What it is |
|---|---|
| `index.html` | The entire app — search, filters, cards, detail sheets. No build step. |
| `photos/` | Full-size originals. **Gitignored — never published.** |
| `thumbs/` | Web-sized, EXIF-stripped copies; what the site serves |
| `data/species.json` | The knowledge base: edibility, usable parts, ID marks, cautions, lookalikes |
| `data/observations.json` | One record per photo: species, confidence, note, date, blurred location |
| `scripts/identify.py` | Sends photos to Claude, writes entries back |
| `scripts/autopilot.sh` | The full loop |
| `public/` | Generated deploy folder. Gitignored; CI rebuilds it. |

Species and observations are separate on purpose: ten goldenrod photos point at one
goldenrod entry, so the write-up exists once.

Some entries have no photo. Those are reference entries — a plant that appeared in the
background of another shot, or a lookalike worth being able to rule out.

## Cost

Roughly **2–3 cents per photo** on Claude Opus 5 — about $2.50 per hundred. To spend
less:

```bash
.venv/bin/python scripts/identify.py --effort low
.venv/bin/python scripts/identify.py --model claude-sonnet-5   # ~4x cheaper
```

## Privacy

Phone photos carry GPS accurate to about 10 meters, and a personal photo set clusters
tightly on the places you walk — often including home. If you publish this, three things
are enforced:

- **Thumbnails are stripped of EXIF** as they're generated. `sips` copies metadata
  through when it resizes, so a resized photo still knows exactly where it was shot;
  the EXIF/XMP segments are removed explicitly afterward.
- **Committed coordinates are rounded to ~1 km** at ingest, not at publish. What's in
  git is what's blurred.
- **Full-resolution originals are gitignored.** Precise coordinates are kept locally in
  `data/locations-private.json` (also gitignored) and in the originals' own EXIF, so
  nothing is lost.

`verify` enforces all three. It runs in CI before every deploy and in the watcher before
every push, so a regression fails the build instead of shipping.

If you fork this and publish your own, check `python3 scripts/plantdb.py verify` passes
before your first push.

## Safety

**Every identification here is generated by AI from a single photograph. None of it is
verified by a person, including the edibility verdicts.** The site states this at the
top of every page.

A photograph cannot show smell, stem cross-section, sap, or the feel of a leaf — several
of the features that separate an edible plant from one that will hurt you. Some
dangerous species closely resemble edible ones, and a few of those are lethal.

The identifier is instructed to decline rather than guess when a photo doesn't show
enough, and it will **never** return an edible verdict for a mushroom — fungi come back
`unknown` or `toxic` only. That's a floor, not a guarantee.

Before eating anything:

1. Confirm against a regional field guide for your area
2. Check several distinguishing features, not overall impression
3. Rule out every lookalike the entry lists
4. For anything in the carrot family (Apiaceae), and for **every** mushroom, get a
   positive in-hand identification from an experienced local forager

That last one isn't boilerplate — the carrot family contains both wild carrot and poison
hemlock, and mushroom misidentification is where the fatal mistakes concentrate.

## License

MIT for the code. The species write-ups are a personal reference compiled with AI
assistance — accurate to the best of the author's knowledge, and not a substitute for a
qualified guide.
