import sys
import unittest
from datetime import date,datetime
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"sky"))
from attendant import arrangement
from ephemeris import Sky
from ritual import festival,season
from conditions import weather
from render import render
from PIL import Image, ImageChops
from precinct import holiday
from attendant import draw_cat


def local(instant):
    return Sky(datetime.fromisoformat("2026-"+instant+"+09:00"),35.65,139.74)


class CalendarTest(unittest.TestCase):
    def test_calendar(self):
        self.assertEqual(festival(date(2026,9,25)), 'moon')
        self.assertIsNone(festival(date(2026,9,26)))
        self.assertEqual(festival(date(2026,7,7)), 'stars')
        self.assertEqual(season(local('04-13T11:00')), 'spring')

    def test_bench(self):
        poses=set()
        for i in range(1,15):
            sky=local(f'07-{i:02}T12:00')
            pose,x,y,h=arrangement(sky)
            poses.add(pose)
            if pose in ('pet','summer'):
                self.assertEqual((x,y),(1515,809))
            self.assertEqual(arrangement(sky,'rain')[0],'umbrella')
            self.assertEqual(arrangement(sky,'snow')[0],'winter')
        self.assertTrue({'pet','summer'}.issubset(poses))
        self.assertEqual(arrangement(local('03-21T02:00'))[0],'rest')

    def test_offering_stays_on_landing(self):
        base = Image.new("RGB", (1920,1080))
        frame = base.copy()
        holiday(frame, "moon", .1)
        left,top,right,bottom = ImageChops.difference(frame,base).getbbox()
        self.assertTrue(845 <= left < right <= 903)
        self.assertTrue(649 <= top < bottom <= 745)

    def test_shelter_and_kadomatsu(self):
        sky = local("01-01T16:21")
        for weather in ("seasonal","snow","rain"):
            pose,x,y,h = arrangement(sky,weather)
            self.assertLess(x+h//2, 1415)
        for weather in ("rain","snow"):
            frame = Image.new("RGB",(1920,1080))
            draw_cat(frame,sky,weather)
            l,t,r,b = frame.getbbox()
            self.assertTrue(1450 <= l < r <= 1590)
            self.assertTrue(750 <= t < b <= 814)

    def test_network_opt_in(self):
        with TemporaryDirectory() as temp, patch("conditions.urlopen") as get:
            cache=Path(temp)
            self.assertEqual(weather({},cache),'seasonal')
            get.assert_not_called()
            get.return_value=BytesIO(b'{"current":{"weather_code":63}}')
            cfg=dict(weather='auto',latitude=34.654,longitude=135.783)
            self.assertEqual(weather(cfg,cache),'rain')
            self.assertEqual(weather(cfg,cache),'rain')
            get.assert_called_once()
            self.assertIn('latitude=34.65&longitude=135.78',get.call_args.args[0])
            get.side_effect=TimeoutError()
            self.assertEqual(weather(dict(cfg,latitude=25),cache),'seasonal')

    def test_machine(self):
        sky=local('12-24T23:00')
        base=render(sky,'courtyard')
        for state in ('busy','offline','charging','low','idle'):
            other=render(sky,'courtyard',state={state})
            self.assertIsNotNone(ImageChops.difference(base,other).getbbox(),state)
