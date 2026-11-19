import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle, FancyBboxPatch
import csv, sys, os

OUT = sys.argv[1]
LEN = "150 mm ±5 mm"
Y, K, G = "#e8c000", "#111111", "#bbbbbb"

common_bs = ("Molex Micro-Fit 3.0 BMI receptacle housing 44133-0800 (8 ckt, dual row, 3.0 mm)\n"
             "Terminals: Molex 43030-0038 (female, tin, 18 AWG) - 6 pcs")
cables = [
 dict(id="A", name="EPS12V 8-pin (PSU CPU cable)  ->  BC-250 J2000",
      psu="8-pin EPS12V MALE plug, EPS keyed (Mini-Fit Jr 4.2 mm compatible, extension type)\n"
          "Mates with the PSU's standard 8-pin CPU/EPS cable.\nTerminals: Mini-Fit Jr male (5558 series) for 18 AWG - 6 pcs",
      psu_pins={1:"GND",2:"GND",3:"GND",4:"empty",5:"+12V",6:"+12V",7:"+12V",8:"empty"},
      # board header as documented (PCB down, viewed facing header), pos 1 = pin-1 triangle side
      top=["LED1","12V","12V","12V"], bot=["LED2","GND","GND","GND"],
      wires=[(5,"T2","+12V",Y),(6,"T3","+12V",Y),(7,"T4","+12V",Y),
             (1,"B2","GND",K),(2,"B3","GND",K),(3,"B4","GND",K)],
      empty="T1 (LED1) and B1 (LED2): NO TERMINAL. EPS pins 4 and 8: NO TERMINAL."),
 dict(id="B", name="PCIe 8-pin (PSU PCIe cable)  ->  BC-250 J2001",
      psu="8-pin PCIe MALE plug, PCIe keyed (Mini-Fit Jr 4.2 mm compatible, extension type)\n"
          "Mates with the PSU's standard 8-pin (6+2) PCIe cable.\nTerminals: Mini-Fit Jr male (5558 series) for 18 AWG - 6 pcs",
      psu_pins={1:"+12V",2:"+12V",3:"+12V",4:"empty",5:"GND",6:"empty",7:"GND",8:"GND"},
      top=["12V","12V","12V","PGD"], bot=["GND","GND","GND","GND"],
      wires=[(1,"T1","+12V",Y),(2,"T2","+12V",Y),(3,"T3","+12V",Y),
             (5,"B1","GND",K),(7,"B2","GND",K),(8,"B3","GND",K)],
      empty="T4 (PGD) MUST STAY EMPTY - grounding PGD shuts the board off. B4: no terminal. PCIe pins 4 and 6: NO TERMINAL."),
]

def grid(ax, x, y, labels_top, labels_bot, used, title, sub, mirror=False):
    w, h = 1.5, 1.0
    ax.add_patch(FancyBboxPatch((x-0.25, y-0.3), 4*w+0.5, 2*h+0.65, boxstyle="round,pad=0.05",
                                fc="#f4f4f4", ec="#333"))
    ax.text(x+2*w, y+2*h+0.45, title, ha="center", fontsize=9, weight="bold")
    ax.text(x+2*w, y-0.75, sub, ha="center", fontsize=6.5, style="italic")
    for r,(row,lab) in enumerate([(labels_top,"T"),(labels_bot,"B")]):
        for i in range(4):
            pos = f"{lab}{i+1}"
            col = (3-i) if mirror else i
            cx, cy = x+col*w, y+(1-r)*h
            fn = row[i]
            fill = Y if "12V" in fn and pos in used else (K if fn=="GND" and pos in used else "white")
            ax.add_patch(Rectangle((cx+0.05, cy+0.05), w-0.1, h-0.1, fc=fill, ec="#333"))
            txtc = "white" if fill==K else "black"
            ax.text(cx+w/2, cy+h/2+0.18, pos if pos in used else f"{pos} {fn}", ha="center", va="center", fontsize=7, color=txtc)
            ax.text(cx+w/2, cy+h/2-0.18, fn if pos in used else "NC", ha="center",
                    va="center", fontsize=7.5, color=txtc, weight="bold")
    return w, h

def psu_grid(ax, x, y, pins, title):
    w, h = 1.5, 1.0
    ax.add_patch(FancyBboxPatch((x-0.25, y-0.3), 4*w+0.5, 2*h+0.65, boxstyle="round,pad=0.05",
                                fc="#f4f4f4", ec="#333"))
    ax.text(x+2*w, y+2*h+0.45, title, ha="center", fontsize=9, weight="bold")
    ax.text(x+2*w, y-0.75, "standard pin numbering (EPS12V / PCI-SIG CEM spec)", ha="center", fontsize=6.5, style="italic")
    ax.text(x-0.4, y+1.5*h, "LATCH\nSIDE", ha="right", va="center", fontsize=6, weight="bold")
    for p in range(1,9):
        r = 0 if p>=5 else 1
        i = (p-5) if p>=5 else (p-1)
        cx, cy = x+i*w, y+(1-r)*h
        fn = pins[p]
        fill = Y if fn=="+12V" else (K if fn=="GND" else "white")
        ax.add_patch(Rectangle((cx+0.05, cy+0.05), w-0.1, h-0.1, fc=fill, ec="#333"))
        tc = "white" if fill==K else "black"
        ax.text(cx+w/2, cy+h/2+0.18, f"pin {p}", ha="center", va="center", fontsize=7, color=tc)
        ax.text(cx+w/2, cy+h/2-0.18, fn if fn!="empty" else "NC", ha="center", va="center", fontsize=7.5, color=tc, weight="bold")

