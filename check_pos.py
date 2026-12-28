import sys, numpy as np
from PIL import Image
bgp, pzp = sys.argv[1], sys.argv[2]
bg = np.asarray(Image.open(bgp).convert('RGBA')).astype(np.float64)
pz = np.asarray(Image.open(pzp).convert('RGBA')).astype(np.float64)
B = bg[:, :, :3]; A = pz[:, :, :3]
MB = pz[:, :, 3] > 100
M = MB.astype(np.float64)
h, w = A.shape[:2]; H, W = B.shape[:2]
lum = lambda I: 0.299 * I[:, :, 0] + 0.587 * I[:, :, 1] + 0.114 * I[:, :, 2]
Bl = lum(B); Al = lum(A)

def fftcorr(img, k):
    k = k[::-1, ::-1]
    ny = img.shape[0] + k.shape[0] - 1
    nx = img.shape[1] + k.shape[1] - 1
    c = np.fft.irfft2(np.fft.rfft2(img, (ny, nx)) * np.fft.rfft2(k, (ny, nx)), (ny, nx))
    return c[k.shape[0]-1:img.shape[0], k.shape[1]-1:img.shape[1]]

Bsum2 = fftcorr(Bl * Bl, M)
C = fftcorr(Bl, Al * M)
n = M.sum()
mse = (((Al * Al)[MB].sum() + Bsum2 - 2 * C) / n)
Y, X = [int(v) for v in np.unravel_index(int(np.argmin(mse)), mse.shape)]

def mae_at(x, y):
    if x < 0 or y < 0 or x + w > W or y + h > H: return 1e9
    return float(np.abs(Al[MB] - Bl[y:y+h, x:x+w][MB]).mean())
mae = mae_at(X, Y)

def r2fit(x, y):
    if x < 0 or y < 0 or x + w > W or y + h > H: return -1.0
    b = B[y:y+h, x:x+w][MB].T
    a = A[MB].T
    out = []
    for c in range(3):
        Xc = np.vstack([b, np.ones(b.shape[1])]).T
        coef, *_ = np.linalg.lstsq(Xc, a[c], rcond=None)
        pred = Xc @ coef
        out.append(1 - ((a[c]-pred)**2).sum()/((a[c]-a[c].mean())**2).sum())
    return float(np.mean(out))

r2 = r2fit(X, Y)
others = [r2fit(x, y) for y in range(Y-8, Y+9, 4) for x in range(X-8, X+9, 4) if (x, y) != (X, Y)]
second = max(others) if others else 0.0
print(f"{X} {Y} {mae:.2f} {r2:.4f} {second:.4f}")
