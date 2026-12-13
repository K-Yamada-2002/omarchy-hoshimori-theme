"""User commands for the optional Hoshimori wallpaper engine."""
import argparse
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
import time
import tomllib
from urllib.request import urlopen

import kasane as sky
import setup_ui
import transition

VERSION = "1.1.0"
REPO = "K-Yamada-2002/omarchy-hoshimori-theme"
ASSET = "omarchy-hoshimori-theme.tar.gz"
HOME = Path.home()
APP = HOME/".local/share/kasane"
BIN = HOME/".local/bin/kasane"
UNITS = HOME/".config/systemd/user"
HOOKS = HOME/".config/omarchy/hooks"
TIMER = "kasane.timer"
LAYER = "kasane-layer.service"
SERVICE = "kasane.service"
THEME = HOME/".config/omarchy/themes/hoshimori"


def system(*args):
    subprocess.run(["systemctl","--user",*args],check=True)


def settings():
    return tomllib.loads(sky.LOCATION.read_text())


def restore_wallpaper():
    current = (sky.CURRENT/"background").resolve()
    if sky.active() and current.parent == sky.FRAMES:
        images = sorted((THEME/"backgrounds").glob("*.jpg"))
        if images:
            subprocess.run(["omarchy","theme","bg","set",str(images[0])],check=True)


def sync():
    if not sky.active():
        system("stop",TIMER,SERVICE,LAYER)
        return
    cfg = settings()
    if cfg.get("dynamic",True):
        system("restart",TIMER)
        return
    system("stop",TIMER,SERVICE,LAYER)
    restore_wallpaper()
    if transition.clock_setting(cfg):
        system("start",LAYER)
        for i in range(30):
            try:
                transition.ipc("clockVisible","true")
                return
            except subprocess.CalledProcessError:
                if i == 29:
                    raise
                time.sleep(.1)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def record():
    # Track only files copied by this installer, even when upgrading from v1.0.
    files = [BIN, *(UNITS/n for n in (TIMER,SERVICE,LAYER)),
             *(HOOKS/d/"50-kasane" for d in ("theme-set.d","post-boot.d"))]
    for pattern in ("*.py","location.toml","Layer.qml","data/*","astronomy/*.py",
                    "astronomy/LICENSE","lake/*.jpg","courtyard/*"):
        files.extend(APP/p for p in Path("sky").glob(pattern) if p.is_file())
    manifest = {str(p.relative_to(HOME)):digest(p) for p in files}
    (APP/".installed").write_text(json.dumps(manifest,indent=2))


def uninstall():
    manifest = json.loads((APP/".installed").read_text())
    allowed = {BIN, *(UNITS/n for n in (TIMER,SERVICE,LAYER)),
               *(HOOKS/d/"50-kasane" for d in ("theme-set.d","post-boot.d"))}
    paths = []
    for name, expected in manifest.items():
        p = HOME/name
        if p.resolve() != p or (p not in allowed and not p.is_relative_to(APP/"sky")):
            raise ValueError(f"Unexpected install path: {p}")
        if p.exists() and digest(p) != expected:
            raise ValueError(f"Modified file preserved. Back it up and move it first: {p}")
        paths.append(p)
    system("stop",TIMER,SERVICE,LAYER)
    restore_wallpaper()
    for p in paths:
        p.unlink(missing_ok=True)
    if (APP/"theme").is_symlink():
        (APP/"theme").unlink()
    (APP/".installed").unlink()
    for d in ("sky/data","sky/astronomy","sky/lake","sky/courtyard","sky","."):
        folder = APP/d
        if folder.is_dir() and not any(folder.iterdir()):
            folder.rmdir()
    system("daemon-reload")
    print("Kasane removed. Hoshimori, your settings and cached wallpapers were kept.")


def version(tag):
    if not re.fullmatch(r"v?\d+\.\d+\.\d+",tag):
        raise ValueError(f"Unexpected release tag: {tag}")
    return tuple(map(int,tag.lstrip("v").split(".")))