with PdfPages(os.path.join(OUT, "BC250_power_cables_drawing.pdf")) as pdf:
    for c in cables:
        fig = plt.figure(figsize=(11.69, 8.27))  # A4 landscape
        ax = fig.add_axes([0,0,1,1]); ax.set_xlim(0,29.7); ax.set_ylim(0,21); ax.axis("off")
        ax.add_patch(Rectangle((0.6,0.6),28.5,19.8, fill=False, lw=1.5))
        ax.text(1.2,19.5, f"CABLE {c['id']}  -  {c['name']}", fontsize=14, weight="bold")
        ax.text(1.2,18.8, "Custom power adapter cable for ASRock/AMD BC-250 board  |  Qty: 1 pc  |  "
                f"Length L = {LEN} (connector face to connector face)", fontsize=9)
        # PSU side connector
        psu_grid(ax, 1.6, 12.2, c["psu_pins"], "END 1 - PSU side (MALE)")
        ax.text(1.2, 10.9, c["psu"], fontsize=7, va="top")
        # board side, documented header view
        used = {wd[1] for wd in c["wires"]}
        grid(ax, 20.6, 12.2, c["top"], c["bot"], used, "END 2 - Board side (to BC-250 header)",
             "cavity map shown as the BOARD HEADER is seen (PCB down, facing header).\n"
             "T = row farther from PCB, B = row closer to PCB. Position 1 = pin-1 triangle side.")
        ax.text(19.2, 10.9, common_bs, fontsize=7, va="top")
        # wires
        for k,(pp,bp,fn,col) in enumerate(c["wires"]):
            yy = 14.0 - k*0.4
            ax.plot([7.8, 20.1], [yy, yy], color=col, lw=3, solid_capstyle="butt")
            if col==Y: ax.plot([7.8,20.1],[yy,yy],color="#806a00",lw=0.4)
            ax.text(14.5, yy+0.07, f"pin {pp}  ->  {bp}   {fn}", ha="center", fontsize=6.5,
                    bbox=dict(fc="white", ec="none", pad=0.5))
        ax.annotate("", xy=(20.1,16.6), xytext=(7.8,16.6), arrowprops=dict(arrowstyle="<->"))
        ax.text(14.5,16.8, f"L = {LEN}", ha="center", fontsize=9, weight="bold")
        # wire table
        tx, ty = 1.2, 8.9
        ax.text(tx, ty, "WIRING TABLE", fontsize=10, weight="bold")
        hdr = ["Wire", "End 1 pin", "End 2 cavity", "Signal", "Wire spec", "Colour"]
        xs = [tx, tx+1.6, tx+4.0, tx+6.6, tx+8.6, tx+15.2]
        for xx,hh in zip(xs,hdr): ax.text(xx, ty-0.6, hh, fontsize=7.5, weight="bold")
        for k,(pp,bp,fn,col) in enumerate(c["wires"]):
            yy = ty-1.0-k*0.4
            row = [f"W{k+1}", f"{pp}", bp, fn, "18 AWG UL1061, insulation OD <= 1.85 mm",
                   "yellow" if col==Y else "black"]
            for xx,v in zip(xs,row): ax.text(xx, yy, v, fontsize=7.5)
        # notes
        notes = [
         "NOTES",
         f"1. EMPTY CAVITIES: {c['empty']}",
         "2. Board header is Micro-Fit BMI right-angle (ALLTOP, interchangeable with Molex 44428-0801).",
         "   It does NOT mate with standard Micro-Fit 43025 housings: use Micro-Fit BMI 44133-0800 (or exact equivalent).",
         "3. 18 AWG is the maximum for Micro-Fit 3.0 terminals; wire OD must fit 43030-0038 (UL1061 style).",
         "4. Wires straight, sleeved or loose bundled; no splices, no fuses, no extra components.",
         "5. 100% continuity + short test (12V to GND) on every cable. Expected load: ~10 A per cable, 12 V DC.",
         "6. Pin-1 position/orientation of END 2 per Molex 44133 drawing: wire cavity map must match the",
         "   board-header map shown (rows T/B relative to PCB). Please send a photo of END 2 before shipping.",
        ]
        for k,n in enumerate(notes):
            ax.text(tx+0 if k else tx, 5.0-k*0.42, n, fontsize=7.5 if k else 9,
                    weight="bold" if k==0 or "MUST" in n else "normal",
                    color="#b00000" if "MUST" in n else "black")
        ax.text(28.6, 1.0, f"BC250-PWR-{c['id']}  rev 2  2026-11-19", ha="right", fontsize=7)
        pdf.savefig(fig); plt.close(fig)

with open(os.path.join(OUT, "BOM.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Item","Description","Part number / spec","Qty per cable A","Qty per cable B"])
    w.writerow([1,"Board-side housing, Micro-Fit BMI receptacle 8 ckt","Molex 44133-0800",1,1])
    w.writerow([2,"Board-side female crimp terminal 18 AWG","Molex 43030-0038",6,6])
    w.writerow([3,"PSU-side 8-pin EPS12V male plug housing, EPS keyed","Mini-Fit Jr 4.2 mm compatible (extension type)",1,0])
    w.writerow([4,"PSU-side 8-pin PCIe male plug housing, PCIe keyed","Mini-Fit Jr 4.2 mm compatible (extension type)",0,1])
    w.writerow([5,"PSU-side male crimp terminal 18 AWG","Molex Mini-Fit Jr 5558 series or equivalent",6,6])
    w.writerow([6,"Wire 18 AWG yellow (+12V)","UL1061, OD <= 1.85 mm, 150 mm","3","3"])
    w.writerow([7,"Wire 18 AWG black (GND)","UL1061, OD <= 1.85 mm, 150 mm","3","3"])
print("ok")
