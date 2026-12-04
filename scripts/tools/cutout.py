"""Cut strain photos out of their studio backdrop -> transparent WebP.
Usage: python3 -I cutout.py <imgs.json> <site_root> <out_dir> [names...]"""
import json, os, sys
import cv2
import numpy as np
from scipy import ndimage as ndi

imgs_json, site_root, out_dir = sys.argv[1:4]
only = set(sys.argv[4:])
os.makedirs(out_dir, exist_ok=True)


XCUT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'xcuts.json')))


def cut(path, xcut=0):
    src = cv2.imread(path, cv2.IMREAD_COLOR)
    H0, W0 = src.shape[:2]
    s = 640 / max(H0, W0)
    img = cv2.resize(src, (int(W0 * s), int(H0 * s)), interpolation=cv2.INTER_AREA)
    h, w = img.shape[:2]
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    L = lab[..., 0] * 100 / 255
    a = lab[..., 1] - 128
    b = lab[..., 2] - 128

    # Backdrop estimate: bright, neutral, smooth. Grey-dilate to erase darker subjects, then blur.
    k = max(31, (min(h, w) // 5) | 1)
    bgL = cv2.dilate(L, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    bgL = cv2.GaussianBlur(bgL, (0, 0), k / 3)
    border = np.zeros((h, w), bool)
    border[:6], border[-6:], border[:, :6], border[:, -6:] = True, True, True, True
    ba, bb = np.median(a[border]), np.median(b[border])

    dL = bgL - L  # how much darker than the backdrop
    chroma = np.hypot(a - ba, b - bb)

    mask = np.full((h, w), cv2.GC_PR_BGD, np.uint8)
    prob_fg = (chroma > 9) | (dL > 22)
    sure_fg = (chroma > 16) & (dL > 14)
    sure_fg = cv2.erode(sure_fg.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    mask[prob_fg] = cv2.GC_PR_FGD
    mask[sure_fg] = cv2.GC_FGD
    mask[((dL < 5) & (chroma < 4)) | border] = cv2.GC_BGD

    bgm, fgm = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    cv2.grabCut(img, mask, None, bgm, fgm, 6, cv2.GC_INIT_WITH_MASK)
    fg = (mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD)

    # Texture gate: buds are dense with fine detail; packaging, shadows and backdrop are smooth.
    Lb = cv2.GaussianBlur(L, (0, 0), 1.0)
    mu = cv2.blur(Lb, (7, 7)); sd = np.sqrt(np.maximum(cv2.blur(Lb * Lb, (7, 7)) - mu * mu, 0))
    detail = (sd > 4.5).astype(np.float32)
    dense = cv2.blur(detail, (21, 21)) > 0.42
    dense = cv2.morphologyEx(dense.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    lblD, nD = ndi.label(dense)
    if nD:
        szD = ndi.sum(dense, lblD, range(1, nD + 1))
        dense = np.isin(lblD, [i + 1 for i, z in enumerate(szD) if z >= szD.max() * 0.08])
    dense = cv2.dilate(dense.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) > 0
    fg = fg & dense

    # Clean: open, keep big parts, fill holes.
    fg = cv2.morphologyEx(fg.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
    lbl, n = ndi.label(fg)
    if n:
        sizes = ndi.sum(fg, lbl, range(1, n + 1))
        keep = [i + 1 for i, sz in enumerate(sizes) if sz >= max(sizes.max() * 0.04, h * w * 0.0015)]
        fg = np.isin(lbl, keep)
    fg = ndi.binary_fill_holes(fg)

    # Full-res alpha with a soft, slightly pulled-in edge (kills backdrop halo).
    alpha = cv2.resize(fg.astype(np.float32), (W0, H0), interpolation=cv2.INTER_LINEAR)
    alpha = cv2.erode(alpha, np.ones((3, 3), np.uint8))
    alpha = cv2.GaussianBlur(alpha, (0, 0), 1.1)
    alpha = np.clip((alpha - 0.15) / 0.7, 0, 1)

    # ---- Full-resolution cleanup: carve out backdrop seen through gaps, trim pale fringes ----
    flab = cv2.cvtColor(src, cv2.COLOR_BGR2LAB).astype(np.float32)
    Lf = flab[..., 0] * 100 / 255
    cf = np.hypot(flab[..., 1] - 128 - ba, flab[..., 2] - 128 - bb)
    bgLf = cv2.resize(bgL, (W0, H0), interpolation=cv2.INTER_LINEAR)
    dLf = bgLf - Lf
    Lb2 = cv2.GaussianBlur(Lf, (0, 0), 0.8)
    mu2 = cv2.blur(Lb2, (5, 5)); sd2 = np.sqrt(np.maximum(cv2.blur(Lb2 * Lb2, (5, 5)) - mu2 * mu2, 0))
    cs = cv2.GaussianBlur(cf, (0, 0), 1.2)
    Lsm = cv2.GaussianBlur(Lf, (0, 0), 1.5)
    mu3 = cv2.blur(Lsm, (7, 7)); tex = np.sqrt(np.maximum(cv2.blur(Lsm * Lsm, (7, 7)) - mu3 * mu3, 0))
    kill = np.zeros((H0, W0), np.uint8)
    # (a) backdrop showing through: neutral and as bright as the backdrop
    bright = ((dLf < 4) & (cs < 6)).astype(np.uint8)
    lblB, nB = ndi.label(bright & (alpha > 0.2))
    if nB:
        szB = ndi.sum(np.ones_like(lblB), lblB, range(1, nB + 1))
        kill |= np.isin(lblB, [i + 1 for i, z in enumerate(szB) if z >= 15]).astype(np.uint8)
    # (c) shaded backdrop seen in gaps: colourless, mid-grey, very smooth
    gap = ((cs < 6) & (dLf > -3) & (dLf < 26) & (tex < 2.0)).astype(np.uint8)
    gap = cv2.morphologyEx(gap, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    lblG, nG = ndi.label(gap & (alpha > 0.2))
    if nG:
        szG = ndi.sum(np.ones_like(lblG), lblG, range(1, nG + 1))
        kill |= np.isin(lblG, [i + 1 for i, z in enumerate(szG) if z >= 40]).astype(np.uint8)
    # (b) cast shadows: only in the bottom strip of each column of the flower
    m = alpha > 0.5
    rows = np.arange(H0)[:, None]
    has = m.any(axis=0)
    ymax = np.where(has, H0 - 1 - np.argmax(m[::-1], axis=0), -1)
    eligible = (rows >= (ymax - int(0.08 * H0))[None, :]) & has[None, :]
    shadow = eligible & (cs < 9) & (dLf < 46) & (tex < 4.5)
    kill |= shadow.astype(np.uint8)
    kill = cv2.dilate(kill, np.ones((5, 5), np.uint8)).astype(np.float32)
    alpha = alpha * (1 - cv2.GaussianBlur(kill, (0, 0), 0.9))
    core = cv2.erode((alpha > 0.5).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    band = (alpha > 0.01) & ~core
    soft = np.clip((11 - dLf) / 7, 0, 1) * np.clip((10 - cf) / 6, 0, 1)
    alpha = np.where(band, alpha * (1 - soft), alpha)
    # drop tiny islands left behind
    lblI, nI = ndi.label(alpha > 0.3)
    if nI:
        szI = ndi.sum(np.ones_like(lblI), lblI, range(1, nI + 1))
        keepI = np.isin(lblI, [i + 1 for i, z in enumerate(szI) if z >= max(400, szI.max() * 0.01)])
        alpha = alpha * cv2.GaussianBlur(cv2.dilate(keepI.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1)
    alpha = np.clip(alpha, 0, 1)

    if path.split('/')[-1].split('_')[0] in ('sherbanger', 'papaya-cake'):
        fl = cv2.cvtColor(src, cv2.COLOR_BGR2LAB).astype(np.float32)
        fa, fb, fL = fl[..., 1] - 128, fl[..., 2] - 128, fl[..., 0] * 100 / 255
        pouch = ((fa > 9) & (fb < 4)) | ((fb < -6) & (fa > 2)) | ((fL > 78) & (np.hypot(fa, fb) < 10))
        pouch = cv2.morphologyEx(pouch.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        pouch = cv2.dilate(pouch, np.ones((5, 5), np.uint8)).astype(np.float32)
        alpha = alpha * (1 - cv2.GaussianBlur(pouch, (0, 0), 1.5))
        lbl2, n2 = ndi.label(alpha > 0.5)
        if n2:
            sz2 = ndi.sum(alpha > 0.5, lbl2, range(1, n2 + 1))
            keep2 = np.isin(lbl2, [i + 1 for i, z in enumerate(sz2) if z >= sz2.max() * 0.05])
            alpha = alpha * cv2.GaussianBlur(cv2.dilate(keep2.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1)
    if 'gorilla-glue-4' in path:
        alpha[: int(H0 * 0.42), : int(W0 * 0.62)] = 0
    if 'papaya-cake' in path:
        grey = ((np.hypot(fa, fb) < 9) & (fL > 50)).astype(np.float32)
        grey[: int(H0 * 0.62)] = 0
        alpha = alpha * (1 - cv2.GaussianBlur(cv2.dilate(grey, np.ones((5, 5), np.uint8)), (0, 0), 1.5))
    if xcut:
        alpha[:, : int(W0 * xcut)] = 0
    ys, xs = np.where(alpha > 0.05)
    if not len(xs):
        return None
    pad = int(0.03 * max(H0, W0))
    x0, x1 = max(0, xs.min() - pad), min(W0, xs.max() + pad)
    y0, y1 = max(0, ys.min() - pad), min(H0, ys.max() + pad)
    rgba = np.dstack([cv2.cvtColor(src, cv2.COLOR_BGR2RGB), (alpha * 255).astype(np.uint8)])[y0:y1, x0:x1]
    return rgba


from PIL import Image

imgs = json.load(open(imgs_json))
for href, p in imgs:
    if not p:
        continue
    slug = href.strip("/").split("/")[-1]
    if only and slug not in only:
        continue
    rgba = cut(os.path.join(site_root, p.lstrip("/")), XCUT.get(slug, 0))
    if rgba is None:
        print("FAILED", slug)
        continue
    im = Image.fromarray(rgba, "RGBA")
    im.save(os.path.join(out_dir, f"{slug}.webp"), "WEBP", quality=92, method=6, alpha_quality=100)
    print(slug, im.size)
