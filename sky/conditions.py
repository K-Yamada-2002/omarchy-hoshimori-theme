"""Optional weather and local desktop readings. No network on the default path."""
import json
import os
from pathlib import Path
import subprocess
import time
from urllib.request import urlopen
from hashlib import sha256

WEATHER = ('seasonal','clear','cloud','fog','rain','snow')


def forecast(code):
    if code in (45,48):
        return 'fog'
    if 71 <= code <= 77 or code in (85,86):
        return 'snow'
    if code >= 51:
        return 'rain'
    return 'cloud' if code in (2,3) else 'clear'


def weather(settings, cache):
    mode = settings.get('weather','seasonal')
    if mode in WEATHER:
        return mode
    if mode != 'auto':
        raise ValueError("Set weather to auto or one of the following values: " + ', '.join(WEATHER))
    query = 'latitude=%.2f&longitude=%.2f' % (settings['latitude'],settings['longitude'])
    tag = sha256(query.encode()).hexdigest()[:16]
    file = cache / ('forecast-' + tag)
    try:
        saved = json.loads(file.read_text())
        age = time.time()-file.stat().st_mtime
        if 0 <= age < 1800 and saved in WEATHER:
            return saved
    except (OSError,ValueError):
        pass
    result = 'seasonal'
    try:
        url = 'https://api.open-meteo.com/v1/forecast?' + query + '&current=weather_code'
        with urlopen(url, timeout=4) as response:
            result = forecast(int(json.load(response)['current']['weather_code']))
    except (OSError,ValueError,KeyError,TypeError,OverflowError):
        pass
    cache.mkdir(parents=True, mode=0o700, exist_ok=True)
    file.write_text(json.dumps(result))
    return result


def readings():
    def cpu():
        fields = list(map(int,Path('/proc/stat').read_text().splitlines()[0].split()[1:9]))
        return sum(fields),sum(fields[3:5])

    state = set()
    try:
        total,idle = cpu()
        time.sleep(.18)
        t,i = cpu()
        if t > total and (i-idle)/(t-total) < .2:
            state.add('busy')
    except (OSError,ValueError):
        pass
    try:
        links = [p for p in Path('/sys/class/net').iterdir() if p.name!='lo']
        if links and all((p/'operstate').read_text().strip() in ('down','lowerlayerdown') for p in links):
            state.add('offline')
    except OSError:
        pass
    for bat in Path('/sys/class/power_supply').glob('*'):
        try:
            if (bat/'type').read_text().strip()!='Battery':
                continue
            status = (bat/'status').read_text().strip()
            if status=='Charging':
                state.add('charging')
            if status=='Discharging' and int((bat/'capacity').read_text())<=20:
                state.add('low')
        except (OSError,ValueError):
            continue
    try:
        cmd = ['loginctl','show-session',os.getenv('XDG_SESSION_ID') or 'auto','-p','IdleHint','--value']
        if subprocess.run(cmd,capture_output=True,text=True,timeout=1).stdout.strip()=='yes':
            state.add('idle')
    except (OSError,subprocess.TimeoutExpired):
        pass
    return state
