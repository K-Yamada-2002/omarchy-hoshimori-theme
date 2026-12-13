"""Edit the flat Kasane TOML settings without discarding other keys or comments."""
import json
import math
import re
import shutil
import subprocess
import tomllib
from pathlib import Path
from tempfile import NamedTemporaryFile

DEFAULT = Path(__file__).with_name("location.toml")
WEATHER = ("seasonal", "clear", "cloud", "fog", "rain", "snow", "auto")
ACCENT = "#ed635d"


def ask(command, *args):
    choice = subprocess.run(["gum", command, *args], stdout=subprocess.PIPE, text=True)
    if choice.returncode:
        raise KeyboardInterrupt
    return choice.stdout.rstrip("\n")


def choose(header, items):
    result = ask("choose", "--header", header, "--header.foreground", ACCENT,
                 "--cursor.foreground", ACCENT, "--height", str(len(items)), *items)
    if result not in items:
        raise KeyboardInterrupt
    return result


def coordinate(label, value, limit):
    hint = f"{label} in decimal degrees (−{limit} to {limit})"
    while True:
        text = ask("input", "--header", hint, "--prompt", "› ", "--value="+str(value))
        try:
            number = float(text)
            if math.isfinite(number) and abs(number) <= limit:
                return number
        except ValueError:
            pass
        hint = f"Enter a number between -{limit} and {limit}."


def rewrite(original, settings):
    # Only replace scalar values at the root, leaving custom tables untouched.
    lines = original.splitlines(keepends=True)
    end = next((i for i, line in enumerate(lines) if line.lstrip().startswith("[")),len(lines))
    additions = []
    for key, value in settings.items():
        pattern = re.compile(r'^(\s*'+key+r'\s*=\s*)[^#\n]*?(\s*(?:#.*)?)$')
        literal = json.dumps(value, allow_nan=False)
        for i in range(end):
            match = pattern.match(lines[i])
            if match:
                lines[i] = match.group(1)+literal+match.group(2).rstrip("\n")+"\n"
                break
        else:
            additions.append(f"{key} = {literal}\n")
    if additions and end and not lines[end-1].endswith("\n"):
        lines[end-1] += "\n"
    result = "".join(lines[:end]+additions+lines[end:])
    if tomllib.loads(result) != {**tomllib.loads(original), **settings}:
        raise ValueError("Could not safely edit this TOML file. Edit it manually.")
    return result


def setup(path):
    if not shutil.which("gum"):
        raise RuntimeError("Install gum for interactive setup or edit location.toml directly.")
    original = path.read_text() if path.exists() else None
    base = original if original is not None else DEFAULT.read_text()
    values = tomllib.loads(DEFAULT.read_text())
    values.update({k:v for k,v in tomllib.loads(base).items() if k in values})
    labels = {"latitude":"Latitude", "longitude":"Longitude", "scene":"Scene",
              "dynamic":"Dynamic sky", "clock":"Desktop clock", "weather":"Weather",
              "system_effects":"System effects"}
    while True:
        rows = {}
        for key,label in labels.items():
            v = values[key]
            display = ("On" if v else "Off") if isinstance(v,bool) else str(v)
            rows[f"{label:<20} {display}"] = key
        selected = choose("星守   Hoshimori   /   Kasane\nNorth and east are positive. Select a row to edit.",
                          [*rows,"Apply settings","Cancel"])
        if selected == "Cancel":
            raise KeyboardInterrupt
        if selected == "Apply settings":
            break
        key = rows[selected]
        if key in ("latitude","longitude"):
            values[key] = coordinate(labels[key],values[key],90 if key=="latitude" else 180)
        elif key == "scene":
            values[key] = choose("Scene",["courtyard","lake"])
        elif key == "weather":
            values[key] = choose("Courtyard weather · auto sends coordinates rounded to 2 decimals\n"
                                 "and your IP to Open-Meteo. All other modes are offline.",list(WEATHER))
        else:
            values[key] = not values[key]
    for k,n in (("latitude",90),("longitude",180)):
        if type(values[k]) not in (float,int) or not -n <= values[k] <= n:
            raise ValueError(f"Invalid {k}. Settings unchanged.")
    if values["scene"] not in ("courtyard","lake") or values["weather"] not in WEATHER:
        raise ValueError("Invalid scene or weather. Settings unchanged.")
    if any(type(values[k]) is not bool for k in ("dynamic","clock","system_effects")):
        raise ValueError("Switches must be true or false.")
    result = rewrite(base,values)
    if path.is_symlink() or (path.read_text() if path.exists() else None) != original:
        raise ValueError(f"Settings changed or linked. Check {path} before trying again.")
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w",dir=path.parent,delete=False) as temp:
        temp.write(result)
    Path(temp.name).replace(path)
    print(f"Saved {path}")
