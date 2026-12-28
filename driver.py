import json, urllib.request, urllib.parse, urllib.error, subprocess
cfg = json.load(open('reqs.json'))
UA = cfg['UA']
API = 'https://account-api.proton.me/captcha/v1/api'
T = cfg['T']
H = {
  'user-agent': UA, 'accept': '*/*', 'accept-language': 'en-US',
  'sec-ch-ua': '"Not:A-Brand";v="8", "Chromium";v="156"', 'sec-ch-ua-mobile': '?0',
  'sec-ch-ua-platform': '"Linux"', 'cookie': cfg['cookies'],
  'referer': cfg['referer'],
}
def get(path, extra=None, binary=False):
    h = dict(H)
    if extra: h.update(extra)
    try:
        with urllib.request.urlopen(urllib.request.Request(API + path, headers=h), timeout=30) as r:
            d = r.read()
            return r.status, (d if binary else d.decode('utf8', 'replace')), dict(r.headers)
    except urllib.error.HTTPError as e:
        d = e.read()
        return e.code, (d if binary else d.decode('utf8', 'replace')), dict(e.headers)
out = {}
for attempt in range(1, 13):
    st, body, _ = get('/init?challengeType=2D&parentURL=' + urllib.parse.quote('https://account.proton.me/login') + '&displayedLang=en&supportedLangs=en-US,en&purpose=login&token=' + T)
    try:
        j = json.loads(body)
    except Exception:
        out['a%d' % attempt] = {'init_status': st, 'body': body[:300]}; continue
    if j.get('status') != 'initialized':
        out['a%d' % attempt] = {'init_status': st, 'body': body[:300]}; continue
    C = j['token']; contest = j['contestId']
    json.dump(j, open('init%d.json' % attempt, 'w'))
    _, bg, _ = get('/bg?token=' + C, binary=True); open('bg%d.png' % attempt, 'wb').write(bg)
    _, pz, _ = get('/puzzle?token=' + C, binary=True); open('pz%d.png' % attempt, 'wb').write(pz)
    r = subprocess.run(['python3', 'check_pos.py', 'bg%d.png' % attempt, 'pz%d.png' % attempt], capture_output=True, text=True)
    pos = r.stdout.split()
    X, Y = pos[0], pos[1]
    mae, r2 = float(pos[2]), float(pos[3])
    rec = {'C': C, 'contest': contest, 'X': int(X), 'Y': int(Y), 'mae': mae, 'r2': r2}
    if mae > 35 or r2 < 0.22:
        out['a%d' % attempt] = dict(rec, skip='gate', stderr=r.stderr[-200:]); continue
    r = subprocess.run(['python3', 'build_pc.py', 'init%d.json' % attempt, X, Y], capture_output=True, text=True)
    open('pc0%d.json' % attempt, 'w').write(r.stdout)
    r = subprocess.run(['python3', 'b2_pow.py', 'init%d.json' % attempt, 'pc0%d.json' % attempt], capture_output=True, text=True)
    stv, vb, hv = get('/validate?token=' + C + '&contestId=' + contest + '&purpose=login', extra={'pcaptcha': r.stdout.strip()})
    rec.update(validate_status=stv, validate_body=vb[:300],
               set_cookie=hv.get('set-cookie', '')[:200])
    out['a%d' % attempt] = rec
    break
json.dump(out, open('out.json', 'w'), indent=1)
print(json.dumps(out, indent=1)[:2500])
print('EGRESS', urllib.request.urlopen('https://api.ipify.org', timeout=15).read().decode())
