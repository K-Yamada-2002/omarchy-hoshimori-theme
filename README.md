# Hoshimori 星守

A dark Omarchy theme set in a shrine on the edge of a city. Vermilion and crimson pick out the gate, the lanterns and the focused window.

[日本語](README.ja.md) · [24 seconds in Tokyo](media/hoshimori-24h.mp4) · [Four desktop views](previews/courtyard/desktop/all.jpg)

![Hoshimori in Tokyo on 24 December 2026, one hour per second](media/day.webp)

Watch the moon slip behind the gate. **Kasane**, the optional wallpaper engine, calculates the Sun, Moon, lunar phase and stars for your coordinates. The android shrine maiden and a black cat follow their own daily routines. In winter, look for the lamp at dusk.

## Install

Download the source archive, extract it and open a terminal in its top level. Run these commands as your desktop user in Omarchy. Choose one installation path.

**Static** · Four 1920×1080 wallpapers and the theme. No scheduled tasks.

```bash
bash install.sh --static
omarchy theme set Hoshimori
```

**Dynamic** · Theme plus Kasane. Requires system Python 3.12+, Pillow 10.4+, Quickshell (`qs`), systemd user services and Omarchy hooks. Tested on Omarchy 4.6.1.

```bash
bash install.sh
omarchy theme set Hoshimori
```

Already installed Hoshimori through Omarchy? Run `bash install.sh --engine-only` from the full source archive. The marketplace theme alone does not install Kasane. The installer leaves existing location settings intact.

## Set your sky

Edit `~/.config/kasane/location.toml`. The [sample settings](sky/location.toml) use Tokyo. Enter decimal degrees, positive north and east. The calendar uses your computer’s local time zone.

```toml
latitude = 35.6544
longitude = 139.7447
scene = "courtyard"
weather = "seasonal"
system_effects = true
clock = true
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

## Controls

```bash
systemctl --user start kasane.service
systemctl --user stop kasane.timer
systemctl --user start kasane.timer
```

Stopping the timer pauses automatic updates until the next theme selection or login. To keep the static theme permanently, remove only the two Kasane hooks at `~/.config/omarchy/hooks/{theme-set,post-boot}.d/50-kasane` and stop the timer. The engine lives in `~/.local/share/kasane`, its generated images in `~/.local/state/kasane` and its service and timer in `~/.config/systemd/user`.

## Making Hoshimori

The architecture, trees, lighting and sky are rendered in Python with Pillow. The character, cat and festival props use pre-generated AI artwork. No image generation runs on the desktop. [Art notes](ART.md) · [Data credits](#data-credits)

Run `python3 -B -m unittest discover -s tests` for the test suite. To reproduce the film on Linux, run `./timelapse.py` then `./trailer.sh` with FFmpeg, libx264, libwebp, drawtext, Fontconfig and Noto Serif CJK installed.

## Data credits

- [Astronomy Engine 2.1.19](https://pypi.org/project/astronomy-engine/2.1.19/) by Don Cross calculates celestial positions. [MIT license](sky/astronomy/LICENSE)
- [D3-Celestial](https://github.com/ofrohn/d3-celestial#data) by Olaf Frohn supplies 5,044 stars from XHIP (Anderson & Francis, 2012) and IAU-based constellation lines. [BSD license](sky/data/D3-Celestial-LICENSE)
- The lunar surface uses the LROC color map from the [NASA CGI Moon Kit](https://svs.gsfc.nasa.gov/4720/). Credit NASA/GSFC, Arizona State University and Ernie Wright.

## License

Original code and configuration are MIT licensed. Original visuals are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit **Hoshimori by Hoshimori contributors** and indicate changes. See [LICENSE](LICENSE) for third-party credits and terms.
