#!/usr/bin/env python3
import argparse
import csv
import json
import re
from pathlib import Path


ALIASES = {
    "likes": ["likes", "likesCount", "点赞", "点赞数", "赞"],
    "book": ["book", "bookTitle", "书名", "标题"],
    "author": ["author", "作者"],
    "summary": ["summary", "thought", "review", "想法摘要", "想法", "点评"],
    "quote": ["quote", "abstract", "markText", "引用原文", "原文", "划线原文"],
    "chapter": ["chapter", "章节"],
    "created": ["created", "createdTime", "创建时间", "时间"],
}


def detect_dialect(path: Path) -> csv.Dialect:
    sample = path.read_text(encoding="utf-8-sig", errors="replace")[:4096]
    if "\t" in sample:
        class Tsv(csv.excel_tab):
            pass
        return Tsv
    try:
        return csv.Sniffer().sniff(sample)
    except csv.Error:
        return csv.excel


def pick(row, key):
    for name in ALIASES[key]:
        if name in row and row[name] is not None:
            return str(row[name]).strip()
    return ""


def parse_likes(value: str) -> int:
    match = re.search(r"-?\d+", value or "")
    return int(match.group(0)) if match else 0


def zh_len(text: str) -> int:
    return len(re.sub(r"\s+", "", text or ""))


def excerpt(text: str, limit: int = 90) -> str:
    text = re.sub(r"\s+", " ", text or "").strip()
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "..."


def load_rows(path: Path):
    dialect = detect_dialect(path)
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, dialect=dialect)
        if not reader.fieldnames:
            raise SystemExit("Input file has no header row.")
        for idx, row in enumerate(reader, start=1):
            summary = pick(row, "summary")
            yield {
                "source_row": idx,
                "likes": parse_likes(pick(row, "likes")),
                "book": pick(row, "book"),
                "author": pick(row, "author"),
                "summary": summary,
                "quote": pick(row, "quote"),
                "chapter": pick(row, "chapter"),
                "created": pick(row, "created"),
                "summary_chars": zh_len(summary),
            }


def make_prompt(note):
    quote = excerpt(note["quote"])
    summary_chars = zh_len(note["summary"])
    if summary_chars > 90:
        layout_note = "The focal thought is long: use a smaller elegant type size and break it into 4-6 balanced lines, keeping generous margins and preserving every provided character."
    elif summary_chars > 55:
        layout_note = "The focal thought is medium-long: break it into 3-4 balanced lines with calm spacing, keeping it readable from a desktop viewing distance."
    else:
        layout_note = "The focal thought is short: give it strong quiet presence with 2-3 balanced lines or one centered text block."
    return f"""Create exactly one 16:9 landscape desktop screensaver wallpaper, not a collage, not a grid, not a mockup, not a social media poster.

Design direction:
quiet premium editorial wallpaper, refined Chinese typography, spacious composition, subtle symbolic background, cinematic but restrained lighting, high design quality. Use wide safe margins so the wallpaper works behind macOS time, widgets, lock-screen controls, and desktop icons.

Avoid:
busy illustration, stock-photo cliches, obvious AI glow, app UI, dashboards, charts, QR codes, logos, watermarks, phone mockups, frames, rounded card containers, decorative badges, and generic title text.

Text hierarchy:
The user's thought summary is the visual focus. Do not add a large generic title. Do not add any text not listed below. Do not translate or rewrite the Chinese.
{layout_note}

Focal thought summary:
「{note["summary"]}」

Secondary metadata, small and visually low priority:
Book: {note["book"]}
Author: {note["author"]}
Likes: {note["likes"]}
Original quote excerpt: 「{quote}」

Make it suitable for macOS desktop wallpaper and screensaver rotation. The final image should feel calm, thoughtful, and premium when viewed full screen."""


def write_csv(path: Path, notes):
    fields = ["rank", "likes", "book", "author", "summary", "quote", "chapter", "created", "source_row"]
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for note in notes:
            writer.writerow({field: note.get(field, "") for field in fields})


def main():
    parser = argparse.ArgumentParser(description="Prepare WeRead notes for screensaver card generation.")
    parser.add_argument("--input", required=True, type=Path, help="Input TSV/CSV exported from WeRead notes.")
    parser.add_argument("--output-dir", required=True, type=Path, help="Output directory for manifest and prompts.")
    parser.add_argument("--top", type=int, default=100, help="Number of ranked notes to select.")
    parser.add_argument("--min-summary-chars", type=int, default=15, help="Minimum non-space summary length.")
    args = parser.parse_args()

    rows = [row for row in load_rows(args.input) if row["summary_chars"] >= args.min_summary_chars]
    rows.sort(key=lambda row: (-row["likes"], row["book"], row["source_row"]))
    selected = rows[: args.top]
    for rank, note in enumerate(selected, start=1):
        note["rank"] = rank
        note["filename"] = f"{rank:03d}.png"
        note["prompt"] = make_prompt(note)

    args.output_dir.mkdir(parents=True, exist_ok=True)

    jsonl_path = args.output_dir / "selected_notes.jsonl"
    with jsonl_path.open("w", encoding="utf-8") as f:
        for note in selected:
            f.write(json.dumps(note, ensure_ascii=False) + "\n")

    prompt_path = args.output_dir / "image_prompts.md"
    with prompt_path.open("w", encoding="utf-8") as f:
        for note in selected:
            f.write(f"## {note['rank']:03d} | {note['book']} | likes {note['likes']}\n\n")
            f.write(note["prompt"])
            f.write("\n\n")

    csv_path = args.output_dir / "selected_notes.csv"
    write_csv(csv_path, selected)

    print(f"Input rows after filter: {len(rows)}")
    print(f"Selected notes: {len(selected)}")
    print(f"Wrote: {jsonl_path}")
    print(f"Wrote: {prompt_path}")
    print(f"Wrote: {csv_path}")


if __name__ == "__main__":
    main()
