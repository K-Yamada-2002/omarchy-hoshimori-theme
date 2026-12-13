import sys
from datetime import datetime
from pathlib import Path
import unittest
from unittest.mock import patch
from PIL import Image, ImageChops

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sky"))
import transition
from ephemeris import Sky
from render import render, SIZE


def at(minute):
    return Sky(datetime.fromisoformat(f"2026-12-24T17:{minute:02}+09:00"),35.6544,139.7447)


class TransitionTest(unittest.TestCase):
    def test_clock(self):
        self.assertTrue(transition.clock_setting({}))
        self.assertFalse(transition.clock_setting({"clock": False}))
        with self.assertRaises(ValueError):
            transition.clock_setting({"clock": "false"})

    def test_dusk_change(self):
        a,b,c = [transition.describe(at(m),"courtyard","seasonal") for m in (2,4,6)]
        self.assertEqual(transition.plan(a,b), (False,1400))
        self.assertEqual(transition.plan(b,c), (True,2400))
        self.assertEqual(transition.plan({},c), (True,2400))
        rain = transition.describe(at(6),"courtyard","rain")
        self.assertEqual(transition.plan(c,rain), (True,4000))
        self.assertEqual(transition.plan(c,dict(c,weather="fog")), (False,4000))

    def test_no_figures_in_bridge(self):
        sky = at(6)
        empty = Image.new("RGB", SIZE)
        scene = render(sky,"courtyard",empty_scene=empty)
        with patch("render.draw_cat"),patch("render.draw_attendant"):
            reference = render(sky,"courtyard")
        self.assertIsNone(ImageChops.difference(empty,reference).getbbox())
        self.assertIsNotNone(ImageChops.difference(empty,scene).getbbox())
