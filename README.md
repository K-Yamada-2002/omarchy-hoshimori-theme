# Hoshimori 星守

A dark Omarchy theme set in a shrine on the edge of a city. Vermilion and crimson pick out the gate, the lanterns and the focused window.

[![Install Theme](media/install.svg)](#install-theme) [![Enable Dynamic Wallpaper](media/enable.svg)](#enable-dynamic-wallpaper) [![Watch Timelapse](media/watch.svg)](https://github.com/K-Yamada-2002/omarchy-hoshimori-theme/releases/latest/download/hoshimori-24h.mp4)

[日本語](README.ja.md) · [Four desktop views](previews/courtyard/desktop/all.jpg)

![Hoshimori in Tokyo on 24 December 2026, one hour per second](media/day.webp)

Watch the moon slip behind the gate. **Kasane**, the optional wallpaper engine, calculates the Sun, Moon, lunar phase and stars for your coordinates. The android shrine maiden and a black cat follow their own daily routines. In winter, look for the lamp at dusk.

## Install Theme

[Download Hoshimori with Kasane](https://github.com/K-Yamada-2002/omarchy-hoshimori-theme/releases/latest/download/omarchy-hoshimori-theme.tar.gz), extract the archive and open a terminal in the extracted folder. Run as your desktop user in Omarchy. If you have Hoshimori already, [add the engine alone](#enable-dynamic-wallpaper).

```bash
bash install.sh
omarchy theme set Hoshimori
```

For just the palette and four still wallpapers, use `bash install.sh --static` in place of the first command, or download the [static archive](https://github.com/K-Yamada-2002/omarchy-hoshimori-theme/releases/latest/download/hoshimori-static.tar.gz). The static archive includes its own installation instructions.

## Enable Dynamic Wallpaper

Already using the marketplace theme or Kasane 1.0? Download the [full release](https://github.com/K-Yamada-2002/omarchy-hoshimori-theme/releases/latest/download/omarchy-hoshimori-theme.tar.gz), extract it and run this in the extracted folder. This leaves the installed theme intact.

```bash
bash install.sh --engine-only
```

In the **Kasane** menu, select a row with the arrow keys and press Enter to edit it. Choose **Apply settings** to save, or **Cancel** to leave the file untouched. Select Hoshimori if it is not already active. Run `kasane setup` to return to the menu.

Kasane uses system Python 3.12+, Pillow 10.4+, Quickshell, systemd user services and Omarchy hooks. The menu uses `gum`. Without it, or with `--no-setup`, the installer keeps your settings or uses the offline Tokyo defaults. Tested on Omarchy 4.6.1.

## Set your sky

Edit `~/.config/kasane/location.toml`. The [sample settings](sky/location.toml) use Tokyo. Enter decimal degrees, positive north and east. The calendar uses your computer’s local time zone.

```toml
latitude = 35.6544
longitude = 139.7447
scene = "courtyard"
weather = "seasonal"
system_effects = true
clock = true
dynamic = true
```

Kasane refreshes the wallpaper every two minutes while Hoshimori is selected. The video samples every five minutes and compresses each hour to one second. The figures change pose at specific times. The Sun and Moon are enlarged for visibility and the sky is compressed near the zenith.

- The lower-right clock updates every minute. Set `clock = false` to hide it. Changes apply on the next refresh or with `systemctl --user start kasane.service`.
- The Quickshell layer (`kasane-layer.service`) fades between skies in 1.4 seconds. Position changes take 2.4 seconds and pass through an empty courtyard so the two poses never overlap. Weather changes take 4 seconds. Stopping the timer also stops the layer.
- Change `scene` to `"lake"` for a [quieter landscape](previews/kasane.jpg).
- [Seasons](previews/courtyard/calendar/seasons.jpg) and [festival days](previews/courtyard/calendar/events.jpg) work offline. Fixed weather options include clear, cloud, fog, rain and snow.
- Location is entered manually. Only `weather = "auto"` sends rounded coordinates (two decimals) and your connection IP to [Open-Meteo](https://open-meteo.com/en/terms). Weather data by Open-Meteo under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The free API is for non-commercial use.
- Set `system_effects = false` to turn off local lighting responses to load, battery, connectivity and idle state.

## Preview the sky

From the source directory, check the current sky or save a wallpaper without changing your desktop. Times without an offset use the system time zone. Kasane converts times with an offset to local time before choosing calendar events.

```bash
python3 -B sky/kasane.py --help
python3 -B sky/kasane.py status
python3 -B sky/kasane.py preview --config sky/location.toml --at 2026-12-24T21:45+09:00 --output /tmp/hoshimori.jpg
```

The status report gives azimuth clockwise from north, altitude above the horizon and the illuminated fraction of the Moon. Buildings and branches can hide a Moon that is above the horizon.

## Kasane commands

| Command | Result |
| --- | --- |
| `kasane setup` | Edit location, scene, dynamic sky, clock, weather and system effects. |
| `kasane status` | Show local Sun and Moon positions. |
| `kasane preview` | Render offline and open the result in your image viewer. |
| `kasane preview --at 2026-12-24T21:45+09:00 --output night.jpg` | Save a preview without changing your desktop. |
| `kasane refresh` | Redraw the active dynamic wallpaper now. |
| `kasane update --check` | Check the latest stable release on GitHub. |
| `kasane update` | Verify the release archive against GitHub’s SHA-256 digest and upgrade only Kasane. |
| `kasane uninstall` | Confirm removal of the engine, hooks, services and command. Keep the theme, settings and cached images. |

The command lives at `~/.local/bin/kasane`. To use the clock with a static background, turn **Dynamic sky** off in `kasane setup` and leave **Desktop clock** on. Apply changes to `dynamic` made directly in TOML by reselecting Hoshimori. Updates contact GitHub only when requested.

## Making Hoshimori

The architecture, trees, lighting and sky are rendered in Python with Pillow. The character, cat and festival props use pre-generated AI artwork. No image generation runs on the desktop. [Art notes](ART.md) · [Data credits](#data-credits)

Run `python3 -B -m unittest discover -s tests` for the test suite. To reproduce the film on Linux, run `./timelapse.py` then `./trailer.sh` with FFmpeg, libx264, libwebp, drawtext, Fontconfig and Noto Serif CJK installed.

## Data credits

- [Astronomy Engine 2.1.19](https://pypi.org/project/astronomy-engine/2.1.19/) by Don Cross calculates celestial positions. [MIT license](sky/astronomy/LICENSE)
- [D3-Celestial](https://github.com/ofrohn/d3-celestial#data) by Olaf Frohn supplies 5,044 stars from XHIP (Anderson & Francis, 2012) and IAU-based constellation lines. [BSD license](sky/data/D3-Celestial-LICENSE)
- The lunar surface uses the LROC color map from the [NASA CGI Moon Kit](https://svs.gsfc.nasa.gov/4720/). Credit NASA/GSFC, Arizona State University and Ernie Wright.

## License

Original code and configuration are MIT licensed. Original visuals are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit **Hoshimori by Hoshimori contributors** and indicate changes. See [LICENSE](LICENSE) for third-party credits and terms.
