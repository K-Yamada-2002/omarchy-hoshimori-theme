#!/usr/bin/python3 -B
"""Render previews or publish the current sky to Omarchy."""
import argparse
from datetime import datetime
import fcntl
import os
from pathlib import Path
import subprocess
import sys
from tempfile import NamedTemporaryFile
import tomllib

from ephemeris import Sky
import conditions
import transition
from PIL import Image
from render import ROOT, SIZE as render_size, render

HOME = Path.home()
LOCATION = HOME / ".config/kasane/location.toml"
CURRENT = HOME / ".local/state/omarchy/current"
FRAMES = HOME / ".local/state/kasane"


def get_sky(when, config):
    coords = tomllib.loads(config.read_text())
    values = [coords.get(k) for k in ("latitude", "longitude")]
    if any(type(v) not in (int, float) for v in values):
        raise ValueError(f"Set both latitude and longitude to numbers in {config}.")
    return Sky(when, *values)


def active():
    name = CURRENT / "theme.name"
    return name.is_file() and name.read_text().strip() == "hoshimori"


def publish(frame, description=None, empty=None):
    # Omarchy uses this same lock for theme changes. Recheck after rendering
    # and keep it until the shell accepts the background, avoiding stale writes.
    lock = Path(os.environ["XDG_RUNTIME_DIR"]) / "omarchy-theme-set.lock"
    with lock.open("a") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        if not active():
            return
        FRAMES.mkdir(mode=0o700, parents=True, exist_ok=True)
        previous = (CURRENT / "background").resolve()
        target = FRAMES / ("sky-b.jpg" if previous == FRAMES / "sky-a.jpg" else "sky-a.jpg")
        with NamedTemporaryFile(dir=FRAMES, delete_on_close=False) as temp:
            frame.save(temp, "JPEG", quality=94, subsampling=0)
            temp.close()
            os.replace(temp.name, target)
        covered = description is not None and transition.prepare(previous, target, description, empty)
        try:
            result = subprocess.run(["omarchy", "shell", "shell", "switchBackground", str(target), ""],
                                    capture_output=True, text=True, timeout=5, check=True)
            if result.stdout.strip() != "ok":
                raise RuntimeError(f"Omarchy shell: {result.stdout.strip()}")
        except Exception:
            if covered:
                transition.ipc("cancel")
            raise
        if covered:
            transition.ipc("play")


def update(sky, scene, weather, state=()):
    empty = Image.new("RGB", render_size) if scene == "courtyard" else None
    frame = render(sky, scene, weather=weather, state=state, empty_scene=empty)
    publish(frame, transition.describe(sky, scene, weather), empty)


def main():
    parser = argparse.ArgumentParser(description="Kasane · Calculate the sky and render Hoshimori wallpapers.")
    parser.add_argument("action", choices=["update", "preview", "status"],
                        help="update the desktop, preview a wallpaper offline, or show Sun and Moon positions")
    parser.add_argument("--at", type=datetime.fromisoformat, help="ISO 8601 date and time for preview or status (default: now)")
    parser.add_argument("--config", type=Path, help="path to a TOML settings file")
    parser.add_argument("--output", type=Path, help="JPEG or PNG file to write (required for preview)")
    parser.add_argument("--scene", choices=("lake", "courtyard"), help="override the configured scene")
    parser.add_argument("--weather", choices=conditions.WEATHER, help="weather for courtyard previews (default: seasonal)")
    args = parser.parse_args()
    if args.action == "update":
        if args.at or args.output:
            parser.error("update does not accept --at or --output")
        if not active():
            return
    if args.action == "preview" and not args.output:
        parser.error("preview requires --output")
    when = (args.at or datetime.now().astimezone()).astimezone()
    config = args.config or (LOCATION if LOCATION.is_file() else ROOT / "location.toml")
    sky = get_sky(when, config)
    settings = tomllib.loads(config.read_text())
    show_clock = transition.clock_setting(settings)
    if args.action == "update" and not settings.get("dynamic", True):
        return
    scene = args.scene or settings.get("scene", "courtyard")
    if args.weather and args.action != "preview":
        parser.error("--weather is only available with preview")
    if args.action == "status":
        print(f"{when.isoformat(timespec='seconds')}  {config}")
        print(f"Sun   Azimuth {sky.sun.az:.1f}°  Altitude {sky.sun.alt:.1f}°")
        print(f"Moon  Azimuth {sky.moon.az:.1f}°  Altitude {sky.moon.alt:.1f}°  Illuminated {sky.phase:.1%}")
    elif args.action == "preview":
        render(sky, scene, weather=args.weather or "seasonal").save(args.output, quality=96, subsampling=0)
    else:
        weather, state = "seasonal", ()
        if scene == "courtyard":
            weather = conditions.weather(settings, FRAMES)
            if settings.get("system_effects", True):
                state = conditions.readings()
        transition.ipc("clockVisible", str(show_clock).lower())
        update(sky, scene, weather, state)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError, RuntimeError) as error:
        sys.exit(f"Kasane: {error}")
