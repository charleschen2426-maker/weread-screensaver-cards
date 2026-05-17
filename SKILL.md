---
name: weread-screensaver-cards
description: Package the workflow that fetches WeRead/微信读书 highlighted notes and personal thoughts into a CSV, generates one 16:9 knowledge-card image per note with GPT Image Tool, and configures macOS screen saver plus desktop wallpaper rotation from the generated images.
---

# WeRead Screensaver Cards

## Scope

Only handle this workflow:

1. Use the WeRead client/`微信读书` skill to fetch highlighted notes and personal thoughts, then export a CSV.
2. Generate one 16:9 knowledge-card image per CSV record with GPT Image Tool.
3. Configure macOS to use the generated images as a photo screen saver and rotating desktop wallpaper.

Do not add unrelated reading analysis, local-only card rendering, social card formats, collage generation, or general macOS customization.

## Workflow

### 1. Export WeRead Notes

Use the installed `微信读书` skill/client. Export personal thoughts/comments when available because they contain:

- likes count
- thought summary
- quoted highlight text
- book title and author

The CSV should include at least:

```text
likes,book,author,summary,quote,chapter,created
```

If the user already has a WeRead CSV/TSV, use it directly.

### 2. Prepare GPT Image Prompts

Normalize, filter, rank, and generate prompts:

```bash
python3 <skill_dir>/scripts/prepare_notes.py \
  --input weread_liked_notes_all_sorted.csv \
  --output-dir weread_screensaver_run \
  --top 100 \
  --min-summary-chars 15
```

Outputs:

- `selected_notes.csv`
- `selected_notes.jsonl`
- `image_prompts.md`

Use `image_prompts.md` to call GPT Image Tool **one note at a time**. Do not batch multiple notes into one image.

### 3. Generate Knowledge Cards

For every selected note:

- call GPT Image Tool separately
- create exactly one 16:9 image
- preserve ranking filename order: `001.png`, `002.png`, ...
- save all images into one output folder, for example `gpt_image_top100_screensavers/`

Prompt style rules are in `references/card_style.md`. The key requirements are:

- thought summary is the visual focus
- no big generic title
- book, author, quote, and likes are secondary metadata
- quiet premium desktop wallpaper style
- no collage, grid, social poster, app UI, chart, QR code, watermark, or logo
- preserve provided Chinese text; do not translate or invent extra text

### 4. Configure macOS

Set generated images as the macOS photo screen saver:

```bash
python3 <skill_dir>/scripts/macos_set_screensaver.py \
  --source gpt_image_top100_screensavers \
  --target "$HOME/Pictures/WeRead Screensaver Cards" \
  --idle-seconds 30
```

Set the same folder as rotating desktop wallpaper:

```bash
python3 <skill_dir>/scripts/macos_install_wallpaper_agent.py \
  --image-dir "$HOME/Pictures/WeRead Screensaver Cards" \
  --interval-seconds 60
```

Preview screen saver:

```bash
open /System/Library/CoreServices/ScreenSaverEngine.app
```

## Final Response

Report:

- CSV path and selected note count
- generated image count and output folder
- macOS screen saver target folder
- desktop wallpaper rotation interval
- any failed GPT Image generations
