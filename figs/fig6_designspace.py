"""Figure: candidate proof routes, prover time and proof size on log scales.

Figures as reported by the authors, each on their own hardware:
  Crescent (ePrint 2024/2013, Table 1): mDL prepare 149.7 s once, show 42.7 ms, show proof 1727 B
  zk-creds (IEEE S&P 2023, Table 3): show 98 ms (bar) to 143 ms (video), proof about 744 B
  Longfellow v1 (IACR CiC 2026, Table 13): 1170 ms on a Pixel 6 Pro; proof 360,660 B (v7 test vector)
  Longfellow v2 (pull request 217, merged 24 Oct 2026): 270 ms and 213,204 B, against 468 ms and
      360,428 B for v1 on the same (unstated) machine; "indicative numbers, not a controlled benchmark"
"""
import math
from figkit import *

W, H = 486, 130
f = Fig(W, H)

A0, A1 = 196, 338          # prover-time panel
B0, B1 = 366, 458          # proof-size panel
ROW_Y = [36, 58, 82, 103]
TOPY, AX_Y = 18, 116
BAND = "#FFF4E6"


def ax_time(ms):           # 10 ms .. 1,000,000 ms
    return A0 + (math.log10(ms) - 1) / 5 * (A1 - A0)


def ax_size(b):            # 100 B .. 1,000,000 B
    return B0 + (math.log10(b) - 2) / 4 * (B1 - B0)


# ---------- the chosen route gets a warm band ----------
f.rect(0.6, ROW_Y[2] - 11.4, W - 1.2, 41.8, r=4, fill=BAND, stroke=ORANGE_L, sw=0.6)

# ---------- panel titles, grid, ticks ----------
f.caps(A0, 8.6, "Prover time", fill=NAVY, size=6.3)
f.text(A0 + 54, 8.6, "logarithmic scale", size=6.0, fill=MUTE, italic=True)
f.caps(B0, 8.6, "Proof size", fill=NAVY, size=6.3)
f.text(B0 + 47, 8.6, "logarithmic scale", size=6.0, fill=MUTE, italic=True)
for ms, lab in [(10, "10 ms"), (100, "100 ms"), (1e3, "1 s"), (1e4, "10 s"), (1e5, "100 s"), (1e6, "1,000 s")]:
    x = ax_time(ms)
    f.line(x, TOPY, x, AX_Y, stroke=HAIR, sw=0.5)
    f.text(x, AX_Y + 9.0, lab, size=6.1, fill=MUTE, anchor="middle")
for b, lab in [(1e2, "100 B"), (1e3, "1 KB"), (1e4, "10 KB"), (1e5, "100 KB"), (1e6, "1 MB")]:
    x = ax_size(b)
    f.line(x, TOPY, x, AX_Y, stroke=HAIR, sw=0.5)
    f.text(x, AX_Y + 9.0, lab, size=6.1, fill=MUTE, anchor="middle")
f.line(A0, AX_Y, A1, AX_Y, stroke=NAVY, sw=1.0)
f.line(B0, AX_Y, B1, AX_Y, stroke=NAVY, sw=1.0)

# ---------- rows: one hue each ----------
C_NAVY = (NAVY_L, NAVY_M, NAVY_D)
C_PLUM = (PLUM_L, PLUM_M, PLUM_D)
C_ORAN = (ORANGE_L, ORANGE, ORANGE_D)
C_GOLD = (GOLD_L, GOLD, GOLD_D)
ROWS = [
    ("Groth16 over the ECDSA licence", "Crescent", "trusted setup, 1.1 GB proving key", True, C_NAVY),
    ("Groth16, credential built for SNARKs", "zk-creds", "trusted setup, new issuance needed", True, C_PLUM),
    ("Sumcheck + Ligero over the ECDSA licence", "Longfellow v1", "no setup; the route ONE BIT takes", False, C_ORAN),
    ("The same, second-generation prover", "Longfellow v2", "no setup; October 2026", False, C_GOLD),
]
for (name, who, sub, trusted, col), y in zip(ROWS, ROW_Y):
    f.rect(5, y - 8.4, 2.6, 17.2, r=1.2, fill=f.lin([(0, col[0]), (1, col[2])]))
    f.text(12, y - 1.8, name, size=7.2, fill=INK, weight=600)
    if trusted:
        f.icon("key", 12, y + 1.6, s=7.6, color=RED, sw=1.05)
    else:
        f.icon("check", 12, y + 1.9, s=7.0, color=col[2], sw=1.4)
    f.text(22.5, y + 7.6, f"**{who}**: {sub}", size=6.2, fill=MUTE)


