"""Cover Omarchy's native wipe with a click-through desktop fade."""
import json
import subprocess
import time
from pathlib import Path

from attendant import arrangement, placement

LAYER = Path(__file__).with_name("Layer.qml")


def ipc(method, *args):
    return subprocess.run(["qs", "ipc", "-p", str(LAYER), "call", "kasane", method, *map(str, args)],
                          check=True, capture_output=True, text=True, timeout=2).stdout.strip()


def clock_setting(settings):
    value = settings.get("clock", True)
    if not isinstance(value, bool):
        raise ValueError("clock must be true or false")
    return value


def describe(sky, scene, weather):
    cast = []
    if scene == "courtyard":
        cast = [*arrangement(sky, weather), placement(sky)[0],
                sky.when.day % 2 if placement(sky)[0] == "day" else 0,
                weather in ("rain", "snow")]
    return dict(scene=scene, weather=weather, cast=cast)


def plan(before, after):
    moving = before.get("cast") != after["cast"]
    weather = before.get("weather", after["weather"]) != after["weather"]
    return moving, 4000 if weather else 2400 if moving else 1400


def prepare(previous, target, description, empty):
    before = {}
    if previous.parent == target.parent and previous.name in ("sky-a.jpg", "sky-b.jpg"):
        try:
            data = json.loads(previous.with_suffix(".json").read_text())
            if isinstance(data, dict):
                before = data
        except (OSError, ValueError):
            pass
    moving, duration = plan(before, description)
    target.with_suffix(".json").write_text(json.dumps(description))
    if not previous.is_file() or previous.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp"):
        return False
    bridge = ""
    if moving and description["scene"] == "courtyard":
        plate = target.with_name("empty.jpg")
        empty.save(plate, quality=94, subsampling=0)
        bridge = plate.as_uri()
    if ipc("prepare", previous.as_uri(), bridge, target.as_uri(), duration) != "loading":
        raise RuntimeError("Kasane cover busy")
    for _ in range(35):
        time.sleep(.06)
        if ipc("status") == "ready":
            # Give the compositor time to present the decoded cover.
            time.sleep(.10)
            return True
    ipc("cancel")
    raise RuntimeError("Kasane cover did not load")
