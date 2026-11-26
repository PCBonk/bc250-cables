import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle, FancyBboxPatch, Ellipse
import csv, sys, os

OUT = sys.argv[1]
L1 = "50 mm ±5 mm"    # tronco: faccia connettore EPS -> centro giunzioni
L2 = "100 mm ±5 mm"   # rami: centro giunzioni -> faccia connettore J2000 / J2001
LTOT = "150 mm"
REV = "rev 4  2026-11-26"
Y, K = "#e8c000", "#111111"

eps_pins = {1:"GND",2:"GND",3:"GND",4:"GND",5:"+12V",6:"+12V",7:"+12V",8:"+12V"}
# header scheda come da documentazione (PCB in basso, vista frontale), pos 1 = lato triangolino pin 1
boards = [
 dict(id="J2000", top=["LED1","12V","12V","12V"], bot=["LED2","GND","GND","GND"],
      wires=[("T2","+12V"),("T3","+12V"),("T4","+12V"),("B2","GND"),("B3","GND"),("B4","GND")],
      empty="J2000: T1 (LED1) and B1 (LED2) - NO TERMINAL.", sleeve="RED", sc="#d22"),
 dict(id="J2001", top=["12V","12V","12V","PGD"], bot=["GND","GND","GND","GND"],
      wires=[("T1","+12V"),("T2","+12V"),("T3","+12V"),("B1","GND"),("B2","GND"),("B3","GND")],
      empty="J2001: T4 (PGD) MUST STAY EMPTY - grounding PGD shuts the board off. B4 - NO TERMINAL.", sleeve="BLUE", sc="#1a5fd0"),
]
splice = {"+12V": "S1", "GND": "S2"}

def frame(ax):
    ax.set_xlim(0,29.7); ax.set_ylim(0,21); ax.axis("off")
    ax.add_patch(Rectangle((0.6,0.6),28.5,19.8, fill=False, lw=1.5))

def box(ax, x, y, title, sub):
    w, h = 1.5, 1.0
    ax.add_patch(FancyBboxPatch((x-0.25, y-0.3), 4*w+0.5, 2*h+0.65, boxstyle="round,pad=0.05",
                                fc="#f4f4f4", ec="#333"))
    ax.text(x+2*w, y+2*h+0.45, title, ha="center", fontsize=9, weight="bold")
    ax.text(x+2*w, y-0.75, sub, ha="center", va="top", fontsize=6.5, style="italic")
    return w, h

def cell(ax, cx, cy, w, h, l1, l2, fill):
    ax.add_patch(Rectangle((cx+0.05, cy+0.05), w-0.1, h-0.1, fc=fill, ec="#333"))
    tc = "white" if fill==K else "black"
    ax.text(cx+w/2, cy+h/2+0.18, l1, ha="center", va="center", fontsize=7, color=tc)
    ax.text(cx+w/2, cy+h/2-0.18, l2, ha="center", va="center", fontsize=7.5, color=tc, weight="bold")

def board_grid(ax, x, y, b):
    used = {p for p,_ in b["wires"]}
    w, h = box(ax, x, y, f"END {2 if b['id']=='J2000' else 3} - to BC-250 {b['id']}  ({b['sleeve']} sleeve)",
               "cavity map shown as the BOARD HEADER is seen (PCB down, facing header).\n"
               "T = row farther from PCB, B = row closer to PCB. Position 1 = pin-1 triangle side.")
    for r,(row,lab) in enumerate([(b["top"],"T"),(b["bot"],"B")]):
        for i in range(4):
            pos, fn = f"{lab}{i+1}", row[i]
            fill = (Y if "12V" in fn else K) if pos in used else "white"
            cell(ax, x+i*w, y+(1-r)*h, w, h, pos if pos in used else f"{pos} {fn}",
                 fn if pos in used else "NC", fill)

