# WeRead Screensaver Cards

Turn WeRead/微信读书 highlights and personal thoughts into 16:9 knowledge-card images, then use them as a macOS photo screen saver and rotating desktop wallpaper.

## What It Solves

Long-time WeRead users often accumulate many highlights, thoughts, and liked comments, but those notes are easy to forget after reading. This skill turns those historical reading moments into visual cards that can reappear during desktop idle time or wallpaper rotation.

The workflow is intentionally narrow:

1. Fetch WeRead highlighted notes and personal thoughts, then export a CSV.
2. Generate one 16:9 knowledge card per note with GPT Image Tool.
3. Configure macOS to use the generated images as a photo screen saver and rotating desktop wallpaper.

## Repository Structure

```text
.
├── SKILL.md
├── agents/
│   └── openai.yaml
├── references/
│   └── card_style.md
└── scripts/
    ├── prepare_notes.py
    ├── macos_set_screensaver.py
    ├── macos_wallpaper_rotator.py
    └── macos_install_wallpaper_agent.py
```

## Prerequisites

- Codex with this skill installed.
- A working WeRead/微信读书 client or skill capable of exporting notes.
- GPT Image Tool access for image generation.
- macOS for screen saver and wallpaper automation.

## Expected CSV Format

The input CSV should include these columns:

```text
likes,book,author,summary,quote,chapter,created
```

TSV files are also accepted. The script auto-detects TSV vs CSV.

## Usage

### 1. Prepare note records and prompts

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

### 2. Generate images

Use `image_prompts.md` and call GPT Image Tool once per selected note.

Requirements:

- one note per image
- 16:9 landscape
- thought summary as the focal text
- book, author, quote, and likes as secondary metadata
- no collage, grid, social poster, app UI, chart, QR code, watermark, or logo

Save images into one folder, for example:

```text
gpt_image_top100_screensavers/
```

Use rank-prefixed names:

```text
001.png
002.png
003.png
```

### 3. Configure macOS screen saver

```bash
python3 <skill_dir>/scripts/macos_set_screensaver.py \
  --source gpt_image_top100_screensavers \
  --target "$HOME/Pictures/WeRead Screensaver Cards" \
  --idle-seconds 300
```

Preview:

```bash
open /System/Library/CoreServices/ScreenSaverEngine.app
```

### 4. Configure rotating desktop wallpaper

```bash
python3 <skill_dir>/scripts/macos_install_wallpaper_agent.py \
  --image-dir "$HOME/Pictures/WeRead Screensaver Cards" \
  --interval-seconds 60
```

This installs a LaunchAgent that periodically sets a random generated card as the desktop wallpaper.

## macOS Notes

- Screen saver and Lock Screen are different macOS paths.
- The screen saver is the real slideshow path.
- Manual Lock Screen usually shows the current desktop wallpaper, so wallpaper rotation approximates a rotating lock-screen background.
- On recent macOS versions, you may need to select `System Settings -> Screen Saver -> Other -> Photos` once before folder-based photo screen saver settings fully take effect.

## Privacy

This repository should contain only the skill code and instructions. Do not commit:

- exported WeRead notes
- generated images
- API keys or tokens
- local machine paths
- user-specific LaunchAgent files

## License

Add a license before public distribution.
