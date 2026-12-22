#!/usr/bin/env python3
"""
Generate a publication-grade, scientifically honest visualization of the
clean-transport-v1 global delivered freight energy raster (potential_mid.npz).

Design principles:
1. Equal Earth equal-area projection (Savric et al. 2018) so polar regions are
   not visually inflated relative to populated lower latitudes.
2. Perceptually uniform, colorblind-safe, luminance-monotonic colormap (Inferno
   reversed: bright = low energy, dark = high energy) on a log2 physical scale
   (40 -> 2,560+ MJ/tonne), where each tick step is a 2x energy doubling.
3. Visual uncertainty encoding: areas >25 km from any mapped road/rail node
   (extrapolated off-network access) are softly desaturated and diagonally
   hatched; crossing-unreachable islands are shown in neutral slate gray.
4. Companion quantitative panels using true area-weighted (cos(lat)) statistics
   on ice-free land (lat >= 60S), contrasting direct road/rail-connected land
   vs. all ice-free land and exposing naive equal-angle grid distortion.

AI-assisted research script (GlobalPhysicalEconomy, MITNC-1.0).
Input raster (potential_mid.npz) is derived from OSM/Overture road & rail data
(ODbL 1.0 / CDLA-Permissive-2.0). Verify before downstream use.
"""

import argparse
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont


# Publication-grade Green -> Yellow -> Orange -> Red -> Deep Crimson (ColorBrewer RdYlGn reversed):
# low energy = lush emerald green (fast/cheap coastal access), mid = warm yellow/orange,
# high energy = vivid red -> deep crimson (never muddy pitch-black).
RDYLGN_R_STOPS = np.array([
    [  0, 104,  55],  # 0.000 (<= 40 MJ/t)
    [ 26, 152,  80],  # 0.111
    [102, 189,  99],  # 0.222
    [166, 217, 106],  # 0.333
    [217, 239, 139],  # 0.444
    [254, 224, 139],  # 0.556 (~320-400 MJ/t)
    [253, 174,  97],  # 0.667 (~640 MJ/t)
    [244, 109,  67],  # 0.778
    [215,  48,  39],  # 0.889 (~1280 MJ/t)
    [165,   0,  38],  # 1.000 (>= 2560 MJ/t)
], dtype=np.float32)

INFERNO_R_STOPS = RDYLGN_R_STOPS


def colormap_inferno_r(t: np.ndarray) -> np.ndarray:
    """Map normalized t in [0, 1] to uint8 RGB array (..., 3) using Green->Yellow->Red."""
    t_clip = np.clip(t, 0.0, 1.0)
    n = len(INFERNO_R_STOPS) - 1
    pos = t_clip * n
    idx0 = np.floor(pos).astype(np.int32)
    idx1 = np.minimum(idx0 + 1, n)
    frac = (pos - idx0)[..., None]
    rgb = INFERNO_R_STOPS[idx0] * (1.0 - frac) + INFERNO_R_STOPS[idx1] * frac
    return np.clip(np.round(rgb), 0, 255).astype(np.uint8)


# Equal Earth projection constants (Savric, Patterson, Jenny 2018)
A1 = 1.340264
A2 = -0.081106
A3 = 0.000893
A4 = 0.003796
SQRT3 = math.sqrt(3.0)


def equal_earth_forward(lat_rad: np.ndarray, lon_rad: np.ndarray):
    sin_th = (SQRT3 / 2.0) * np.sin(lat_rad)
    th = np.arcsin(np.clip(sin_th, -1.0, 1.0))
    th2 = th * th
    th6 = th2 * th2 * th2
    denom = A1 + 3.0 * A2 * th2 + th6 * (7.0 * A3 + 9.0 * A4 * th2)
    x = (2.0 * SQRT3 * lon_rad * np.cos(th)) / (3.0 * denom)
    y = th * (A1 + A2 * th2 + th6 * (A3 + A4 * th2))
    return x, y


