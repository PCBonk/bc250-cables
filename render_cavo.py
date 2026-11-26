"""Render illustrativo dello splitter EPS -> J2000 + J2001 (non è un disegno tecnico: le quote stanno nel PDF)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, PathPatch, Rectangle, Circle, FancyArrowPatch
from matplotlib.path import Path
import numpy as np, sys, os

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
BG, FG = "#1d2026", "#e9e9e9"
YEL, YEL_D, YEL_H = "#f2c200", "#7a6100", "#fff3a0"
BLK, BLK_D, BLK_H = "#2c2c2c", "#000000", "#9a9a9a"
HOUS, HOUS_E = "#2b2b2b", "#555"

fig = plt.figure(figsize=(16, 10.3), facecolor=BG)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 16); ax.set_ylim(0, 10.3); ax.axis("off"); ax.set_facecolor(BG)

def tube(pts, col, dark, hi, lw=7, z=2):
    """filo come tubo: bordo scuro + colore + riflesso"""
    verts = [pts[0], pts[1], pts[2], pts[3]]
    p = Path(verts, [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4])
    for w, c, a in [(lw+2, dark, 1), (lw, col, 1), (lw*0.25, hi, 0.8)]:
        ax.add_patch(PathPatch(p, fc="none", ec=c, lw=w, alpha=a, capstyle="butt", zorder=z))

def straight(x0, x1, y, col, dark, hi, lw=7, z=2):
    tube([(x0, y), ((2*x0+x1)/3, y), ((x0+2*x1)/3, y), (x1, y)], col, dark, hi, lw, z)

def housing(x, y, w, h, z=5, r=0.12):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=HOUS, ec=HOUS_E, lw=1.5, zorder=z))
    # riflesso superiore
    ax.add_patch(Rectangle((x+0.08, y+h-0.22), w-0.16, 0.1, fc="#4a4a4a", ec="none", zorder=z+0.1))
    # rigature laterali
    for k in range(1, 6):
        ax.plot([x+0.15, x+w-0.15], [y+k*h/6]*2, color="#232323", lw=1, zorder=z+0.1)

def face(x, y, cells, title, cw=0.55, ch=0.55, note=None):
    """vista frontale cavità: cells = righe dall'alto, ognuna lista di (etichetta, tipo)"""
    nr, nc = len(cells), len(cells[0])
    ax.add_patch(FancyBboxPatch((x-0.12, y-0.12), nc*cw+0.24, nr*ch+0.24, boxstyle="round,pad=0,rounding_size=0.08",
                                fc=HOUS, ec=HOUS_E, lw=1.2, zorder=5))
    for r, row in enumerate(cells):
        for c, (lab, t) in enumerate(row):
            cx, cy = x+c*cw, y+(nr-1-r)*ch
            fc = {"12": YEL, "G": "#0b0b0b", "-": "#3a3a3a"}[t]
            ax.add_patch(Rectangle((cx+0.05, cy+0.05), cw-0.1, ch-0.1, fc=fc, ec="#777" if t!="-" else "#555",
                                   lw=0.8, zorder=6, hatch="////" if t=="-" else None))
            ax.text(cx+cw/2, cy+ch/2, lab, ha="center", va="center", fontsize=6.5, zorder=7,
                    color="black" if t=="12" else FG, weight="bold")
    ax.text(x+nc*cw/2, y+nr*ch+0.25, title, ha="center", va="bottom", fontsize=8.5, color=FG, weight="bold")
    if note: ax.text(x+nc*cw/2, y-0.25, note, ha="center", va="top", fontsize=7.5, color="#ff7b7b", weight="bold")

# ---------------- connettore EPS (lato PSU)
ex0, ex1, ey0, ey1 = 1.0, 3.0, 3.3, 6.7
housing(ex0, ey0, ex1-ex0, ey1-ey0)
ax.add_patch(Rectangle((ex0+0.6, ey1), 0.8, 0.22, fc=HOUS, ec=HOUS_E, zorder=5))           # gancio
ax.add_patch(Rectangle((ex0+0.75, ey1+0.22), 0.5, 0.12, fc="#3a3a3a", ec=HOUS_E, zorder=5))
ax.text((ex0+ex1)/2, ey1+0.55, "gancio", ha="center", fontsize=8, color="#aaa")
ax.text((ex0+ex1)/2, (ey0+ey1)/2, "EPS12V\n8 pin\nMASCHIO", ha="center", va="center", fontsize=11, color=FG, weight="bold", zorder=8)
ax.text((ex0+ex1)/2, ey0-0.35, "si innesta nel cavo CPU\ndel PSU", ha="center", va="top", fontsize=9, color="#bbb")

eps_y = {"12": [6.35, 6.0, 5.65, 5.3], "G": [4.7, 4.35, 4.0, 3.65]}
# ---------------- giunzioni
sx0, sx1 = 6.3, 7.7
s_y = {"12": 5.75, "G": 4.25}
for t, col, dark, hi in [("12", YEL, YEL_D, YEL_H), ("G", BLK, BLK_D, BLK_H)]:
    for k, y in enumerate(eps_y[t]):
        tube([(ex1, y), (4.6, y), (5.0, s_y[t]+(k-1.5)*0.09), (sx0+0.1, s_y[t]+(k-1.5)*0.09)], col, dark, hi)

