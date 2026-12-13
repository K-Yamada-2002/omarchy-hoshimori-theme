from datetime import datetime
from pathlib import Path
import os
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PIL import Image, ImageChops

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sky"))
import kasane
from attendant import placement, arrangement
from ephemeris import Sky
from render import backdrop, render, SIZE


def tokyo(at):
    return Sky(datetime.fromisoformat("2026-" + at + "+09:00"), 35.6544, 139.7447)


class SkyTest(unittest.TestCase):
    def test_solar_motion(self):
        sunrise = tokyo("12-13T06:50")
        noon = tokyo("12-13T11:40")
        evening = tokyo("12-13T16:10")
        self.assertLess(sunrise.project(sunrise.sun)[0], 0.5)
        self.assertGreater(evening.project(evening.sun)[0], 0.5)
        self.assertAlmostEqual(noon.sun.alt, 31, delta=1)
        self.assertEqual(sunrise.blend()[0], "dawn")
        self.assertEqual(evening.blend()[0], "dusk")
        self.assertAlmostEqual(noon.blend()[2], 1)
        self.assertEqual(tokyo("12-13T23:00").blend()[2], 0)

    def test_same_instant_and_opposite_longitude(self):
        local = tokyo("12-13T12:00")
        utc = datetime.fromisoformat("2026-12-13T03:00Z")
        self.assertEqual(local.sun, Sky(utc, 35.6544, 139.7447).sun)
        self.assertLess(Sky(utc, 35.6544, -40.2553).sun.alt, 0)

    def test_sky_rotates(self):
        # Polaris remains close to the observer's latitude, Sirius rises.
        first, later = tokyo("12-13T21:00"), tokyo("12-13T23:00")
        self.assertAlmostEqual(first.star(37.9546, 89.2641).alt, 35.65, delta=1)
        self.assertGreater(later.star(101.287, -16.716).alt, first.star(101.287, -16.716).alt)

    def test_moon(self):
        crescent = tokyo("12-13T19:00")
        self.assertGreater(crescent.moon.alt, 0)
        self.assertLess(crescent.phase, 0.2)
        self.assertAlmostEqual(sum(i*i for i in crescent.light()), 1.0)
        self.assertLess(tokyo("12-13T21:00").moon.alt, 0)
        self.assertGreater(tokyo("12-24T20:00").phase, 0.99)

    def test_sky_only_above_horizon(self):
        for at in ("12-13T23:00", "06-21T12:00", "12-24T20:00"):
            with self.subTest(at=at):
                sky = tokyo(at)
                result = render(sky)
                self.assertEqual(result.size, SIZE)
                change = ImageChops.difference(result, backdrop(sky))
                self.assertIsNotNone(change.crop((0, 0, 1920, 460)).getbbox())
                self.assertIsNone(change.crop((0, 730, 1920, 835)).getbbox())

    def test_courtyard(self):
        sky = tokyo("12-24T21:45")
        night = render(sky, "courtyard")
        self.assertEqual(night.size, SIZE)
        self.assertNotEqual(night.getpixel((960, 850)), render(sky).getpixel((960, 850)))
        with self.assertRaises(ValueError):
            render(sky, "missing")

    def test_attendant_schedule(self):
        for when, phase in [('13T06:58', 'dawn'), ('13T11:42', 'day'),
                            ('13T16:12', 'dusk'), ('24T21:45', 'night')]:
            sky = tokyo("12-" + when)
            label, x, y, h = placement(sky)
            self.assertEqual(label, phase)
            pose,x,y,h = arrangement(sky)
            raw = render(sky, "courtyard", attendant=False)
            actual = render(sky, "courtyard")
            bbox = ImageChops.difference(raw, actual).getbbox()
            self.assertIsNotNone(bbox)
            self.assertTrue(x - h < bbox[0] < x < bbox[2] < x + h)
            self.assertGreaterEqual(bbox[1], y - h)
            self.assertGreater(bbox[3], y-5)

    def test_attendant_boundaries(self):
        from types import SimpleNamespace
        for rising, twilight in [(True, "dawn"), (False, "dusk")]:
            for alt, expected in [(-6.01, "night"), (-6, twilight),
                                  (14.99, twilight), (15, "day")]:
                sky = SimpleNamespace(sun=SimpleNamespace(alt=alt), rising=rising)
                self.assertEqual(placement(sky)[0], expected)

    def test_invalid_location(self):
        with TemporaryDirectory() as tmp:
            location = Path(tmp) / "location.toml"
            for lat in ("91", "true", "nan", "'abc'"):
                location.write_text(f"latitude={lat}\nlongitude=139.0\n")
                with self.assertRaises(ValueError):
                    kasane.get_sky(datetime.now().astimezone(), location)


class DesktopTest(unittest.TestCase):
    def test_publication_and_theme_change(self):
        frame = Image.new("RGB", (20, 10))
        with TemporaryDirectory() as tmp, patch.dict(os.environ, XDG_RUNTIME_DIR=tmp), \
                patch.object(kasane, "CURRENT", Path(tmp)), \
                patch.object(kasane, "FRAMES", Path(tmp) / "frames"), \
                patch("kasane.subprocess.run") as run:
            run.return_value.stdout = "ok\n"
            name = Path(tmp) / "theme.name"
            name.write_text("hoshimori\n")
            kasane.publish(frame)
            a = kasane.FRAMES / "sky-a.jpg"
            self.assertTrue(a.is_file())
            self.assertEqual(run.call_args.args[0][-2], str(a))
            (Path(tmp) / "background").symlink_to(a)
            kasane.publish(frame)
            self.assertTrue((kasane.FRAMES / "sky-b.jpg").is_file())
            self.assertEqual(len(list(kasane.FRAMES.iterdir())), 2)
            name.write_text("tokyo-night\n")
            kasane.publish(frame)
            self.assertEqual(run.call_count, 2)


if __name__ == "__main__":
    unittest.main()