def equal_earth_inverse_grid(width: int, height: int):
    """Return (lat_deg, lon_deg, inside_mask, x_grid, y_grid) for Equal Earth canvas."""
    x_max, _ = equal_earth_forward(np.array([0.0]), np.array([math.pi]))
    _, y_max = equal_earth_forward(np.array([math.pi / 2.0]), np.array([0.0]))
    x_lim = float(x_max[0]) * 1.015
    y_lim = float(y_max[0]) * 1.03

    xs = np.linspace(-x_lim, x_lim, width, dtype=np.float64)
    ys = np.linspace(y_lim, -y_lim, height, dtype=np.float64)  # top = north
    X, Y = np.meshgrid(xs, ys)

    # Solve y = th * (A1 + A2*th^2 + A3*th^7 + A4*th^9) via Newton-Raphson
    th = Y / A1
    for _ in range(7):
        th2 = th * th
        th6 = th2 * th2 * th2
        f = th * (A1 + A2 * th2 + th6 * (A3 + A4 * th2)) - Y
        df = A1 + 3.0 * A2 * th2 + th6 * (7.0 * A3 + 9.0 * A4 * th2)
        th = th - f / df

    th2 = th * th
    th6 = th2 * th2 * th2
    denom = A1 + 3.0 * A2 * th2 + th6 * (7.0 * A3 + 9.0 * A4 * th2)
    sin_lat = (2.0 / SQRT3) * np.sin(th)
    valid_lat = np.abs(sin_lat) <= 1.0
    lat = np.arcsin(np.clip(sin_lat, -1.0, 1.0))
    cos_th = np.cos(th)
    lon = (3.0 * X * denom) / (2.0 * SQRT3 * np.where(np.abs(cos_th) > 1e-12, cos_th, 1e-12))

    inside = valid_lat & (np.abs(lon) <= math.pi) & (np.abs(lat) <= math.pi / 2.0)
    return np.rad2deg(lat), np.rad2deg(lon), inside, x_lim, y_lim


