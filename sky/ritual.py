"""Local calendar and deterministic daily choices for Hoshimori."""
from datetime import timezone, timedelta
from functools import lru_cache
import astronomy as astro

@lru_cache(maxsize=12)
def harvest(year):
    # Fifteenth civil day of the lunation containing the equinox, in Japan.
    autumn = astro.Seasons(year).sep_equinox
    new = astro.SearchMoonPhase(0,autumn.AddDays(1),-32)
    def jst(t):
        return t.Utc().replace(tzinfo=timezone.utc).astimezone(timezone(timedelta(hours=9))).date()
    if jst(new)>jst(autumn):
        new = astro.SearchMoonPhase(0,new.AddDays(-1),-32)
    return jst(new)+timedelta(days=14)


def festival(date):
    if date.month in (9,10) and date==harvest(date.year):
        return 'moon'
    return {(1,1):'newyear',(7,7):'stars',(12,31):'eve'}.get((date.month,date.day))


def season(sky):
    m = sky.when.month + (6 if sky.observer.latitude < 0 else 0)
    return ('winter','spring','summer','autumn')[m//3%4]


def activity(sky,phase,weather):
    date = sky.when.date()
    variant = date.toordinal()
    event = festival(date)
    if phase=='night' and sky.when.hour in (1,2,3) and not event:
        return 'rest'
    if weather=='rain':
        return 'umbrella'
    if event=='newyear' or weather=='snow':
        return 'winter'
    if phase=='night':
        return 'lamp' if event=='eve' else 'gaze'
    if phase=='dawn':
        return 'bow' if variant%2==0 else 'sweep'
    if phase=='dusk':
        return ('lamp','gaze','lamp','ear')[variant%4]
    return ('pet','sweep',season(sky),'ear','pet',season(sky),'sweep')[variant%7].replace('autumn','sweep')