def eps_grid(ax, x, y):
    w, h = box(ax, x, y, "END 1 - PSU side (MALE)", "standard EPS12V pin numbering")
    ax.text(x-0.4, y+1.5*h, "LATCH\nSIDE", ha="right", va="center", fontsize=6, weight="bold")
    for p in range(1,9):
        r, i = (0, p-5) if p>=5 else (1, p-1)
        fn = eps_pins[p]
        cell(ax, x+i*w, y+(1-r)*h, w, h, f"pin {p}", fn, Y if fn=="+12V" else K)

def wire(ax, pts, col):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=col, lw=2.6, solid_capstyle="butt", solid_joinstyle="round")
    if col==Y: ax.plot(xs, ys, color="#806a00", lw=0.4)

# ---- tabella fili (usata anche nel PDF pagina 2)
rows = []  # (wire, from, to, signal, colour, length)
n = 1
for p in [5,6,7,8,1,2,3,4]:
    fn = eps_pins[p]
    rows.append((f"W{n}", f"EPS pin {p}", f"splice {splice[fn]}", fn, "yellow" if fn=="+12V" else "black", f"L1 = {L1}")); n += 1
for b in boards:
    for pos, fn in b["wires"]:
        rows.append((f"W{n}", f"splice {splice[fn]}", f"{b['id']} {pos}", fn, "yellow" if fn=="+12V" else "black", f"L2 = {L2}")); n += 1

