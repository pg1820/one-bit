"""Figure 1 (opening figure): what the verifier holds after one age check, under three designs.

Drawn at the full text width of the report (504 pt), so every size below is the printed size.
"""
import math
from figkit import *

W, H = 504, 190
f = Fig(W, H)
PW = 158
X = [3, 173, 343]
CY, CH = 31, 108


def header(x0, kicker, title, kcol=MUTE, tcol=NAVY):
    f.caps(x0 + 1, 7.4, kicker, fill=kcol, size=6.4, spacing="0.8")
    f.text(x0 + 1, 22.6, title, size=12.2, fill=tcol, weight=600)


def dark_card(x0, title, top, mid, deep, rim, wave, kick):
    f.shadow(x0, CY, PW, CH, r=7, dy=1.5, spread=2.2, alpha=0.38, color=deep)
    f.rect(x0, CY, PW, CH, r=7, fill=f.lin([(0, mix(top, WHITE, 0.12)), (0.55, mid), (1, deep)], 0, 0, 1, 1),
           stroke=deep, sw=0.8)
    cid = f.clip_rect(x0, CY, PW, CH, 7)
    f.group_open(clip=cid)
    for j in range(13):                      # guilloche: one family of fine waves
        pts = []
        for i in range(0, 81):
            xx = x0 - 4 + i * (PW + 8) / 80
            yy = CY + 5 + j * 8.6 + 6.0 * math.sin(i / 80 * 2 * math.pi * 2.2 + j * 0.6)
            pts.append(f"{xx:.1f},{yy:.1f}")
        f.path("M" + " L".join(pts), stroke=mix(mid, wave, 0.20), sw=0.36)
    f.group_close()
    f.rect(x0 + 1.0, CY + 1.0, PW - 2.0, CH - 2.0, r=6.1, stroke=mix(mid, rim, 0.75), sw=0.5)
    f.caps(x0 + 12, CY + 14.6, title, fill=kick, size=6.4, spacing="1.0")


def status(x0, rows):
    y = CY + CH + 17.2
    for k, (lab, val, bad) in enumerate(rows):
        yy = y + k * 14.2
        if k:
            f.line(x0, yy - 9.6, x0 + PW, yy - 9.6, stroke=HAIR, sw=0.5)
        if bad:
            f.glossdot(x0 + 4.2, yy - 2.7, 3.3, RED, RED_L, RED_D)
        else:
            f.circle(x0 + 4.2, yy - 2.7, 2.9, fill=WHITE, stroke=NAVY, sw=1.25)
        f.text(x0 + 13, yy, lab, size=7.9, fill=INK)
        f.text(x0 + PW, yy, val, size=7.9, fill=RED if bad else NAVY, weight=600, anchor="end")


# ============ A: a scan of the licence (navy and gold) ============
x0 = X[0]
LAB_A = "#C3CEE4"
header(x0, "Common on the web today", "A scan of the licence")
dark_card(x0, "Driving licence", "#21447C", NAVY_M, NAVY_D, NAVY_L, GOLD_L, GOLD_L)
sx, sy = x0 + PW - 19, CY + 12.6                      # seal
f.circle(sx, sy, 6.6, stroke=GOLD_L, sw=0.9)
f.circle(sx, sy, 4.5, stroke=GOLD_L, sw=0.5)
f.path(" ".join(("M" if i == 0 else "L") + f"{sx + (3.4 if i % 2 == 0 else 1.45) * math.sin(i * math.pi / 5):.2f},"
                f"{sy - (3.4 if i % 2 == 0 else 1.45) * math.cos(i * math.pi / 5):.2f}" for i in range(10)) + " Z",
       fill=GOLD_L)
px, py, pw, ph = x0 + 12, CY + 23.5, 38, 49           # photo
f.rect(px, py, pw, ph, r=3, fill=f.lin([(0, "#F3F6FA"), (1, "#C3CEDF")]), stroke=GOLD_L, sw=0.8)
pc = f.clip_rect(px, py, pw, ph, 3)
f.group_open(clip=pc)
f.circle(px + pw / 2, py + 17.5, 8.0, fill=NAVY_M)
f.path(f"M{px+3.5:.1f},{py+ph+2:.1f} C{px+3.5:.1f},{py+30:.1f} {px+pw-3.5:.1f},{py+30:.1f} {px+pw-3.5:.1f},{py+ph+2:.1f} Z",
       fill=NAVY_M)
f.group_close()
fx = x0 + 59
rows = [("NAME", "Maria Holder"), ("ADDRESS", "12 Example Street"), ("BORN", "17 March 2004"), ("NUMBER", "D 4471 9920")]
for k, (lab, val) in enumerate(rows):
    yl = CY + 28.4 + k * 18.1
    f.text(fx, yl, lab, size=6.2, fill=LAB_A, weight=600, spacing="0.6")
    f.text(fx, yl + 7.9, val, size=8.3, fill=WHITE, weight=700 if lab == "BORN" else 600)
f.text(x0 + 12, CY + CH - 5.6, "D44719920<<HOLDER<<MARIA<<040317<<", size=6.2, fill=LAB_A, family=MONO)
status(x0, [("Birth date", "revealed exactly", True),
            ("Linkable across services", "yes", True),
            ("Issuer", "revealed", True)])

