#!/usr/bin/env python3
import argparse
import plistlib
import shutil
import subprocess
from pathlib import Path


LABEL = "com.weread.screensaver-cards.wallpaper-rotator"
SCRIPT_NAME = "weread_wallpaper_rotator.py"


def run(cmd, check=True):
    return subprocess.run(cmd, check=check, text=True, capture_output=True)


def display_path(path: Path) -> str:
    path = path.expanduser()
    try:
        return "~/" + str(path.relative_to(Path.home()))
    except ValueError:
        return str(path)


def main():
    parser = argparse.ArgumentParser(description="Install a LaunchAgent that rotates WeRead card desktop wallpapers.")
    parser.add_argument("--image-dir", type=Path, default=Path("~/Pictures/WeRead Screensaver Cards"))
    parser.add_argument("--interval-seconds", type=int, default=60)
    parser.add_argument("--label", default=LABEL)
    args = parser.parse_args()

    source_script = Path(__file__).with_name("macos_wallpaper_rotator.py").resolve()
    install_script = Path.home() / ".local" / "bin" / SCRIPT_NAME
    launch_agents = Path.home() / "Library" / "LaunchAgents"
    plist_path = launch_agents / f"{args.label}.plist"

    install_script.parent.mkdir(parents=True, exist_ok=True)
    launch_agents.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source_script, install_script)
    install_script.chmod(0o755)

    plist = {
        "Label": args.label,
        "ProgramArguments": [
            "/usr/bin/python3",
            str(install_script),
            "--image-dir",
            str(args.image_dir.expanduser()),
        ],
        "StartInterval": args.interval_seconds,
        "RunAtLoad": True,
        "StandardOutPath": "/tmp/weread-wallpaper-rotator.log",
        "StandardErrorPath": "/tmp/weread-wallpaper-rotator.err",
    }
    with plist_path.open("wb") as f:
        plistlib.dump(plist, f)

    uid = run(["id", "-u"]).stdout.strip()
    run(["launchctl", "bootout", f"gui/{uid}", str(plist_path)], check=False)
    run(["launchctl", "bootstrap", f"gui/{uid}", str(plist_path)], check=False)
    run(["launchctl", "kickstart", "-k", f"gui/{uid}/{args.label}"], check=False)

    print(f"LaunchAgent: {display_path(plist_path)}")
    print(f"Rotator script: {display_path(install_script)}")
    print(f"Image directory: {display_path(args.image_dir)}")
    print(f"Interval seconds: {args.interval_seconds}")


if __name__ == "__main__":
    main()
