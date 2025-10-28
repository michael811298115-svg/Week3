# app.py
# Generative Poster (Streamlit Version of "Tuned Parameters")

import io
import random
import math
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import hsv_to_rgb
import streamlit as st

def blob(center=(0.5, 0.5), r=0.3, points=360, wobble=0.12):
    angles = np.linspace(0, 2 * math.pi, points, endpoint=False)
    radii  = r * (1 + wobble * (np.random.rand(points) - 0.5))
    x = center[0] + radii * np.cos(angles)
    y = center[1] + radii * np.sin(angles)
    return x, y

def make_palette(k=6, mode="random", base_h=0.60):
    cols = []
    for _ in range(k):
        if mode == "pastel":
            h = random.random(); s = random.uniform(0.12, 0.30); v = random.uniform(0.92, 1.00)
        elif mode == "vivid":
            h = random.random(); s = random.uniform(0.85, 1.00); v = random.uniform(0.85, 1.00)
        elif mode == "mono":
            h = base_h;         s = random.uniform(0.25, 0.65); v = random.uniform(0.55, 1.00)
        else:
            h = random.random(); s = random.uniform(0.30, 1.00); v = random.uniform(0.55, 1.00)
        cols.append(tuple(hsv_to_rgb([h, s, v])))
    return cols

STYLE_PRESETS = {
    "Minimal":    dict(n_layers=6,  wobble_range=(0.02, 0.07), alpha_range=(0.35, 0.55), palette_mode="pastel"),
    "Vivid":      dict(n_layers=13, wobble_range=(0.06, 0.22), alpha_range=(0.40, 0.75), palette_mode="vivid"),
    "NoiseTouch": dict(n_layers=16, wobble_range=(0.10, 0.28), alpha_range=(0.28, 0.52), palette_mode="mono"),
}

def generate_poster(style=None, seed=None, dpi=320,
                    n_layers=10, radius_range=(0.18, 0.48),
                    wobble_range=(0.04, 0.22), alpha_range=(0.30, 0.65),
                    points=360, figsize=(8, 11), background=(0.99, 0.99, 0.985),
                    palette_mode="pastel", palette_k=8, mono_base_h=0.60):
    if style in STYLE_PRESETS:
        p = STYLE_PRESETS[style]
        n_layers     = p.get("n_layers", n_layers)
        wobble_range = p.get("wobble_range", wobble_range)
        alpha_range  = p.get("alpha_range", alpha_range)
        palette_mode = p.get("palette_mode", palette_mode)

    if seed is not None:
        random.seed(seed); np.random.seed(seed)
    else:
        random.seed(); np.random.seed(None)

    fig = plt.figure(figsize=figsize, dpi=dpi)
    ax = plt.gca()
    ax.set_axis_off()
    ax.set_facecolor(background)

    palette = make_palette(palette_k, mode=palette_mode, base_h=mono_base_h)

    for _ in range(n_layers):
        cx, cy = random.random(), random.random()
        rr  = random.uniform(*radius_range)
        wob = random.uniform(*wobble_range)
        x, y = blob(center=(cx, cy), r=rr, wobble=wob, points=points)
        color = random.choice(palette)
        alpha = random.uniform(*alpha_range)
        ax.fill(x, y, color=color, alpha=alpha, edgecolor=(0, 0, 0, 0))

    ax.text(0.05, 0.95, f"Generative Poster • {style or 'Custom'}",
            fontsize=14, weight='bold', transform=ax.transAxes)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    return fig

st.set_page_config(page_title="Generative Poster • Tuned Parameters", layout="centered")
st.title("Generative Abstract Poster")
st.caption("Tuned Parameters • Made by Boyang Wang")

with st.sidebar:
    st.header("Parameters")
    style = st.selectbox("Style preset", ["Custom", "Minimal", "Vivid", "NoiseTouch"], index=0)

    seed_mode = st.radio("Random seed", ["Random each run", "Fixed value"], index=0)
    seed_value = st.number_input("Fixed seed value", value=42, step=1)

    colA, colB = st.columns(2)
    with colA:
        fig_w = st.slider("Figure width (in)", 4.0, 16.0, 8.0)
    with colB:
        fig_h = st.slider("Figure height (in)", 4.0, 20.0, 11.0)
    dpi = st.slider("DPI", 72, 600, 320)

    n_layers = st.slider("Number of layers", 1, 40, 10)
    points = st.slider("Outline points (resolution)", 50, 1000, 360)
    r_min, r_max = st.slider("Radius range", 0.05, 0.80, (0.18, 0.48))
    wob_min, wob_max = st.slider("Wobble range", 0.00, 0.60, (0.04, 0.22))
    a_min, a_max = st.slider("Alpha range", 0.05, 1.00, (0.30, 0.65))

    palette_mode = st.selectbox("Palette mode", ["pastel", "vivid", "mono", "random"], index=0)
    palette_k = st.slider("Palette size (k)", 2, 32, 8)
    mono_base_h = st.slider("Mono base hue (0~1)", 0.00, 1.00, 0.60)
    bg_gray = st.slider("Background gray (0~1)", 0.90, 1.00, 0.985)

seed_to_use = int(seed_value) if seed_mode == "Fixed value" else None

fig = generate_poster(
    style=None if style == "Custom" else style,
    seed=seed_to_use,
    dpi=dpi,
    n_layers=n_layers,
    radius_range=(r_min, r_max),
    wobble_range=(wob_min, wob_max),
    alpha_range=(a_min, a_max),
    points=points,
    figsize=(fig_w, fig_h),
    background=(bg_gray, bg_gray, bg_gray),
    palette_mode=palette_mode,
    palette_k=palette_k,
    mono_base_h=mono_base_h,
)

st.pyplot(fig, use_container_width=True)

png_buf = io.BytesIO()
fig.savefig(png_buf, format="png", dpi=dpi, bbox_inches="tight", pad_inches=0.1)
st.download_button("Download PNG", data=png_buf.getvalue(),
                   file_name="generative_poster.png", mime="image/png")

pdf_buf = io.BytesIO()
fig.savefig(pdf_buf, format="pdf", dpi=dpi, bbox_inches="tight", pad_inches=0.1)
st.download_button("Download PDF", data=pdf_buf.getvalue(),
                   file_name="generative_poster.pdf", mime="application/pdf")