def stem(x0, x1, y, col):
    f.rect(x0, y - 2.0, x1 - x0, 4.0, r=2.0, fill=f.lin([(0, col[0]), (0.45, col[1]), (1, col[2])]))


def dot(x, y, col, r=3.9):
    f.glossdot(x, y, r, col[1], col[0], col[2])


def val(x, y, s, col, bg=WHITE):
    f.plate(x + 6.8, y + 2.4, s, size=6.8, fill=col[2], weight=600, bg=bg, pad=1.6)


# row 1: Crescent (navy)
y = ROW_Y[0]
xa, xb = ax_time(42.7), ax_time(149700)
f.line(xa, y, xb - 5, y, stroke=NAVY_M, sw=1.0, dash="2.4 2.2")
stem(A0, xa, y, C_NAVY); dot(xa, y, C_NAVY)
f.path(f"M{xb:.1f},{y-4.8:.1f} L{xb+4.8:.1f},{y:.1f} L{xb:.1f},{y+4.8:.1f} L{xb-4.8:.1f},{y:.1f} Z",
       stroke=NAVY_M, sw=1.4, fill=WHITE, join="miter")
f.plate(xa - 2, y + 11.0, "42.7 ms per show", size=6.8, fill=NAVY_D, weight=600, pad=1.6)
f.plate(xb + 5, y - 7.4, "149.7 s first, once per credential", size=6.8, fill=NAVY_D, weight=600, anchor="end", pad=1.6)
xs = ax_size(1727)
stem(B0, xs, y, C_NAVY); dot(xs, y, C_NAVY); val(xs, y, "1.7 KB", C_NAVY)
# row 2: zk-creds (plum)
y = ROW_Y[1]
xa, xb = ax_time(98), ax_time(143)
stem(A0, xb, y, C_PLUM); dot(xa, y, C_PLUM); dot(xb, y, C_PLUM)
val(xb, y, "98 to 143 ms", C_PLUM)
xs = ax_size(744)
stem(B0, xs, y, C_PLUM); dot(xs, y, C_PLUM); val(xs, y, "0.74 KB", C_PLUM)
# row 3: Longfellow v1 (orange)
y = ROW_Y[2]
xa = ax_time(1170)
stem(A0, xa, y, C_ORAN); dot(xa, y, C_ORAN, 4.2); val(xa, y, "1.17 s on a Pixel 6 Pro", C_ORAN, bg=BAND)
xs = ax_size(360660)
stem(B0, xs, y, C_ORAN); dot(xs, y, C_ORAN, 4.2); val(xs, y, "0.36 MB", C_ORAN, bg=BAND)
# row 4: Longfellow v2 (gold)
y = ROW_Y[3]
xa = ax_time(270)
stem(A0, xa, y, C_GOLD); dot(xa, y, C_GOLD, 4.2); val(xa, y, "0.27 s; v1 takes 0.47 s on that machine", C_GOLD, bg=BAND)
xs = ax_size(213204)
stem(B0, xs, y, C_GOLD); dot(xs, y, C_GOLD, 4.2); val(xs, y, "0.21 MB", C_GOLD, bg=BAND)

# ---------- legend (top left) ----------
ly = 8.6
f.glossdot(8.5, ly - 2.2, 2.8, MUTE, SOFT, INK)
f.text(14.5, ly, "each presentation", size=6.1, fill=MUTE)
f.path(f"M70,{ly-5.8:.1f} L73.6,{ly-2.2:.1f} L70,{ly+1.4:.1f} L66.4,{ly-2.2:.1f} Z", stroke=MUTE, sw=1.1, fill=WHITE,
       join="miter")
f.text(77.5, ly, "once per credential", size=6.1, fill=MUTE)
f.icon("key", 132, ly - 6.4, s=7.6, color=RED, sw=1.05)
f.text(142.5, ly, "trusted setup", size=6.1, fill=MUTE)

f.save("fig6_designspace")