# ---------------- rami verso J2000 / J2001
jx0, jx1 = 12.2, 13.6
j_y = {"J2000": 7.9, "J2001": 2.1}          # centro connettore
for jn, yc in j_y.items():
    ys = [yc+0.75-k*0.3 for k in range(6)]  # 3 gialli sopra (riga T), 3 neri sotto (riga B)
    for k, y in enumerate(ys):
        t = "12" if k < 3 else "G"
        col, dark, hi = (YEL, YEL_D, YEL_H) if t=="12" else (BLK, BLK_D, BLK_H)
        off = ((k % 3) - 1)*0.09 + (0.14 if jn=="J2000" else -0.14)
        tube([(sx1-0.1, s_y[t]+off), (9.6, s_y[t]+off), (10.2, y), (jx0, y)], col, dark, hi, z=2 if t=="G" else 3)
    housing(jx0, yc-1.0, jx1-jx0, 2.0, r=0.08)
    ax.text((jx0+jx1)/2, yc, "Micro-Fit\nBMI\n44133-0800", ha="center", va="center", fontsize=8.5, color=FG, weight="bold", zorder=8)
    sc = "#d22" if jn=="J2000" else "#1a5fd0"   # guaina colorata del ramo
    ax.add_patch(FancyBboxPatch((10.75, (yc+0.75+yc-0.75)/2-0.95), 0.55, 1.9, boxstyle="round,pad=0,rounding_size=0.06",
                                fc=sc, ec="#999", zorder=6))
    ax.text(11.025, yc, jn, rotation=90, ha="center", va="center", fontsize=9, weight="bold", color="white", zorder=7)

# guaine delle giunzioni
for t, lab in [("12", "S1  +12V"), ("G", "S2  GND")]:
    ax.add_patch(FancyBboxPatch((sx0, s_y[t]-0.35), sx1-sx0, 0.7, boxstyle="round,pad=0,rounding_size=0.3",
                                fc="#151515", ec="#666", lw=1.2, zorder=9))
    ax.add_patch(Rectangle((sx0+0.25, s_y[t]+0.12), sx1-sx0-0.5, 0.07, fc="#444", ec="none", zorder=9.5))
    ax.text((sx0+sx1)/2, s_y[t]-0.05, lab, ha="center", va="center", fontsize=8.5, color=YEL if t=="12" else FG,
            weight="bold", zorder=10)
ax.add_patch(FancyBboxPatch((sx0-0.25, 3.6), sx1-sx0+0.5, 2.8, boxstyle="round,pad=0,rounding_size=0.35",
                            fc="#ffffff", ec="#aaa", lw=1, alpha=0.08, zorder=11))
ax.text((sx0+sx1)/2, 6.65, "giunzioni + guaina termorestringente", ha="center", fontsize=9, color="#bbb")
ax.text((sx0+sx1)/2, 3.35, "4 fili entrano, 6 escono\nper ognuna", ha="center", va="top", fontsize=8.5, color="#bbb")

# ---------------- viste frontali
face(1.0, 0.75, [[("5", "12"), ("6", "12"), ("7", "12"), ("8", "12")],
                 [("1", "G"), ("2", "G"), ("3", "G"), ("4", "G")]],
     "EPS: tutte e 8 le cavità usate", cw=0.5, ch=0.5)
face(14.05, 7.35, [[("LED", "-"), ("12V", "12"), ("12V", "12"), ("12V", "12")],
                   [("LED", "-"), ("GND", "G"), ("GND", "G"), ("GND", "G")]], "J2000 (come l'header)", cw=0.45, ch=0.5)
face(14.05, 1.55, [[("12V", "12"), ("12V", "12"), ("12V", "12"), ("PGD", "-")],
                   [("GND", "G"), ("GND", "G"), ("GND", "G"), ("—", "-")]], "J2001 (come l'header)", cw=0.45, ch=0.5,
     note="PGD: cavità VUOTA")
ax.text(14.95, 6.85, "PCB sotto, triangolino pin 1 a sinistra", ha="center", fontsize=7, color="#999")
ax.text(14.95, 4.0, "rigato = cavità senza terminale", ha="center", fontsize=7, color="#999")

# ---------------- quote
def dim(x0, x1, y, txt):
    ax.add_patch(FancyArrowPatch((x0, y), (x1, y), arrowstyle="<->", mutation_scale=12, color="#9ad", lw=1.2))
    ax.text((x0+x1)/2, y+0.12, txt, ha="center", fontsize=9.5, color="#9ad", weight="bold")
dim(ex1, (sx0+sx1)/2, 9.1, "L1 ≈ 50 mm")
dim((sx0+sx1)/2, jx1, 9.1, "L2 ≈ 100 mm (ogni ramo)")

ax.text(0.5, 9.85, "Splitter BC-250: cavo CPU/EPS del PSU  →  J2000 + J2001", fontsize=17, color=FG, weight="bold")
ax.text(0.5, 9.5, "Il cavo PCIe del PSU va DIRETTO su J1000 (nessun adattatore). Stesso alimentatore single rail per tutti.",
        fontsize=9.5, color="#bbb")
ax.text(10.4, 0.55, "I due connettori sono IDENTICI ma NON intercambiabili:\nramo ROSSO = J2000, ramo BLU = J2001",
        ha="center", fontsize=10, color="#ff7b7b", weight="bold")
ax.text(15.6, 0.25, "render illustrativo, non in scala: per le misure vedi BC250_power_cables_drawing.pdf",
        ha="right", fontsize=7.5, color="#888")

fig.savefig(os.path.join(OUT, "render_cavo.png"), dpi=130, facecolor=BG)
print("ok")