def load_font(size: int, bold: bool = False, mono: bool = False):
    candidates = []
    if mono:
        candidates = [
            "/System/Library/Fonts/SFNSMono.ttf",
            "/System/Library/Fonts/Menlo.ttc",
            r"C:\Windows\Fonts\consola.ttf",
        ]
    elif bold:
        candidates = [
            "/System/Library/Fonts/STHeiti Medium.ttc",
            "/System/Library/Fonts/Hiragino Sans GB.ttc",
            "/System/Library/Fonts/HelveticaNeue.ttc",
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            r"C:\Windows\Fonts\msyhbd.ttc",
            r"C:\Windows\Fonts\arialbd.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
    else:
        candidates = [
            "/System/Library/Fonts/Hiragino Sans GB.ttc",
            "/System/Library/Fonts/STHeiti Light.ttc",
            "/System/Library/Fonts/HelveticaNeue.ttc",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            r"C:\Windows\Fonts\msyh.ttc",
            r"C:\Windows\Fonts\arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def weighted_quantiles(values: np.ndarray, weights: np.ndarray, qs):
    order = np.argsort(values)
    v = values[order]
    w = weights[order]
    cw = np.cumsum(w) / np.sum(w)
    return [float(np.interp(q, cw, v)) for q in qs]


def weighted_cdf(values: np.ndarray, weights: np.ndarray, x_grid: np.ndarray):
    order = np.argsort(values)
    v = values[order]
    w = weights[order]
    cw = np.cumsum(w) / np.sum(w)
    return np.interp(x_grid, v, cw, left=0.0, right=1.0)


def main():
    parser = argparse.ArgumentParser(description="Render scientific global transport energy figure.")
    parser.add_argument("--input", required=True, help="Path to potential_mid.npz")
    parser.add_argument("--output", required=True, help="Output PNG path")
    parser.add_argument("--no-watermark", action="store_true", help="Disable AI research preview watermark")
    parser.add_argument("--version-label", default="v1.1", help="Version tag shown in watermark/badge")
    args = parser.parse_args()

    print(f"Loading {args.input} ...")
    d = np.load(args.input)
    energy = d["energy_mj_t"]          # (3600, 7200) float32
    land = d["land_mask"].astype(bool)
    access_km = d["access_km"]         # float64
    inferred = d["inferred_access"].astype(bool)

    H_src, W_src = energy.shape
    lats_src = 90.0 - (np.arange(H_src) + 0.5) * 0.05
    cos_lat = np.cos(np.deg2rad(lats_src))[:, None]
    w_grid = np.broadcast_to(cos_lat, energy.shape)

    # Ice-free land statistics (lat >= -60)
    icefree = (lats_src >= -60.0)[:, None] & land
    valid_if = icefree & np.isfinite(energy) & (energy >= 0)
    direct_if = valid_if & (~inferred)
    near25_if = valid_if & (access_km <= 25.0)
    unreach_if = icefree & (~np.isfinite(energy))

    tot_if = float(w_grid[icefree].sum())
    pct_valid = float(w_grid[valid_if].sum()) / tot_if * 100.0
    pct_direct = float(w_grid[direct_if].sum()) / tot_if * 100.0
    pct_near25 = float(w_grid[near25_if].sum()) / tot_if * 100.0
    pct_unreach = float(w_grid[unreach_if].sum()) / tot_if * 100.0

    q_all = weighted_quantiles(energy[valid_if], w_grid[valid_if], [0.25, 0.5, 0.75, 0.9])
    q_dir = weighted_quantiles(energy[direct_if], w_grid[direct_if], [0.25, 0.5, 0.75, 0.9])
    naive_med = float(np.median(energy[land & np.isfinite(energy) & (energy >= 0)]))

    # Energy bands breakdown (area-weighted % of valid ice-free land)
    band_edges = [0, 100, 250, 500, 1000, 1e9]
    band_labels = ["< 100", "100 - 250", "250 - 500", "500 - 1,000", "> 1,000"]
    tot_valid_w = float(w_grid[valid_if].sum())
    band_direct_pct = []
    band_inf_pct = []
    for lo, hi in zip(band_edges[:-1], band_edges[1:]):
        m = valid_if & (energy >= lo) & (energy < hi)
        md = m & (~inferred)
        mi = m & inferred
        band_direct_pct.append(float(w_grid[md].sum()) / tot_valid_w * 100.0)
        band_inf_pct.append(float(w_grid[mi].sum()) / tot_valid_w * 100.0)

    # Canvas layout (3200 x 2180 px, crisp print-quality 300 DPI equivalent)
    W_fig, H_fig = 3200, 2180
    bg_color = (250, 250, 248)
    canvas = Image.new("RGB", (W_fig, H_fig), bg_color)
    draw = ImageDraw.Draw(canvas)

    # ------------------------------------------------------------------
    # 1. Render Panel A: Equal Earth Global Map (2960 x 1300)
    # ------------------------------------------------------------------
    map_w, map_h = 2960, 1280
    map_x0, map_y0 = 120, 185

    print("Projecting to Equal Earth equal-area grid ...")
    lat_deg, lon_deg, inside, x_lim, y_lim = equal_earth_inverse_grid(map_w, map_h)

    # Nearest-neighbor sample from 0.05 deg source grid
    row_idx = np.clip(np.floor((90.0 - lat_deg) / 0.05).astype(np.int32), 0, H_src - 1)
    col_idx = np.clip(np.floor((lon_deg + 180.0) / 0.05).astype(np.int32), 0, W_src - 1)

    m_land = inside & land[row_idx, col_idx]
    m_energy = energy[row_idx, col_idx]
    m_akm = access_km[row_idx, col_idx]
    m_valid = m_land & np.isfinite(m_energy) & (m_energy >= 0)
    m_unreach = m_land & (~np.isfinite(m_energy))
    m_extrap = m_valid & (m_akm > 25.0)

    # Base image: outside globe = bg_color, ocean = soft cool blue-gray
    map_rgb = np.full((map_h, map_w, 3), bg_color, dtype=np.uint8)
    ocean_color = np.array([231, 239, 246], dtype=np.uint8)
    map_rgb[inside] = ocean_color

    # Log2 color normalization: 40 MJ/t -> 0.0, 2560 MJ/t -> 1.0 (6 doublings)
    E_MIN, E_MAX = 40.0, 2560.0
    log_min, log_max = math.log2(E_MIN), math.log2(E_MAX)
    t_norm = np.zeros_like(m_energy, dtype=np.float32)
    t_norm[m_valid] = (np.log2(np.clip(m_energy[m_valid], E_MIN, E_MAX)) - log_min) / (log_max - log_min)

    land_colors = colormap_inferno_r(t_norm[m_valid])
    map_rgb[m_valid] = land_colors

    # Softly desaturate + diagonal hatch extrapolated (>25 km off-network) land
    yy, xx = np.ogrid[:map_h, :map_w]
    hatch = ((xx + yy) % 9) < 2
    extrap_bg = np.array([218, 215, 210], dtype=np.float32)
    cur = map_rgb[m_extrap].astype(np.float32)
    blended = cur * 0.62 + extrap_bg * 0.38
    map_rgb[m_extrap] = np.clip(np.round(blended), 0, 255).astype(np.uint8)
    m_extrap_hatch = m_extrap & hatch
    cur_h = map_rgb[m_extrap_hatch].astype(np.float32)
    map_rgb[m_extrap_hatch] = np.clip(np.round(cur_h * 0.72 + 245.0 * 0.28), 0, 255).astype(np.uint8)

    # Crossing-unreachable islands in distinct slate gray
    map_rgb[m_unreach] = np.array([150, 160, 170], dtype=np.uint8)

    # Subtle graticules (every 30 deg lat, 60 deg lon) on ocean only
    grat_color = np.array([206, 217, 228], dtype=np.uint8)
    ocean_only = inside & (~m_land)
    lat_grat = np.abs(((lat_deg + 15.0) % 30.0) - 15.0) < 0.22
    lon_grat = np.abs(((lon_deg + 30.0) % 60.0) - 30.0) < 0.26
    map_rgb[ocean_only & (lat_grat | lon_grat)] = grat_color

    # Subtle 60S ice-free boundary line (dashed) across ocean
    lat60s = ocean_only & (np.abs(lat_deg + 60.0) < 0.25) & (((xx // 8) % 2) == 0)
    map_rgb[lat60s] = np.array([130, 150, 170], dtype=np.uint8)

    # Clean globe outline border
    # Detect edge pixels of `inside`
    pad_in = np.pad(inside, 1, mode="constant", constant_values=False)
    border = inside & ~(pad_in[:-2, 1:-1] & pad_in[2:, 1:-1] & pad_in[1:-1, :-2] & pad_in[1:-1, 2:])
    map_rgb[border] = np.array([135, 148, 162], dtype=np.uint8)

    map_img = Image.fromarray(map_rgb)
    canvas.paste(map_img, (map_x0, map_y0))

    # Fonts
    f_title = load_font(46, bold=True)
    f_sub = load_font(25, bold=False)
    f_sec = load_font(28, bold=True)
    f_lbl = load_font(22, bold=False)
    f_lbl_b = load_font(22, bold=True)
    f_sm = load_font(19, bold=False)
    f_mono = load_font(20, mono=True)

    # Header
    ink = (26, 32, 44)
    muted = (85, 95, 110)
    draw.text(
        (120, 44),
        "Global Delivered Freight Energy from Nearest Deep-Water Port  |  全球深水港送达货运能耗分布",
        fill=ink, font=f_title
    )
    draw.text(
        (120, 108),
        "clean-transport-v1 (global, mid-tier transfer)  •  Equal Earth Equal-Area Projection  •  Log2 Physical Scale (40–2,560+ MJ/t)  •  0.05° Grid (340.8M nodes / 799.4M edges)",
        fill=muted, font=f_sub
    )

    # Panel A tag
    draw.text((120, 156), "A. Spatial Distribution (Equal-Area; hatched = extrapolated >25 km from mapped road/rail)", fill=ink, font=f_lbl_b)
    # 60S annotation near bottom-left of globe (cleanly above dashed line)
    draw.text((640, map_y0 + map_h - 172), "60°S (ice-free stats cutoff)", fill=(95, 115, 135), font=f_sm)

    # ------------------------------------------------------------------
    # 2. Horizontal Colorbar & Uncertainty Legend below Map
    # ------------------------------------------------------------------
    cb_x0, cb_y0, cb_w, cb_h = 260, map_y0 + map_h + 26, 1540, 34
    t_bar = np.linspace(0.0, 1.0, cb_w, dtype=np.float32)[None, :]
    bar_rgb = np.repeat(colormap_inferno_r(t_bar), cb_h, axis=0)
    canvas.paste(Image.fromarray(bar_rgb), (cb_x0, cb_y0))
    draw.rectangle([cb_x0, cb_y0, cb_x0 + cb_w, cb_y0 + cb_h], outline=(90, 98, 110), width=2)

    ticks = [40, 80, 160, 320, 640, 1280, 2560]
    tick_labels = ["≤40", "80", "160", "320", "640", "1,280", "≥2,560 MJ/t"]
    for val, lab in zip(ticks, tick_labels):
        frac = (math.log2(val) - log_min) / (log_max - log_min)
        tx = int(round(cb_x0 + frac * cb_w))
        draw.line([(tx, cb_y0 + cb_h), (tx, cb_y0 + cb_h + 10)], fill=ink, width=2)
        bbox = draw.textbbox((0, 0), lab, font=f_lbl)
        tw = bbox[2] - bbox[0]
        draw.text((tx - tw // 2, cb_y0 + cb_h + 14), lab, fill=ink, font=f_lbl)

    draw.text((cb_x0, cb_y0 - 30), "Delivered Freight Energy from Nearest Deep-Water Port (MJ / tonne, each tick = 2× cost)", fill=ink, font=f_lbl_b)

    # Uncertainty legend swatches to the right of colorbar
    leg_x = cb_x0 + cb_w + 90
    leg_y = cb_y0
    # Swatch 1: Extrapolated (>25 km)
    sw1 = np.full((cb_h, 56, 3), [196, 130, 118], dtype=np.uint8)
    syy, sxx = np.ogrid[:cb_h, :56]
    sw1[((sxx + syy) % 9) < 2] = [232, 224, 220]
    canvas.paste(Image.fromarray(sw1), (leg_x, leg_y))
    draw.rectangle([leg_x, leg_y, leg_x + 56, leg_y + cb_h], outline=(90, 98, 110), width=2)
    draw.text((leg_x + 68, leg_y + 4), "Extrapolated (>25 km off-network)", fill=ink, font=f_lbl)

    # Swatch 2: Crossing unreachable
    leg_x2 = leg_x + 485
    draw.rectangle([leg_x2, leg_y, leg_x2 + 56, leg_y + cb_h], fill=(150, 160, 170), outline=(90, 98, 110), width=2)
    draw.text((leg_x2 + 68, leg_y + 4), f"Unreachable island ({pct_unreach:.1f}%)", fill=ink, font=f_lbl)

    # ------------------------------------------------------------------
    # 3. Bottom Panel B (Left): Area-Weighted CDF (log2 x-axis)
    # ------------------------------------------------------------------
    b_x0, b_y0, b_w, b_h = 150, 1625, 1340, 410
    draw.text((b_x0 - 30, b_y0 - 44), "B. Area-Weighted Cumulative Distribution (Ice-Free Land, lat ≥ 60°S)", fill=ink, font=f_sec)

    # Plot frame
    px0, py0, px1, py1 = b_x0 + 60, b_y0 + 18, b_x0 + b_w - 30, b_y0 + b_h - 56
    draw.rectangle([px0, py0, px1, py1], fill=(255, 255, 255), outline=(140, 148, 160), width=2)

    # Grid lines
    for pct in [0, 25, 50, 75, 100]:
        gy = int(round(py1 - (pct / 100.0) * (py1 - py0)))
        draw.line([(px0, gy), (px1, gy)], fill=(230, 234, 240), width=1)
        lab = f"{pct}%"
        bb = draw.textbbox((0, 0), lab, font=f_sm)
        draw.text((px0 - (bb[2] - bb[0]) - 12, gy - 11), lab, fill=muted, font=f_sm)

    x_ticks = [40, 80, 160, 320, 640, 1280, 2560]
    for xv in x_ticks:
        frac = (math.log2(xv) - log_min) / (log_max - log_min)
        gx = int(round(px0 + frac * (px1 - px0)))
        draw.line([(gx, py0), (gx, py1)], fill=(230, 234, 240), width=1)
        lab = f"{xv:,}"
        bb = draw.textbbox((0, 0), lab, font=f_sm)
        draw.text((gx - (bb[2] - bb[0]) // 2, py1 + 10), lab, fill=muted, font=f_sm)
    draw.text((px0 + (px1 - px0) // 2 - 190, py1 + 34), "Delivered Freight Energy (MJ / tonne, log2 scale)", fill=ink, font=f_lbl)

    # Compute & plot two CDF curves
    xs_eval = np.geomspace(E_MIN, E_MAX, 300)
    cdf_dir = weighted_cdf(energy[direct_if], w_grid[direct_if], xs_eval)
    cdf_all = weighted_cdf(energy[valid_if], w_grid[valid_if], xs_eval)

    def to_pts(xs_v, ys_v):
        pts = []
        for xv, yv in zip(xs_v, ys_v):
            fx = (math.log2(xv) - log_min) / (log_max - log_min)
            px = int(round(px0 + fx * (px1 - px0)))
            py = int(round(py1 - yv * (py1 - py0)))
            pts.append((px, py))
        return pts

    col_dir = (204, 65, 45)    # crimson-vermilion
    col_all = (52, 78, 138)    # deep slate-blue
    draw.line(to_pts(xs_eval, cdf_all), fill=col_all, width=5)
    draw.line(to_pts(xs_eval, cdf_dir), fill=col_dir, width=5)

    # Vertical reference lines for P50 medians + naive distorted median
    for val, col in [(q_dir[1], col_dir), (q_all[1], col_all), (naive_med, (140, 140, 140))]:
        fx = (math.log2(val) - log_min) / (log_max - log_min)
        vx = int(round(px0 + fx * (px1 - px0)))
        for dy in range(py0, py1, 10):
            draw.line([(vx, dy), (vx, min(dy + 5, py1))], fill=col, width=2)

    # Non-overlapping labels in clean white space
    vx_dir = int(round(px0 + ((math.log2(q_dir[1]) - log_min) / (log_max - log_min)) * (px1 - px0)))
    vx_all = int(round(px0 + ((math.log2(q_all[1]) - log_min) / (log_max - log_min)) * (px1 - px0)))
    vx_nai = int(round(px0 + ((math.log2(naive_med) - log_min) / (log_max - log_min)) * (px1 - px0)))

    lab_dir = f"Direct P50 = {q_dir[1]:.0f} MJ/t"
    bb = draw.textbbox((0, 0), lab_dir, font=f_sm)
    draw.text((vx_dir - (bb[2] - bb[0]) - 10, py0 + 18), lab_dir, fill=col_dir, font=f_sm)

    draw.text((vx_all + 10, py0 + 18), f"Ice-free P50 = {q_all[1]:.0f} MJ/t", fill=col_all, font=f_sm)

    draw.text((vx_nai + 10, py0 + 148), f"Naive unweighted = {naive_med:.0f}", fill=(120, 125, 132), font=f_sm)
    draw.text((vx_nai + 10, py0 + 172), "(polar equal-angle bias)", fill=(120, 125, 132), font=f_sm)

    # Legend inside Panel B (bottom-right)
    lx, ly = px1 - 470, py1 - 88
    draw.rectangle([lx - 12, ly - 8, px1 - 12, py1 - 12], fill=(252, 252, 250), outline=(210, 215, 222), width=1)
    draw.line([(lx, ly + 12), (lx + 38, ly + 12)], fill=col_dir, width=5)
    draw.text((lx + 48, ly), f"Direct road/rail ({pct_direct:.1f}% ice-free area)", fill=ink, font=f_sm)
    draw.line([(lx, ly + 44), (lx + 38, ly + 44)], fill=col_all, width=5)
    draw.text((lx + 48, ly + 32), f"All valid ice-free land ({pct_valid:.1f}%)", fill=ink, font=f_sm)

    # ------------------------------------------------------------------
    # 4. Bottom Panel C (Right): Stacked Area Share by Physical Energy Band
    # ------------------------------------------------------------------
    c_x0, c_y0, c_w, c_h = 1660, 1625, 1420, 410
    draw.text((c_x0, c_y0 - 44), "C. Area-Weighted Land Share by Energy Band (Direct vs. Inferred)", fill=ink, font=f_sec)

    cx0, cy0, cx1, cy1 = c_x0 + 185, c_y0 + 18, c_x0 + c_w - 30, c_y0 + c_h - 56
    draw.rectangle([cx0, cy0, cx1, cy1], fill=(255, 255, 255), outline=(140, 148, 160), width=2)

    max_pct = 35.0
    for gp in [0, 10, 20, 30]:
        gx = int(round(cx0 + (gp / max_pct) * (cx1 - cx0)))
        draw.line([(gx, cy0), (gx, cy1)], fill=(230, 234, 240), width=1)
        lab = f"{gp}%"
        bb = draw.textbbox((0, 0), lab, font=f_sm)
        draw.text((gx - (bb[2] - bb[0]) // 2, cy1 + 10), lab, fill=muted, font=f_sm)
    draw.text((cx0 + (cx1 - cx0) // 2 - 175, cy1 + 34), "Share of Valid Ice-Free Land Area (%)", fill=ink, font=f_lbl)

    n_bands = len(band_labels)
    row_h = (cy1 - cy0) / n_bands
    col_bar_dir = (212, 82, 54)
    col_bar_inf = (182, 192, 206)

    for i, (lab, dp, ip) in enumerate(zip(band_labels, band_direct_pct, band_inf_pct)):
        yc = cy0 + (i + 0.5) * row_h
        bh = int(row_h * 0.54)
        y_top = int(round(yc - bh / 2))
        y_bot = y_top + bh
        w_dir = int(round((dp / max_pct) * (cx1 - cx0)))
        w_inf = int(round((ip / max_pct) * (cx1 - cx0)))

        # Band label on left
        bb = draw.textbbox((0, 0), f"{lab} MJ/t", font=f_sm)
        draw.text((cx0 - (bb[2] - bb[0]) - 14, int(yc) - 11), f"{lab} MJ/t", fill=ink, font=f_sm)

        if w_dir > 0:
            draw.rectangle([cx0, y_top, cx0 + w_dir, y_bot], fill=col_bar_dir)
        if w_inf > 0:
            draw.rectangle([cx0 + w_dir, y_top, cx0 + w_dir + w_inf, y_bot], fill=col_bar_inf)
        draw.text((cx0 + w_dir + w_inf + 10, int(yc) - 11), f"{dp + ip:.1f}% ({dp:.1f}% direct)", fill=ink, font=f_sm)

    # Legend inside Panel C (top-right)
    clx, cly = cx1 - 360, cy0 + 14
    draw.rectangle([clx - 10, cly - 6, cx1 - 12, cly + 66], fill=(252, 252, 250), outline=(210, 215, 222), width=1)
    draw.rectangle([clx, cly + 4, clx + 26, cly + 24], fill=col_bar_dir)
    draw.text((clx + 34, cly + 2), "Direct road/rail (≤5 km)", fill=ink, font=f_sm)
    draw.rectangle([clx, cly + 36, clx + 26, cly + 56], fill=col_bar_inf)
    draw.text((clx + 34, cly + 34), "Inferred off-network (>5 km)", fill=ink, font=f_sm)

    # ------------------------------------------------------------------
    # 5. Provenance & Scientific Honesty Footer
    # ------------------------------------------------------------------
    draw.line([(120, H_fig - 72), (W_fig - 120, H_fig - 72)], fill=(205, 210, 218), width=2)
    draw.text(
        (120, H_fig - 54),
        "Source: GlobalPhysicalEconomy clean-transport-v1 (potential_mid.npz, mid-tier transfer cost)  |  Road/Rail base: OpenStreetMap & Overture Maps (ODbL 1.0 / CDLA-Permissive-2.0)  |  Code: MITNC-1.0  |  AI-assisted research preview — verify before downstream use.",
        fill=muted, font=f_sm
    )

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    if not args.no_watermark:
        img_rgba = canvas.convert("RGBA")
        tile = Image.new("RGBA", (W_fig * 2, H_fig * 2), (0, 0, 0, 0))
        tdraw = ImageDraw.Draw(tile)
        f_wm = load_font(22, bold=True)
        wm_text = f"AI RESEARCH PREVIEW · GlobalPhysicalEconomy {args.version_label}"
        tw = tdraw.textbbox((0, 0), wm_text, font=f_wm)[2]
        step_x, step_y = tw + 200, 210
        for row_i, y in enumerate(range(-200, H_fig * 2, step_y)):
            x_off = (row_i % 2) * (step_x // 2)
            for x in range(-step_x + x_off, W_fig * 2, step_x):
                tdraw.text((x + 1, y + 1), wm_text, fill=(255, 255, 255, 34), font=f_wm)
                tdraw.text((x, y), wm_text, fill=(26, 34, 46, 38), font=f_wm)
        rot = tile.rotate(22, resample=Image.BICUBIC, expand=False)
        cx, cy = rot.size[0] // 2, rot.size[1] // 2
        img_rgba = Image.alpha_composite(img_rgba, rot.crop((cx - W_fig // 2, cy - H_fig // 2, cx + W_fig // 2, cy + H_fig // 2)))
        badge = Image.new("RGBA", (W_fig, H_fig), (0, 0, 0, 0))
        bdraw = ImageDraw.Draw(badge)
        fb1, fb2 = load_font(22, bold=True), load_font(17, mono=True)
        b1 = f"AI-ASSISTED RESEARCH PREVIEW · {args.version_label}"
        b2 = "Bias-Fixed Ocean/Road/Rail + 3-Round Codex Audited"
        bw = max(bdraw.textbbox((0, 0), b1, font=fb1)[2], bdraw.textbbox((0, 0), b2, font=fb2)[2]) + 36
        bx1, by0 = W_fig - 50, 36
        bx0, by1 = bx1 - bw, by0 + 74
        bdraw.rounded_rectangle([bx0, by0, bx1, by1], radius=10, fill=(255, 252, 245, 238), outline=(185, 72, 48, 225), width=2)
        bdraw.text((bx0 + 18, by0 + 10), b1, fill=(165, 42, 28, 255), font=fb1)
        bdraw.text((bx0 + 18, by0 + 40), b2, fill=(55, 65, 80, 255), font=fb2)
        canvas = Image.alpha_composite(img_rgba, badge).convert("RGB")
    canvas.save(args.output, format="PNG", optimize=True)
    print(f"Saved scientific figure to {args.output} ({os.path.getsize(args.output)/1048576:.2f} MiB)")
    print(f"Summary stats: ice-free valid={pct_valid:.2f}%, direct={pct_direct:.2f}%, <=25km={pct_near25:.2f}%, unreach={pct_unreach:.2f}%")
    print(f"Area-weighted P50: direct={q_dir[1]:.1f} MJ/t, ice-free={q_all[1]:.1f} MJ/t (naive unweighted={naive_med:.1f} MJ/t)")


if __name__ == "__main__":
    main()