# ============ B: selective disclosure (plum and amber) ============
x0 = X[1]
LAB_B = "#E4D0E6"
header(x0, "ISO/IEC 18013-5 baseline", "Selective disclosure", tcol=PLUM)
dark_card(x0, "mdoc presentation", "#74397A", PLUM, PLUM_D, PLUM_L, GOLD_L, GOLD_L)
f.icon("check", x0 + 11.5, CY + 22.6, s=10, color=GOLD_L, sw=1.7)
f.text(x0 + 25, CY + 31.4, "age_over_21", size=7.8, fill=WHITE, family=MONO)
f.text(x0 + 89, CY + 31.4, "true", size=9.2, fill=WHITE, weight=700)
hid = [("name", "9f3a…c21e"), ("address", "41d7…08b5"), ("birth_date", "e6b0…7a94")]
for k, (lab, dig) in enumerate(hid):
    yy = CY + 46.4 + k * 12.6
    f.text(x0 + 12, yy, lab, size=6.5, fill=LAB_B, family=MONO)
    f.rect(x0 + 54.5, yy - 6.9, 92.5, 9.4, r=4.7, fill=PLUM_D, stroke=mix(PLUM, PLUM_L, 0.8), sw=0.45)
    f.text(x0 + 59, yy - 0.2, f"salted digest {dig}", size=6.2, fill=LAB_B, family=MONO)
ty = CY + CH - 22.6                                   # the two linkable handles
for (tx, tw, lab) in [(x0 + 11, 66, "signature ~σ~_{I}"), (x0 + 81, 66, "device key pk_{D}")]:
    f.rect(tx, ty, tw, 14.2, r=3.6, fill=f.lin([(0, "#DB4E40"), (1, RED_D)]), stroke="#F0A096", sw=0.6)
    f.icon("link", tx + 4.2, ty + 2.8, s=8.6, color=WHITE, sw=1.2)
    f.text(tx + 16, ty + 9.9, lab, size=7.2, fill=WHITE, weight=600)
status(x0, [("Birth date", "hidden", False),
            ("Linkable across services", "yes, same bytes", True),
            ("Issuer", "revealed", True)])

# ============ C: ONE BIT (white and orange) ============
x0 = X[2]
header(x0, "This design", "ONE BIT", kcol=ORANGE_D, tcol=ORANGE_D)
f.shadow(x0, CY, PW, CH, r=7, dy=1.5, spread=2.4, alpha=0.40, color=ORANGE_D)
f.rect(x0, CY, PW, CH, r=7, fill=f.lin([(0, WHITE), (1, "#FFEEDB")]), stroke=ORANGE, sw=1.5)
f.caps(x0 + 12, CY + 14.6, "Zero-knowledge presentation", fill=ORANGE_D, size=6.4, spacing="0.85")
bx, by, bs = x0 + 12, CY + 23.5, 35                   # the bit
f.shadow(bx, by, bs, bs, r=6, dy=1.5, spread=2.0, alpha=0.46, color=ORANGE_D, bg="#FFFAF4")
f.rect(bx, by, bs, bs, r=6, fill=f.sheen([(0, ORANGE_L), (0.5, ORANGE), (1, ORANGE_D)], strength=0.40, part=0.5),
       stroke=ORANGE_D, sw=0.8)
f.rect(bx + 1.1, by + 1.1, bs - 2.2, bs - 2.2, r=5.0, stroke=mix(ORANGE, WHITE, 0.45), sw=0.5)
f.text(bx + bs / 2, by + 26.4, "1", size=25, fill=WHITE, weight=700, anchor="middle")
f.text(bx + bs + 9, by + 14.6, "age ≥ 21 is true", size=10.6, fill=INK, weight=700)
f.text(bx + bs + 9, by + 26.6, "the only fact disclosed", size=7.6, fill=MUTE)
gy = CY + 69.4                                        # what is never sent
f.caps(x0 + 12, gy, "Never sent", fill=ORANGE_D, size=6.2, spacing="0.8")
f.text(x0 + 12, gy + 9.0, "name · address · birth date · issuer", size=7.0, fill=SOFT, strike=True)
f.text(x0 + 12, gy + 17.4, "signature · device key · timestamps", size=7.0, fill=SOFT, strike=True)
f.line(x0 + 12, CY + CH - 17.0, x0 + PW - 12, CY + CH - 17.0, stroke=ORANGE_L, sw=0.6)
f.text(x0 + 12, CY + CH - 7.4, "proof ~π~ and a single-use nullifier ~N~", size=7.3, fill=NAVY, weight=600)
status(x0, [("Birth date", "hidden", False),
            ("Linkable across services", "no", False),
            ("Issuer", "hidden, one of ~n~", False)])

for xa in (X[0] + PW + (X[1] - X[0] - PW) / 2, X[1] + PW + (X[2] - X[1] - PW) / 2):
    ym = CY + CH / 2
    f.path(f"M{xa - 1.7:.2f},{ym - 4.2:.2f} L{xa + 1.9:.2f},{ym:.2f} L{xa - 1.7:.2f},{ym + 4.2:.2f}", stroke=SOFT, sw=1.3,
           cap="round", join="round")

f.save("fig1_disclosure")