with PdfPages(os.path.join(OUT, "BC250_power_cables_drawing.pdf")) as pdf:
    # ================= PAGINA 1: disegno
    fig = plt.figure(figsize=(11.69, 8.27))
    ax = fig.add_axes([0,0,1,1]); frame(ax)
    ax.text(1.2,19.5, "Y-SPLITTER  -  EPS12V 8-pin (PSU CPU cable)  ->  BC-250 J2000 + J2001", fontsize=14, weight="bold")
    ax.text(1.2,18.8, "Custom power splitter cable for ASRock/AMD BC-250 board  |  Qty: 1 pc  |  "
            f"Total {LTOT} connector face to connector face (trunk L1 + branch L2)", fontsize=9)

    ex, ey = 1.6, 9.2
    eps_grid(ax, ex, ey)
    ax.text(1.2, 7.7, "8-pin EPS12V MALE plug, EPS keyed (Mini-Fit Jr 4.2 mm compatible,\n"
            "extension type). Mates with the PSU's standard 8-pin CPU/EPS cable.\n"
            "ALL 8 cavities populated. Terminals: Mini-Fit Jr male, 18 AWG,\n"
            "HCS (high current) version preferred - 8 pcs", fontsize=7, va="top")

    bx = 21.4
    bys = {"J2000": 14.0, "J2001": 5.2}
    for b in boards: board_grid(ax, bx, bys[b["id"]], b)
    ax.text(17.2, 3.6, "END 2 and END 3 (each): Molex Micro-Fit 3.0 BMI receptacle housing 44133-0800\n"
            "(8 ckt, dual row, 3.0 mm). Terminals: Molex 43030-0038 (female, tin, 18 AWG) - 6 pcs each",
            fontsize=7, va="top")

    sx = 12.0
    sy = {"+12V": 12.6, "GND": 9.4}
    # tronco: 8 fili EPS -> giunzioni
    x0 = ex + 6.25
    for k, p in enumerate([5,6,7,8,1,2,3,4]):
        fn = eps_pins[p]
        yy = 11.9 - k*0.4
        wire(ax, [(x0, yy), (x0+1.0, yy), (sx, sy[fn] + (k%4-1.5)*0.12)], Y if fn=="+12V" else K)
        ax.text(x0+0.5, yy+0.07, f"pin {p}", ha="center", fontsize=5.5, bbox=dict(fc="white", ec="none", pad=0.3))
    # rami: giunzioni -> header scheda
    x1 = bx - 0.25
    for b in boards:
        for k,(pos, fn) in enumerate(b["wires"]):
            yy = bys[b["id"]] + 2.0 - k*0.4
            wire(ax, [(sx, sy[fn]), (16.0, yy), (x1, yy)], Y if fn=="+12V" else K)
            ax.text(18.4, yy+0.07, f"{splice[fn]}  ->  {b['id']} {pos}   {fn}", ha="center", fontsize=6,
                    bbox=dict(fc="white", ec="none", pad=0.4))
        # guaina colorata + etichetta stampata di identificazione del ramo
        yt = bys[b["id"]] + 2.0
        ax.add_patch(Rectangle((19.7, yt-2.2), 0.55, 2.4, fc=b["sc"], ec="#333", zorder=6))
        ax.text(19.975, yt-1.0, f"{b['id']}", rotation=90, ha="center", va="center", fontsize=7,
                color="white", weight="bold", zorder=7)
        ax.text(19.975, yt+0.35, f"{b['sleeve']} sleeve\n+ label", ha="center", va="bottom", fontsize=6, weight="bold")
    for fn, s in splice.items():
        ax.add_patch(Ellipse((sx, sy[fn]), 0.9, 0.9, fc="#999", ec="#333", zorder=5))
        ax.text(sx, sy[fn], s, ha="center", va="center", fontsize=7, weight="bold", zorder=6)
        ax.text(sx-0.4, sy[fn] + (0.6 if fn=="+12V" else -0.6), f"{s}: {fn} splice\n4 in / 6 out",
                ha="right", va="bottom" if fn=="+12V" else "top", fontsize=6.5, weight="bold")
    # quote
    ax.annotate("", xy=(sx,17.6), xytext=(x0,17.6), arrowprops=dict(arrowstyle="<->"))
    ax.text((x0+sx)/2, 17.8, f"L1 = {L1}", ha="center", fontsize=9, weight="bold")
    ax.annotate("", xy=(x1,17.6), xytext=(sx,17.6), arrowprops=dict(arrowstyle="<->"))
    ax.text((sx+x1)/2, 17.8, f"L2 = {L2} (both branches)", ha="center", fontsize=9, weight="bold")
    for xx in (x0, sx, x1): ax.plot([xx,xx],[17.3,17.9], color="#333", lw=0.6)

    ax.text(1.2, 4.6, "SPLICES S1 / S2: ultrasonic weld or crimp splice, each joins 4 trunk wires + 6 branch wires\n"
            "(10 x 18 AWG). Cover each with adhesive-lined heat-shrink, then one outer heat-shrink over both.\n"
            "No splice may touch the other: +12V and GND must stay insulated from each other.",
            fontsize=7, va="top", weight="bold")
    ax.text(1.2, 3.0, "BRANCH IDENTIFICATION (MUST): the two board-side housings are identical but NOT interchangeable.\n"
            "J2000 branch: RED heat-shrink sleeve + printed label 'J2000'.  J2001 branch: BLUE heat-shrink sleeve + printed label 'J2001'.\n"
            "Sleeve/label within 30 mm of the housing.",
            fontsize=7, va="top", weight="bold", color="#b00000")
    ax.text(28.6, 1.0, f"BC250-PWR-Y  {REV}  sheet 1/2", ha="right", fontsize=7)
    pdf.savefig(fig); plt.close(fig)

    # ================= PAGINA 2: tabella fili + note
    fig = plt.figure(figsize=(11.69, 8.27))
    ax = fig.add_axes([0,0,1,1]); frame(ax)
    ax.text(1.2,19.5, "Y-SPLITTER  -  WIRING TABLE AND NOTES", fontsize=14, weight="bold")
    tx, ty = 1.2, 18.4
    hdr = ["Wire", "From", "To", "Signal", "Colour", "Length", "Wire spec"]
    xs = [tx, tx+1.4, tx+3.9, tx+6.4, tx+8.2, tx+10.0, tx+13.6]
    for xx,hh in zip(xs,hdr): ax.text(xx, ty, hh, fontsize=7.5, weight="bold")
    for k, r in enumerate(rows):
        yy = ty - 0.5 - k*0.36
        for xx,v in zip(xs, list(r)+["18 AWG UL1061, insulation OD <= 1.85 mm"]):
            ax.text(xx, yy, v, fontsize=7.5)
    notes = [
     "NOTES",
     "1. EMPTY CAVITIES: " + boards[0]["empty"],
     "   " + boards[1]["empty"],
     "   EPS end: all 8 cavities populated (4x +12V, 4x GND).",
     "2. Board headers are Micro-Fit BMI right-angle (ALLTOP, interchangeable with Molex 44428-0801).",
     "   They do NOT mate with standard Micro-Fit 43025 housings: use Micro-Fit BMI 44133-0800 (or exact equivalent).",
     "3. 18 AWG is the maximum for Micro-Fit 3.0 terminals; wire OD must fit 43030-0038 (UL1061 style).",
     "4. Only splices S1 and S2 are allowed; no other splices, no fuses, no extra components.",
     "5. Expected load: up to ~27 A total at 12 V DC (320 W): ~6.7 A per EPS pin, ~4.5 A per board-side wire.",
     "6. 100% continuity test (every EPS 12V pin to every board 12V cavity, same for GND) + short test 12V to GND.",
     "7. Pin-1 position/orientation of END 2 and END 3 per Molex 44133 drawing: cavity maps must match the",
     "   board-header maps shown (rows T/B relative to PCB).",
     "8. BRANCH ID - MUST: END 2 and END 3 use the same housing but have DIFFERENT cavity maps. Swapping them puts +12V on",
     "   PGD or LED pins and can damage the board. J2000 branch: RED heat-shrink sleeve + printed label 'J2000'.",
     "   J2001 branch: BLUE heat-shrink sleeve + printed label 'J2001'. Sleeve and label within 30 mm of the housing.",
     "9. Please send photos of END 2 and END 3 (mating face, wire colours, sleeve and label visible) before shipping.",
    ]
    for k,t in enumerate(notes):
        ax.text(tx, 9.0-k*0.42, t, fontsize=9 if k==0 else 7.5,
                weight="bold" if k==0 or "MUST" in t else "normal",
                color="#b00000" if "MUST" in t else "black")
    ax.text(28.6, 1.0, f"BC250-PWR-Y  {REV}  sheet 2/2", ha="right", fontsize=7)
    pdf.savefig(fig); plt.close(fig)

