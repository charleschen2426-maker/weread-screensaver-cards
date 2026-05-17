#!/usr/bin/env python3
import argparse
import shutil
import subprocess
from pathlib import Path


IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".heic", ".tif", ".tiff", ".bmp"}


def run(cmd):
    subprocess.run(cmd, check=True)


def display_path(path: Path) -> str:
    path = path.expanduser()
    try:
        return "~/" + str(path.relative_to(Path.home()))
    except ValueError:
        return str(path)


def collect_images(sources):
    images = []
    for source in sources:
        source = source.expanduser().resolve()
        if not source.exists():
            raise SystemExit(f"Source does not exist: {source}")
        if source.is_file() and source.suffix.lower() in IMAGE_EXTENSIONS:
            images.append(source)
            continue
        for path in sorted(source.rglob("*")):
            if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS:
                images.append(path)
    return images


def copy_images(images, target: Path, clear: bool):
    target = target.expanduser()
    target.mkdir(parents=True, exist_ok=True)
    if clear:
        for path in target.iterdir():
            if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS:
                path.unlink()

    used = set()
    copied = 0
    for idx, image in enumerate(images, start=1):
        stem = image.stem[:80].replace("/", "_")
        suffix = image.suffix.lower()
        name = f"{idx:03d}_{stem}{suffix}"
        while name in used or (target / name).exists():
            name = f"{idx:03d}_{stem}_{copied}{suffix}"
        used.add(name)
        shutil.copy2(image, target / name)
        copied += 1
    return copied


def configure_screensaver(target: Path, idle_seconds: int):
    target = str(target.expanduser())
    folder_name = Path(target).name
    run([
        "defaults", "-currentHost", "write", "com.apple.screensaver", "moduleDict",
        "-dict",
        "moduleName", "iLifeSlideshows",
        "path", "/System/Library/ExtensionKit/Extensions/iLifeSlideshows.appex",
        "type", "0",
    ])
    run([
        "defaults", "-currentHost", "write", "com.apple.ScreenSaverPhotoChooser", "CustomFolderDict",
        f'{{identifier = "{target}"; name = "{folder_name}";}}',
    ])
    run(["defaults", "-currentHost", "write", "com.apple.ScreenSaverPhotoChooser", "SelectedSource", "-int", "3"])
    run(["defaults", "-currentHost", "write", "com.apple.ScreenSaverPhotoChooser", "SelectedFolderPath", target])
    run(["defaults", "-currentHost", "write", "com.apple.ScreenSaverPhotoChooser", "ShufflesPhotos", "-bool", "true"])
    run(["defaults", "write", "com.apple.ScreenSaverPhotoChooser", "SelectedSource", "-int", "3"])
    run(["defaults", "write", "com.apple.ScreenSaverPhotoChooser", "SelectedFolderPath", target])
    run(["defaults", "write", "com.apple.ScreenSaverPhotoChooser", "ShufflesPhotos", "-bool", "true"])
    run(["defaults", "write", "com.apple.ScreenSaver.iLifeSlideShows", "styleKey", "-string", "Classic"])
    run(["defaults", "write", "com.apple.ScreenSaver.iLifeSlideShows", "shuffle", "-bool", "true"])
    run(["defaults", "-currentHost", "write", "com.apple.screensaver", "idleTime", "-int", str(idle_seconds)])
    run(["killall", "cfprefsd"])


def main():
    parser = argparse.ArgumentParser(description="Set generated WeRead cards as a random macOS photo screensaver.")
    parser.add_argument("--source", action="append", required=True, type=Path, help="Image file or directory. Repeat for multiple sources.")
    parser.add_argument("--target", type=Path, default=Path("~/Pictures/WeRead Screensaver Cards"), help="Stable folder used by macOS screensaver.")
    parser.add_argument("--idle-seconds", type=int, default=30, help="Seconds before screensaver starts.")
    parser.add_argument("--append", action="store_true", help="Append images instead of clearing existing image files in target first.")
    parser.add_argument("--no-copy", action="store_true", help="Do not copy images; configure screensaver to use --target as-is.")
    args = parser.parse_args()

    target = args.target.expanduser()
    copied = 0
    if not args.no_copy:
        images = collect_images(args.source)
        if not images:
            raise SystemExit("No images found in source path(s).")
        copied = copy_images(images, target, clear=not args.append)
    else:
        if not target.exists():
            raise SystemExit(f"Target folder does not exist: {target}")

    configure_screensaver(target, args.idle_seconds)
    count = len([p for p in target.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS])
    print(f"Screensaver folder: {display_path(target)}")
    print(f"Images copied this run: {copied}")
    print(f"Images available in folder: {count}")
    print(f"Idle seconds: {args.idle_seconds}")


if __name__ == "__main__":
    main()
