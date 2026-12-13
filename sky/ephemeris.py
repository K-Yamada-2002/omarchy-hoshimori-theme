"""Apparent topocentric positions and a wide-angle view toward the equator."""
from dataclasses import dataclass
from datetime import UTC, datetime
from functools import lru_cache
from math import atan2, cos, degrees, hypot, radians, sin, sqrt

import astronomy as astro


@dataclass(frozen=True)
class Position:
    az: float  # clockwise from north
    alt: float


def smooth(low, high, value):
    t = min(1.0, max(0.0, (value - low) / (high - low)))
    return t * t * (3 - 2 * t)


class Sky:
    def __init__(self, when: datetime, latitude: float, longitude: float):
        if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
            raise ValueError("Latitude must be between -90 and 90 degrees and longitude between -180 and 180 degrees.")
        if when.tzinfo is None:
            raise ValueError("Sky calculations require a time zone.")
        utc = when.astimezone(UTC)
        self.when = when
        self.time = astro.Time.Make(utc.year, utc.month, utc.day, utc.hour, utc.minute,
                                    utc.second + utc.microsecond / 1e6)
        self.observer = astro.Observer(latitude, longitude, 0)
        self.facing = 180 if latitude >= 0 else 0
        self.rotation = astro.Rotation_EQJ_HOR(self.time, self.observer)
        self.sun = self.body(astro.Body.Sun)
        self.moon = self.body(astro.Body.Moon)
        self.phase = astro.Illumination(astro.Body.Moon, self.time).phase_fraction
        # Use the local solar motion, including at latitudes with midnight sun.
        self.rising = self.body(astro.Body.Sun, self.time.AddDays(1 / 1440)).alt > self.sun.alt

    def body(self, body, time=None):
        time = time or self.time
        eq = astro.Equator(body, time, self.observer, ofdate=True, aberration=True)
        hor = astro.Horizon(time, self.observer, eq.ra, eq.dec, astro.Refraction.Normal)
        return Position(hor.azimuth, hor.altitude)

    @lru_cache(maxsize=7000)
    def star(self, ra, dec):
        equator = astro.VectorFromSphere(astro.Spherical(dec, ra, 1), self.time)
        local = astro.RotateVector(self.rotation, equator)
        hor = astro.HorizonFromVector(local, astro.Refraction.Normal)
        return Position(hor.lon, hor.lat)

    def light(self):
        """Direction of the Sun in the Moon's local tangent plane, plus phase."""
        sun, moon = self.sun, self.moon
        da = radians(sun.az - moon.az)
        a, b = radians(sun.alt), radians(moon.alt)
        right = cos(a) * sin(da)
        down = cos(a) * sin(b) * cos(da) - sin(a) * cos(b)
        front = 2 * self.phase - 1
        scale = sqrt(max(0, 1 - front**2)) / max(1e-12, hypot(right, down))
        return right * scale, down * scale, front

    def project(self, obj):
        # Azimuthal equidistant projection centred on the meridian at the horizon.
        # Gently compress the upper sky so that the zenith clears the panel.
        az, alt = radians(obj.az - self.facing), radians(obj.alt)
        u, v = cos(alt) * sin(az), sin(alt)
        r = hypot(u, v)
        angle = degrees(atan2(r, cos(alt) * cos(az)))
        scale = angle / max(r, 1e-12)
        x, y = u * scale, v * scale / 90
        return 0.5 + x / 282, 0.58 - 0.90 * y / (1 + 0.72 * abs(y))

    def blend(self):
        """Base art at solar midnight, first/last light, and daylight."""
        a = self.sun.alt
        twilight = "dawn" if self.rising else "dusk"
        if a < 0:
            return "night", twilight, smooth(-13, 0, a)
        return twilight, "day", smooth(0, 18, a)
