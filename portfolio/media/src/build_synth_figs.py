"""Build portfolio figures for the synthesized-label hip controller project.

Every figure is 360 pt wide and shown at 350 px on the page, the same as
media/metabolic.svg and media/encoder-*.svg, so text renders at 17 px Georgia
and axis lines/ticks at 2 px.

Sources (paper figures, copied into this folder):
  Fig1_LabelSynthesis.svg     -> synth-labels.svg   (curves re-plotted from panel c)
  Fig2_Hardware.svg           -> synth-hardware.png (render extracted as-is)
  Fig4_ExperimentalSetup.svg  -> synth-setup.svg    (panel a, text restyled)
  fig6_metabolics.svg         -> synth-metab-*.svg  (bar values read back from the SVG)

Run:  python build_synth_figs.py   (writes into ../)
"""
import base64
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)

FONT_PT = 17.49          # -> 17 px at 350/360 scale
AXIS_PT = 2.06           # -> 2 px
TICK_LEN = 6.17
FONT_CSS = "Georgia, 'Times New Roman', serif"

plt.rcParams.update({
    "font.family": "Georgia",
    "font.size": FONT_PT,
    "svg.fonttype": "none",
    "axes.linewidth": AXIS_PT,
    "xtick.major.width": AXIS_PT,
    "ytick.major.width": AXIS_PT,
    "xtick.major.size": TICK_LEN,
    "ytick.major.size": TICK_LEN,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titleweight": "bold",
    "axes.titlesize": FONT_PT,
    "axes.labelsize": FONT_PT,
    "xtick.labelsize": FONT_PT,
    "ytick.labelsize": FONT_PT,
    "svg.hashsalt": "portfolio",
})

W_IN = 5.0               # 360 pt


def read(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return f.read()


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, format="svg", metadata={"Date": None})
    plt.close(fig)
    s = open(path, encoding="utf-8").read()
    # Same font stack as the page and the existing plots.
    s = re.sub(r"font-family: '?Georgia'?", "font-family: " + FONT_CSS, s)
    s = re.sub(r"font: ([0-9.]+px) '?Georgia'?", r"font: \1 " + FONT_CSS, s)
    s = re.sub(r"font: (\d+) ([0-9.]+px) '?Georgia'?", r"font: \1 \2 " + FONT_CSS, s)
    open(path, "w", encoding="utf-8").write(s)
    print("wrote", name)


# ---------------------------------------------------------------- labels
def build_labels():
    s = read("Fig1_LabelSynthesis.svg")
    a, b = s.find('id="sp0_plot"'), s.find('id="sp1_plot"')
    seg = s[a:b]
    # Axis mapping of the embedded matplotlib plot (from its tick positions).
    x0, x1 = 92.61, 928.152            # 0 % .. 100 %
    y_m2, per_unit = 1012.14, 240.237  # -2.0 N·m/kg, px per 1.0
    curves = []
    for d, style in re.findall(r'<path d="([^"]*)"[^>]*?style="([^"]*)"', seg):
        if "fill: none" not in style or "stroke-width: 3.75" not in style:
            continue
        pts = [tuple(map(float, p)) for p in re.findall(r"([-0-9.]+) ([-0-9.]+)", d)]
        if pts[0][0] > x1 + 1 or "#000000" in style:  # legend swatches / black guides
            continue
        color = re.search(r"stroke: (#[0-9a-f]{6})", style).group(1)
        xs = [(px - x0) / (x1 - x0) * 100 for px, _ in pts]
        ys = [-2.0 + (y_m2 - py) / per_unit for _, py in pts]
        curves.append((color, xs, ys))
    assert len(curves) == 34, len(curves)   # one curve per speed, 0.50 .. 2.25 m/s

    fig = plt.figure(figsize=(W_IN, 300 / 72 * 360 / 350))
    ax = fig.add_axes([0.20, 0.20, 0.75, 0.66])
    for color, xs, ys in curves:
        ax.plot(xs, ys, color=color, lw=2.0, solid_capstyle="round")
    ax.axhline(0, color="#a6a6a6", lw=1.2, zorder=0)
    ax.set_xlim(0, 100)
    ax.set_ylim(-2, 2)
    ax.set_xticks([0, 50, 100])
    ax.set_yticks([-2, 0, 2])
    ax.set_xlabel("Gait cycle (%)")
    ax.set_ylabel("Torque (N·m/kg)")
    ax.set_title("Level ground, 0.5–2.25 m/s", pad=10)
    # Speed key: slowest and fastest colors, in the plot's own text size.
    slow, fast = curves[0][0], curves[-1][0]
    ax.text(97, 1.75, "slow", color=slow, ha="right", va="center", fontweight="bold")
    ax.text(97, 1.15, "fast", color=fast, ha="right", va="center", fontweight="bold")
    save(fig, "synth-labels.svg")


