#!/usr/bin/env python3
"""Tarik lari dari Garmin Personal API dan tulis data/garmin.json.

Kunci dibaca dari variabel lingkungan GARMIN_API_KEY (GitHub secret). Tidak pernah dicetak.
Memakai hanya library standar, kecuali fitdecode untuk membaca file FIT.
"""
import io, json, os, sys, time, zipfile, urllib.request, urllib.error, urllib.parse
from datetime import datetime, timedelta

HOST = 'https://personal.connectapi.garmin.com'
TOKEN_URL = HOST + '/personalapitoken-service/personal-api/personal-api-key/token'
OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'garmin.json')
ZLO = [0, 154, 169, 177, 189]  # batas bawah zona Garmin pengguna (Z1..Z5)
DAYS = int(os.environ.get('SYNC_DAYS', '21'))


def call(url, method='GET', headers=None, raw=False):
    req = urllib.request.Request(url, method=method, headers=headers or {})
    for i in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                b = r.read()
                return b if raw else b.decode()
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and i < 2:
                time.sleep(2 * (i + 1)); continue
            raise RuntimeError(f'HTTP {e.code} untuk {urllib.parse.urlsplit(url).path}') from None


def token():
    key = os.environ.get('GARMIN_API_KEY', '').strip()
    if not key:
        sys.exit('GARMIN_API_KEY belum diisi sebagai secret repo.')
    t = call(TOKEN_URL, 'POST', {'Authorization': f'ApiKey {key}'}).strip()
    if t.startswith('{'):
        j = json.loads(t); t = j.get('access_token') or j.get('token') or ''
    if not t:
        sys.exit('Penukaran kunci gagal: token kosong.')
    return t


def get_json(path, tok):
    return json.loads(call(HOST + path, headers={'Authorization': f'Bearer {tok}', 'Accept': 'application/json'}))


def fit_from(bytes_):
    if bytes_[:2] == b'PK':
        z = zipfile.ZipFile(io.BytesIO(bytes_))
        n = next((x for x in z.namelist() if x.lower().endswith('.fit')), None)
        return z.read(n) if n else None
    return bytes_


def parse_fit(b):
    import fitdecode
    recs, laps, sess = [], [], {}
    with fitdecode.FitReader(io.BytesIO(b)) as fr:
        for f in fr:
            if not isinstance(f, fitdecode.FitDataMessage): continue
            if f.name == 'record': recs.append({k.name: k.value for k in f.fields if k.value is not None})
            elif f.name == 'lap': laps.append({k.name: k.value for k in f.fields if k.value is not None})
            elif f.name == 'session': sess = {k.name: k.value for k in f.fields if k.value is not None}
    return recs, laps, sess


def zone_secs(recs):
    z = [0] * 5
    prev = None
    for r in recs:
        t, hr = r.get('timestamp'), r.get('heart_rate')
        if prev and t and hr:
            dt = min((t - prev).total_seconds(), 10)
            i = max(j for j, lo in enumerate(ZLO) if hr >= lo) if hr >= ZLO[0] else 0
            z[i] += dt
        prev = t
    return [round(x) for x in z]


def build(act, fit):
    km = round((act.get('distance') or 0) / 1000, 2)
    sec = round(act.get('duration') or 0)
    o = {
        'date': (act.get('startTimeLocal') or '').replace(' ', 'T')[:19],
        'title': act.get('activityName') or 'Lari',
        'distanceKm': km, 'durationSec': sec,
        'avgHr': act.get('averageHR') and round(act['averageHR']), 'maxHr': act.get('maxHR') and round(act['maxHR']),
        'calories': act.get('calories') and round(act['calories']),
        'elevationGain': act.get('elevationGain') and round(act['elevationGain']),
        'avgPower': act.get('avgPower') and round(act['avgPower']),
        'trainingEffect': act.get('aerobicTrainingEffect'),
        'cadence': act.get('averageRunningCadenceInStepsPerMinute') and round(act['averageRunningCadenceInStepsPerMinute']),
    }
    if fit:
        recs, laps, s = parse_fit(fit)
        g = lambda k: s.get(k)
        if g('avg_vertical_ratio'): o['verticalRatio'] = round(g('avg_vertical_ratio'), 1)
        if g('avg_vertical_oscillation'): o['verticalOscillation'] = round(g('avg_vertical_oscillation') / 10, 1)
        if g('avg_stance_time'): o['gct'] = round(g('avg_stance_time'))
        if g('avg_step_length'): o['strideLength'] = round(g('avg_step_length') / 1000, 2)
        o['zonesSec'] = zone_secs(recs)
        o['laps'] = [{'km': round((l.get('total_distance') or 0) / 1000, 2),
                      'pace': round((l.get('total_timer_time') or 0) / ((l.get('total_distance') or 1) / 1000)),
                      'hr': l.get('avg_heart_rate'), 'maxHr': l.get('max_heart_rate')} for l in laps if l.get('total_distance')]
    return {k: v for k, v in o.items() if v not in (None, 0, [])}


def main():
    tok = token()
    start = (datetime.now() - timedelta(days=DAYS)).strftime('%Y-%m-%d')
    q = urllib.parse.urlencode({'start': 0, 'limit': 50, 'startDate': start, 'activityType': 'running'})
    lst = get_json('/activitylist-service/activities/search/activities?' + q, tok)
    lst = lst if isinstance(lst, list) else lst.get('activities', [])
    print(f'{len(lst)} lari sejak {start}')
    try:
        old = json.load(open(OUT)).get('activities', [])
    except Exception:
        old = []
    by = {a['date'][:16]: a for a in old}
    for a in lst:
        aid = a.get('activityId')
        fit = None
        try:
            fit = fit_from(call(f'{HOST}/download-service/files/activity/{aid}', headers={'Authorization': f'Bearer {tok}'}, raw=True))
        except Exception as e:
            print('FIT dilewati:', e)
        try:
            row = build(a, fit)
        except Exception as e:
            print('Baris dilewati:', type(e).__name__, e); continue
        if row.get('date') and row.get('distanceKm'):
            by[row['date'][:16]] = {**by.get(row['date'][:16], {}), **row}
    out = sorted(by.values(), key=lambda r: r['date'])
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({'updated': datetime.utcnow().isoformat(timespec='seconds') + 'Z', 'activities': out}, open(OUT, 'w'), ensure_ascii=False, indent=1)
    print('Tersimpan', len(out), 'lari')


if __name__ == '__main__':
    main()
# sinkron dipicu ulang 2026-12-13T00:20:54Z
# sinkron dipicu ulang 2026-12-19T00:05:58Z