with open(os.path.join(OUT, "BOM.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Item","Description","Part number / spec","Qty per cable"])
    w.writerow([1,"Board-side housing, Micro-Fit BMI receptacle 8 ckt (END 2 + END 3)","Molex 44133-0800",2])
    w.writerow([2,"Board-side female crimp terminal 18 AWG","Molex 43030-0038",12])
    w.writerow([3,"PSU-side 8-pin EPS12V male plug housing, EPS keyed (END 1)","Mini-Fit Jr 4.2 mm compatible (extension type)",1])
    w.writerow([4,"PSU-side male crimp terminal 18 AWG, HCS preferred","Molex Mini-Fit Jr 5558 series / HCS or equivalent",8])
    w.writerow([5,"Wire 18 AWG yellow (+12V), trunk",f"UL1061, OD <= 1.85 mm, {L1.split(' ±')[0]}",4])
    w.writerow([6,"Wire 18 AWG black (GND), trunk",f"UL1061, OD <= 1.85 mm, {L1.split(' ±')[0]}",4])
    w.writerow([7,"Wire 18 AWG yellow (+12V), branches",f"UL1061, OD <= 1.85 mm, {L2.split(' ±')[0]}",6])
    w.writerow([8,"Wire 18 AWG black (GND), branches",f"UL1061, OD <= 1.85 mm, {L2.split(' ±')[0]}",6])
    w.writerow([9,"Splice, 10 x 18 AWG (S1 +12V, S2 GND)","Ultrasonic weld or crimp splice",2])
    w.writerow([10,"Adhesive-lined heat-shrink for splices + outer sleeve","3:1 adhesive lined",3])
    w.writerow([11,"Branch ID heat-shrink sleeve, RED (J2000) and BLUE (J2001), ~25 mm","2:1 polyolefin, 1 red + 1 blue",2])
    w.writerow([12,"Printed wire label 'J2000' / 'J2001'","Heat-shrink or wrap-around printed marker",2])
print("ok")
