# The art of Hoshimori

[日本語](ART.ja.md) · [Installation and settings](README.md)

Hoshimori looks through a timber gate toward 星守宮, a fictional shrine at the edge of a high-rise district. The gate and hall share a center line. A large branch reaches in from the upper right, leaving more open sky on the left.

## Drawing the shrine

[The courtyard renderer](courtyard.py) combines details from several real shrines. The depth and scale of each building suit a frontal view on a widescreen desktop.

- **Worship hall.** The [Setagaya record of Higashi-Tamagawa Shrine](https://www.city.setagaya.lg.jp/02059/3412.html) and [photographs of the buildings](https://tesshow.jp/setagaya/shrine_etamagawa_etamagawa.html) informed the three-bay facade and projecting one-bay porch. A small triangular gable rises from the main hip-and-gable roof. A curved gable marks the porch below it. The inner sanctuary lies out of sight behind the hall.
- **Torii.** Following the [JAANUS description of a Myōjin torii](https://projects.mcah.columbia.edu/jaanus/record/myojintorii), the posts lean slightly inward. The two upper beams curve upward at the ends. A straight crossbeam passes through the posts, with wedges at the joints and a short support beneath the upper beams. In the drawing, the gap between the post bases and the height to the underside of the crossbeam both measure 562 pixels.
- **Bell.** The bell and its rope hang above the offering box at the center of the hall. See the [Association of Shinto Shrines on shrine bells](https://www.jinjahoncho.or.jp/omairi/suzu/).
- **Guardians.** Facing the shrine, the open-mouthed guardian sits on the right of the approach and the closed-mouthed one on the left. See [Mizunami City’s guide to komainu](https://www.city.mizunami.lg.jp/kankou_bunka/bunkazai/1001297/1002413.html).

The vermilion circuits at the feet of the posts, the crimson glow inside the stone lanterns and the high-rise skyline belong to Hoshimori. Light behind the lattice doors and reflections on the paving change with the altitude of the Sun.

### The plaque and crest

[The lettering code](hoshimori.py) defines the path and width of each brushstroke in 星守宮. Two metal rims frame a black plaque with clipped corners. A thin gold highlight catches the top edges of the letters. Chips in the gilding and streaks of rain stay in the same places throughout the day.

The plaque ends at the lower edge of the crossbeam and shares the diffuse light on the timber. Farther back, eight rays surround a diamond-shaped opening in the metal crest on the hall. Drawing the crest with the building lets the same haze soften their edges. Smaller versions appear behind the lantern grilles. [Compare the daylight views, before and after](previews/courtyard/depth.png).

### Branches and shadows

[The canopy renderer](canopy.py) reuses a fixed random seed for branches and fallen leaves. Their positions stay consistent as the light changes, so the same leaves obscure the moving stars. The bottom row of the [composition study](previews/courtyard/canopy/compare.jpg) shows the chosen arrangement.

## A day in the courtyard

The [shrine maiden](sky/attendant.py) sweeps, tends a lantern or watches the sky according to the [calendar and season](sky/ritual.py). Below a solar altitude of −6° the scene is in its night phase. Day begins at 15°. Between those angles, the direction of the Sun’s motion distinguishes dawn from dusk.

The [sweeping](sky/courtyard/miko-sweep.png) and [stargazing](sky/courtyard/miko-gaze.png) poses, other character poses, black cat and festival decorations are pre-generated AI artwork with transparent backgrounds. The desktop uses the amber-eyed cat from its own sheet. Kasane adds warm light along the side of the figure facing the hall and breaks up the reflection at the paving joints. When a pose changes, the old figure fades out completely before the next one appears.

### The gallery and festivals

The bench, its legs and the cushion on the right share the paving’s vanishing point near the center of the image at y = 701. The [bench study](previews/courtyard/seat-comparison.png) shows the revised perspective below the original.

The New Year pine arrangements and Tanabata bamboo cast small shadows and reflections. New Year’s Eve lanterns hang clear of the stone lanterns. See the [festival study](previews/courtyard/calendar/event-comparison.png), with the revised scenes on the right.

For the harvest moon, the [offering stand](previews/courtyard/calendar/moon-haiden-detail.png) sits under the eaves to the left of the offering box. [Tenkawa Shrine’s festival calendar](https://www.tenkawa-jinja.or.jp/saitenshinji) inspired the offerings of rice dumplings and pampas grass. The stand and its placement are specific to Hoshimori.

At dusk on New Year’s Day and in rain or snow, the maiden moves left to keep the decorations and bench in view. The cat retreats to the sheltered bench in bad weather and late at night. [See four scenes together](previews/courtyard/calendar/review.jpg).

## The lakeside scene

[The landscape renderer](landscape.py) draws the mountains, lake, pines, pagoda, city, gate and lanterns from scratch. It layers noise at several scales for clouds and fog, recursively subdivides the ridgelines and shifts each scan line of the reflected landscape to suggest ripples. Wood grain and shading give the round gate posts their shape.

Both scenes use four aligned views for dawn, day, dusk and night. [The sky renderer](sky/render.py) reuses the images and a mask at each refresh. The [lake mask](sky/data/sky-mask.png), for example, keeps celestial bodies behind the hills and gate. The Moon uses a NASA surface map. See the [data credits](README.md#data-credits).

## Rebuilding the artwork

The packaged images are ready to use. Run these commands from the source directory only when you want to regenerate the backgrounds and masks. The courtyard needs Noto Serif CJK Bold for the inscriptions.

```bash
/usr/bin/python3 -B courtyard.py
/usr/bin/python3 -B landscape.py
```

To preview the lake without changing your desktop, run

```bash
python3 -B sky/kasane.py preview --scene lake --at 2026-12-24T20:00+09:00 --output /tmp/kasane-night.jpg
```

Run `bash refresh-gallery.sh` to rebuild the four courtyard wallpapers and theme preview. Run `bash gallery.sh` for seasonal and festival studies. These scripts use ImageMagick. The theme preview also uses the Omarchy CLI.