# ---------------------------------------------------------------- metabolics
def bar_values(s, panel, base, per_unit):
    """Mean and SD of the three bars of one panel of fig6_metabolics.svg."""
    out = []
    for cond in ("ExoOff", "Biotq", "Synth"):
        h = float(re.search(r'id="%s_%s_bar"[^>]*height="([0-9.]+)"' % (panel, cond), s).group(1))
        out.append(h / per_unit)
    sd_seg = s[s.find('id="%s_sd"' % panel):]
    vlines = re.findall(r'<line x1="([0-9.]+)" y1="([0-9.]+)" x2="\1" y2="([0-9.]+)"', sd_seg)[:3]
    sds = [abs(float(y1) - float(y2)) / 2 / per_unit for _, y1, y2 in vlines]
    return out, sds


def build_metabolics():
    """Metabolic result in the layout of the reference artboard (Artboard-1-copy.svg):
    three panels sharing one y label, no x tick labels, uncapped SD lines, an arrow
    from the zero-torque level to each assisted bar with "N% reduced *" above it,
    and the legend plus significance key underneath.

    Written as plain SVG in the artboard's own coordinates. Two versions:
      synth-metab.svg          three panels side by side, shown at 1100 px wide
      synth-metab-stacked.svg  panels stacked, shown at 350 px wide on phones
    Sizes follow the page: text 17 px Georgia, axes 2 px, SD/arrows 1.5 px, bar edges 1.2 px.
    """
    s = read("fig6_metabolics.svg")
    panels = [
        # id, title, W/kg per paper-SVG unit, y max, y tick step
        ("LG", "Level, 1.2 m/s", 150 / 4, 4, 1),
        ("RA", "10° incline, 0.8 m/s", 150 / 10, 10, 2),
        ("Triangle", "Speed 0.6–1.2 m/s", 128.57 / 3, 3, 1),
    ]
    data = []
    for pid, title, per_unit, ymax, step in panels:
        means, sds = bar_values(s, pid, 222.0, per_unit)
        data.append((title, means, sds, ymax, step))
        print(pid, ["%.2f±%.2f" % v for v in zip(means, sds)],
              ["%.1f%%" % ((means[0] - m) / means[0] * 100) for m in means[1:]])

    fills = [("#3b3b3b", "#1f1f1f"), ("#a6a6a6", "#6f6f6f"), ("#6b8fbd", "#4a6a94")]
    names = ["Zero torque", "Joint moment", "Synthetic"]
    font = FONT_CSS.replace("'", "&apos;")

    # Panel geometry, in artboard units relative to the panel origin.
    AX_X, AX_TOP, AX_BOT, AX_W = 30.352, 32.334, 144.834, 138.75
    BAR_DX, BAR_W, TITLE_Y = (23.25, 69.375, 115.5), 28.5, 16.8

    def write(name, width_units, display_px, offsets, height, legend_y, stacked):
        k = width_units / display_px            # artboard units per screen px
        fs, axis, thin, edge = 17 * k, 2 * k, 1.5 * k, 1.2 * k
        lh = 1.2 * fs
        out = []
        T = lambda x, y, txt, anchor="middle", extra="": out.append(
            '<text x="%.2f" y="%.2f" font-size="%.2f" text-anchor="%s"%s>%s</text>'
            % (x, y, fs, anchor, extra, txt))
        L = lambda x1, y1, x2, y2, w, c="#1a1a1a": out.append(
            '<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%.2f"/>'
            % (x1, y1, x2, y2, c, w))
        ylab = ('Net metabolic rate, <tspan font-style="italic">P</tspan> (W kg'
                '<tspan baseline-shift="super" font-size="70%">−1</tspan>)')
        for (title, means, sds, ymax, step), (ox, oy) in zip(data, offsets):
            if stacked or ox == 0:     # one shared label side by side, one per panel stacked
                cy = oy + (AX_TOP + AX_BOT) / 2
                bx = ox + AX_X - 3.75 - 0.6 * fs * len("%g" % ymax) - 2.5
                out.append('<text x="0" y="0" font-size="%.2f" text-anchor="middle" '
                           'transform="translate(%.2f %.2f) rotate(-90)">%s</text>'
                           % (fs, bx, cy, ylab))
            ax = ox + AX_X
            ypx = lambda v: oy + AX_BOT - (AX_BOT - AX_TOP) * v / ymax
            T(ox + AX_X + BAR_DX[1], oy + TITLE_Y, title)
            # bars, then SD lines (white inside the dark bar so both halves show)
            for i, (m, sd, (fc, ec)) in enumerate(zip(means, sds, fills)):
                cx = ax + BAR_DX[i]
                out.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s" stroke="%s" stroke-width="%.2f"/>'
                           % (cx - BAR_W / 2, ypx(m), BAR_W, ypx(0) - ypx(m), fc, ec, edge))
                L(cx, ypx(m + sd), cx, ypx(m), thin, "#0b0b0b")
                L(cx, ypx(m), cx, ypx(m - sd), thin, "#ffffff" if i == 0 else "#0b0b0b")
            # axes and ticks
            L(ax, oy + AX_TOP - axis / 2, ax, oy + AX_BOT + axis / 2, axis)
            L(ax - axis / 2, oy + AX_BOT, ax + AX_W, oy + AX_BOT, axis)
            v = 0
            while v <= ymax + 1e-9:
                if v > 0:
                    L(ax, ypx(v), ax + 5.6, ypx(v), axis)
                T(ax - 3.75, ypx(v) + fs * 0.35, "%g" % v, "end")
                v += step
            for dx in BAR_DX:
                L(ax + dx, oy + AX_BOT, ax + dx, oy + AX_BOT + 1.9, axis)
            # reduction arrows: reference lines in the gap left of each assisted bar
            zt = ypx(means[0])
            for i in (1, 2):
                gx0 = ax + BAR_DX[i - 1] + BAR_W / 2 + 1.5
                gx1 = ax + BAR_DX[i] - BAR_W / 2 - 1.5
                gx = (gx0 + gx1) / 2
                by = ypx(means[i])
                L(gx0, zt, gx1, zt, thin)
                L(gx0, by, gx1, by, thin)
                head = 3.0
                if by - zt > head + 0.5:
                    L(gx, zt, gx, by - head, thin)
                out.append('<path d="M%.2f %.2f L%.2f %.2f L%.2f %.2f Z" fill="#1a1a1a"/>'
                           % (gx, by, gx - head / 2, by - head, gx + head / 2, by - head))
                pct = round((means[0] - means[i]) / means[0] * 100)
                base = zt - 2.0
                T(gx, base, "*", extra=' font-weight="bold"')
                T(gx, base - lh * 0.85, "reduced")
                T(gx, base - lh * 1.85, "%d%%" % pct)
        # legend + significance key
        sw, sh = 9.0, 6.75
        widths = [len(n) * fs * 0.52 for n in names]
        if not stacked:
            total = sum(widths) + 3 * (sw + 4) + 2 * 12
            x = width_units / 2 - total / 2 + 8
            for n, w, (fc, ec) in zip(names, widths, fills):
                out.append('<rect x="%.2f" y="%.2f" width="%g" height="%g" fill="%s" stroke="%s" stroke-width="%.2f"/>'
                           % (x, legend_y - sh, sw, sh, fc, ec, edge))
                T(x + sw + 4, legend_y, n, "start")
                x += sw + 4 + w + 12
            key_y = legend_y + lh + 2
        else:
            x = 40
            for j, (n, (fc, ec)) in enumerate(zip(names, fills)):
                y = legend_y + j * lh
                out.append('<rect x="%.2f" y="%.2f" width="%g" height="%g" fill="%s" stroke="%s" stroke-width="%.2f"/>'
                           % (x, y - sh, sw, sh, fc, ec, edge))
                T(x + sw + 4, y, n, "start")
            key_y = legend_y + 3 * lh + 2
        key = ('Paired t-tests, Bonferroni-corrected: <tspan font-weight="bold">*</tspan> '
               '<tspan font-style="italic">p</tspan> &lt; 0.05')
        if stacked:
            T(width_units / 2, key_y, "Paired t-tests, Bonferroni-corrected:")
            T(width_units / 2, key_y + lh, '<tspan font-weight="bold">*</tspan> '
              '<tspan font-style="italic">p</tspan> &lt; 0.05')
        else:
            T(width_units / 2, key_y, key)
        svg = ('<?xml version="1.0" encoding="UTF-8"?>\n'
               '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %.2f %.2f" width="%d" height="%d" '
               'font-family="%s" fill="#1a1a1a">\n'
               '<title>Net metabolic rate: zero torque, joint moment, and synthetic controllers</title>\n'
               '<rect width="100%%" height="100%%" fill="#ffffff"/>\n%s\n</svg>\n'
               % (width_units, height, display_px, round(display_px * height / width_units),
                  font, "\n".join(out)))
        open(os.path.join(OUT, name), "w", encoding="utf-8").write(svg)
        print("wrote", name)

    # Side by side: the artboard's own frame (513 x ~187 units) at 1100 px.
    write("synth-metab.svg", 513.07, 1100, [(0, 0), (167.25, 0), (334.5, 0)],
          height=186.75, legend_y=166.0, stacked=False)
    # Stacked for phones: one panel column (180 units) at 350 px.
    step_y = 150.0
    write("synth-metab-stacked.svg", 180.0, 350, [(0, 0), (0, step_y), (0, 2 * step_y)],
          height=3 * step_y + 78, legend_y=3 * step_y + 20, stacked=True)
    for old in ("synth-metab-level.svg", "synth-metab-incline.svg", "synth-metab-speed.svg"):
        p = os.path.join(OUT, old)
        if os.path.exists(p):
            os.remove(p)


