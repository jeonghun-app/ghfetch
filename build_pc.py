import sys, json, hashlib, base64, zlib, struct
d = json.load(open(sys.argv[1]))
X, Y = float(sys.argv[2]), float(sys.argv[3])
def solve(c):
    for n in range(1 << 20):
        if int(hashlib.sha256((str(n)+c).encode()).hexdigest()[:4], 16) < 2:
            return n
ns = [solve(c) for c in d['challenges']]
def wy(arr):
    if not arr: return [0]
    t = arr[0]; n = 1; r = [t]; i = []
    for s in arr[1:]:
        if s == t:
            if len(r) > 1 or len(r) >= 32767:
                r.pop(); i.append(-len(r)); i.extend(r); r = []
            n += 1
        else:
            if n > 1 or n >= 32767:
                i.append(n); i.append(t); n = 1; r = [s]
            else:
                r.append(s)
        t = s
    if len(r) > 1:
        i.append(-len(r)); i.extend(r)
    else:
        i.append(n); i.append(t)
    i.append(0)
    return i
ans_x, ans_y = X + 0.25, Y - 0.5
sx, sy = 32.25, 33.0
ex, ey = ans_x + 32.25, ans_y + 83
N = 24
xs, ys, btns, el = [], [], [], []
t0 = 1500.0
for j in range(N + 1):
    t = j / N; ease = t * t * (3 - 2 * t)
    xs.append(int(round(sx + (ex - sx) * ease)))
    ys.append(int(round(sy + (ey - sy) * ease)))
    btns.append(1)
    el.append(int(t0 + j * 45))
xd = [xs[0]] + xs + [xs[-1]]
yd = [ys[0]] + ys + [ys[-1]]
bd = [0] + btns + [0]
ed = [int(t0 - 60)] + el + [int(t0 + (N + 1) * 45)]
data = []
for sec in (xd, yd, bd, ed, [370, 400]):
    data.extend(wy(sec))
raw = struct.pack('<%dh' % len(data), *data)
comp = zlib.compressobj(6, zlib.DEFLATED, 15)
out = bytearray(comp.compress(raw) + comp.flush())
out[0] ^= 150; out[1] ^= 181
cd = base64.b64encode(bytes(out)).decode()
pc = {
  "x": ans_x, "y": ans_y,
  "answers": ns,
  "clientData": cd,
  "pieceLoadElapsedMs": 180, "bgLoadElapsedMs": 420, "challengeLoadElapsedMs": 60,
  "solveChallengeMs": int(t0 - 600), "powElapsedMs": 950,
}
print(json.dumps(pc, separators=(',', ':')))