def update(check=False):
    with urlopen(f"https://api.github.com/repos/{REPO}/releases/latest",timeout=15) as response:
        release = json.load(response)
    tag = release["tag_name"]
    if version(tag) <= version(VERSION):
        print(f"Kasane {VERSION} is up to date.")
        return
    print(f"Kasane {VERSION} → {tag}")
    if check:
        return
    asset = next((a for a in release["assets"] if a["name"] == ASSET),None)
    if not asset or not asset.get("digest"):
        raise ValueError("Missing release archive or SHA-256 digest. Update cancelled.")
    with TemporaryDirectory() as folder:
        archive = Path(folder)/ASSET
        with urlopen(f"https://github.com/{REPO}/releases/download/{tag}/{ASSET}",timeout=60) as response:
            archive.write_bytes(response.read())
        if "sha256:"+digest(archive) != asset["digest"]:
            raise ValueError("Release checksum mismatch. Update cancelled.")
        with tarfile.open(archive,"r:gz") as tar:
            tar.extractall(folder, filter="data")
        installer = Path(folder)/"omarchy-hoshimori-theme/install.sh"
        subprocess.run(["bash",str(installer),"--engine-only","--no-setup"],check=True)


def main():
    argv = sys.argv[1:]
    if argv == ["_sync"]:
        return sync()
    if argv == ["_record"]:
        return record()
    if argv == ["_configure"]:
        return setup_ui.setup(sky.LOCATION)
    parser = argparse.ArgumentParser(prog="kasane",description="Hoshimori · 星守")
    parser.add_argument("--version",action="version",version=f"Kasane {VERSION}")
    commands = parser.add_subparsers(dest="action",required=True)
    commands.add_parser("setup",help="edit settings interactively")
    commands.add_parser("refresh",help="redraw the desktop now")
    commands.add_parser("update",help="upgrade the engine from GitHub Releases").add_argument(
        "--check",action="store_true",help="only check for a new release")
    commands.add_parser("uninstall",help="remove Kasane and keep the theme").add_argument(
        "--yes",action="store_true",help="skip confirmation")
    status = commands.add_parser("status",help="show Sun and Moon positions")
    preview = commands.add_parser("preview",help="render and open an offline preview")
    for cmd in (status,preview):
        cmd.add_argument("--at",type=datetime.fromisoformat,help="ISO 8601 date and time")
        cmd.add_argument("--config",type=Path,default=sky.LOCATION,help="use a different TOML file")
    preview.add_argument("--output",type=Path,help="save a JPEG or PNG without opening a viewer")
    preview.add_argument("--scene",choices=("courtyard","lake"))
    preview.add_argument("--weather",choices=sky.conditions.WEATHER,help="offline weather override")
    args = parser.parse_args()
    if args.action == "status":
        return sky.main()
    if args.action == "preview":
        if args.output:
            return sky.main()
        dest = HOME/".cache/kasane/preview.jpg"
        dest.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        sys.argv.extend(["--output",str(dest)])
        sky.main()
        print(dest)
        if sys.stdout.isatty():
            subprocess.run(["xdg-open",str(dest)],check=True)
        return
    if args.action == "setup":
        setup_ui.setup(sky.LOCATION)
        sync()
    elif args.action == "refresh":
        if not sky.active() or not settings().get("dynamic",True):
            raise ValueError("Select Hoshimori and enable Dynamic sky first.")
        system("start",SERVICE)
    elif args.action == "update":
        update(args.check)
    elif args.action == "uninstall":
        if args.yes or input("Remove Kasane and keep Hoshimori and settings? [y/N] ").lower() in ("y","yes"):
            uninstall()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt,EOFError):
        sys.exit("Cancelled.")
    except (OSError,ValueError,KeyError,RuntimeError,subprocess.SubprocessError,tarfile.TarError) as error:
        sys.exit(f"Kasane: {error}")