# ---------------------------------------------------------------- hardware render
def build_hardware():
    s = read("Fig2_Hardware.svg")
    m = re.search(r'id="exo_png"[^>]*xlink:href="data:image/png;base64,\s*([^"]+)"', s)
    with open(os.path.join(OUT, "synth-hardware.png"), "wb") as f:
        f.write(base64.b64decode(m.group(1)))
    print("wrote synth-hardware.png")


# ---------------------------------------------------------------- setup cartoon
def build_setup():
    s = read("Fig4_ExperimentalSetup.svg")
    a = s.find('<g id="panel_a"')
    b = s.find('<g id="panel_b"')
    g = s[a:b].rstrip()
    # Shown at 350 px wide: viewBox width VB -> 17 px text = 17 * VB / 350 units.
    vx, vy, vw, vh = 2.0, 16.0, 238.0, 204.0
    fs = 17 * vw / 350
    stroke2px = 2 * vw / 350
    g = re.sub(r'<text x="4.00" y="14.00"[^>]*>a</text>', "", g)              # panel letter
    g = re.sub(r'<text[^>]*>O. and CO. exchange</text>', "", g)              # sub-caption
    g = g.replace(">Treadmill: speed and incline set per condition<", ">Treadmill<")
    g = g.replace('font-family="Arial, \'Liberation Sans\', Helvetica, sans-serif"',
                  'font-family="%s"' % FONT_CSS.replace("'", "&apos;"))
    g = re.sub(r'font-size="[0-9.]+"', 'font-size="%.2f"' % fs, g)
    g = g.replace('fill="#8a8a8a" >Treadmill', 'fill="#1a1a1a" >Treadmill')
    # Text positions for the larger type.
    g = g.replace('x="204.00" y="67.00"', 'x="204.00" y="70.00"')
    g = g.replace('x="72.00" y="104.00"', 'x="72.00" y="101.00"')
    g = g.replace('x="72.00" y="115.00"', 'x="72.00" y="116.00"')
    g = g.replace('y="214.00"', 'y="216.00"')
    # Leader line and treadmill outline at the page's 2 px line weight.
    g = g.replace('<line x1="75.00" y1="107.00" x2="101.00" y2="107.00" stroke="#1a1a1a" stroke-width="0.7" />',
                  '<line x1="75.00" y1="107.00" x2="101.00" y2="107.00" stroke="#1a1a1a" stroke-width="%.2f" />' % stroke2px)
    g = g.replace('fill="#e2e2e2" stroke="#1a1a1a" stroke-width="0.8"',
                  'fill="#e2e2e2" stroke="#1a1a1a" stroke-width="%.2f"' % stroke2px)
    svg = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
           'width="360pt" height="%.1fpt" viewBox="%g %g %g %g">\n'
           '<title>Treadmill walking with the hip exoskeleton and a respirometer</title>\n'
           '<rect x="%g" y="%g" width="%g" height="%g" fill="#ffffff"/>\n%s\n</svg>\n'
           % (360 * vh / vw, vx, vy, vw, vh, vx, vy, vw, vh, g))
    open(os.path.join(OUT, "synth-setup.svg"), "w", encoding="utf-8").write(svg)
    print("wrote synth-setup.svg")


if __name__ == "__main__":
    build_labels()
    build_metabolics()
    build_hardware()
    build_setup()
