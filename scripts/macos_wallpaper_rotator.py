#!/usr/bin/env python3
import argparse
import random
import subprocess
from pathlib import Path


IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".heic", ".tif", ".tiff", ".bmp"}


def display_path(path: Path) -> str:
    path = path.expanduser()
    try:
        return "~/" + str(path.relative_to(Path.home()))
    except ValueError:
        return str(path)


def choose_image(image_dir: Path) -> Path:
    images = [p for p in image_dir.expanduser().rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS]
    if not images:
        raise SystemExit(f"No images found in {image_dir}")
    return random.choice(images)


def set_wallpaper(image: Path) -> None:
    script = f'''
tell application "System Events"
  repeat with d in desktops
    set picture of d to POSIX file "{str(image)}"
  end repeat
end tell
'''
    subprocess.run(["osascript", "-e", script], check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Set a random WeRead card as the current macOS desktop wallpaper.")
    parser.add_argument("--image-dir", type=Path, default=Path("~/Pictures/WeRead Screensaver Cards"))
    args = parser.parse_args()
    image = choose_image(args.image_dir)
    set_wallpaper(image)
    print(display_path(image))


if __name__ == "__main__":
    main()
