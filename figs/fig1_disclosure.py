"""Figure 1: what the verifier holds after one age check, under three designs."""
import math
from figkit import *

W, H = 486, 150
f = Fig(W, H)
PW = 150
X = [3, 168, 333]
CY, CH = 25, 76


def header(x0, kicker, title, kcol=MUTE, tcol=NAVY):
    f.caps(x0, 6.2, kicker, fill=kcol, size=5.4, spacing="0.75")
    f.text(x0, 17.8, title, size=9.2, fill=tcol, weight=600)


def dark_card(x0, title, top, mid, deep, rim, wave, kick):
    f.shadow(x0, CY, PW, CH, r=6, dy=1.3, spread=1.9, alpha=0.36, color=deep)
    f.rect(x0, CY, PW, CH, r=6, fill=f.lin([(0, top), (0.55, mid), (1, deep)], 0, 0, 1, 1), stroke=deep, sw=0.7)
    cid = f.clip_rect(x0, CY, PW, CH, 6)
    f.group_open(clip=cid)
    for j in range(10):                      # guilloche: one family of fine waves
        pts = []
        for i in range(0, 73):
            xx = x0 - 4 + i * (PW + 8) / 72
            yy = CY + 6 + j * 7.6 + 5.4 * math.sin(i / 72 * 2 * math.pi * 2.2 + j * 0.6)
            pts.append(f"{xx:.1f},{yy:.1f}")
        f.path("M" + " L".join(pts), stroke=wave, sw=0.32, opacity=0.2)
    f.group_close()
    f.gloss(x0, CY, PW, CH, r=6, strength=0.12, part=0.42)
    f.rect(x0 + 0.9, CY + 0.9, PW - 1.8, CH - 1.8, r=5.2, stroke=rim, sw=0.45, opacity=0.7)
    f.caps(x0 + 10, CY + 11.8, title, fill=kick, size=5.4, spacing="0.9")


def status(x0, rows):
    y = CY + CH + 14.8
    for k, (lab, val, bad) in enumerate(rows):
        yy = y + k * 12.2
        if k:
            f.line(x0, yy - 8.4, x0 + PW, yy - 8.4, stroke=HAIR, sw=0.45)
        if bad:
            f.glossdot(x0 + 3.6, yy - 2.4, 2.9, RED, RED_L, RED_D)
        else:
            f.circle(x0 + 3.6, yy - 2.4, 2.5, fill=WHITE, stroke=NAVY, sw=1.1)
        f.text(x0 + 11.5, yy, lab, size=7.0, fill=INK)
        f.text(x0 + PW, yy, val, size=7.0, fill=RED if bad else NAVY, weight=600, anchor="end")


# ============ A: a scan of the licence (navy and gold) ============
x0 = X[0]
LAB_A = "#BFCBE2"
header(x0, "Common on the web today", "A scan of the licence")
dark_card(x0, "Driving licence", "#21447C", NAVY_M, NAVY_D, NAVY_L, GOLD_L, GOLD_L)
sx, sy = x0 + PW - 17, CY + 10.2                      # seal
f.circle(sx, sy, 5.2, stroke=GOLD_L, sw=0.75)
f.circle(sx, sy, 3.5, stroke=GOLD_L, sw=0.4)
f.path(" ".join(("M" if i == 0 else "L") + f"{sx + (2.7 if i % 2 == 0 else 1.15) * math.sin(i * math.pi / 5):.2f},"
                f"{sy - (2.7 if i % 2 == 0 else 1.15) * math.cos(i * math.pi / 5):.2f}" for i in range(10)) + " Z",
       fill=GOLD_L)
px, py, pw, ph = x0 + 10, CY + 18.5, 31, 40           # photo
f.rect(px, py, pw, ph, r=2.5, fill=f.lin([(0, "#F3F6FA"), (1, "#C3CEDF")]), stroke=GOLD_L, sw=0.6)
pc = f.clip_rect(px, py, pw, ph, 2.5)
f.group_open(clip=pc)
f.circle(px + pw / 2, py + 14.5, 6.6, fill=NAVY_M)
f.path(f"M{px+3:.1f},{py+ph+2:.1f} C{px+3:.1f},{py+25:.1f} {px+pw-3:.1f},{py+25:.1f} {px+pw-3:.1f},{py+ph+2:.1f} Z",
       fill=NAVY_M)
f.group_close()
fx = x0 + 49
rows = [("NAME", "Maria Holder"), ("ADDRESS", "12 Example Street"), ("BORN", "17 March 2004"), ("NUMBER", "D 4471 9920")]
for k, (lab, val) in enumerate(rows):
    yy = CY + 26.0 + k * 10.3
    f.text(fx, yy, lab, size=4.8, fill=LAB_A, weight=600, spacing="0.5")
    f.text(fx + 30.5, yy, val, size=7.0, fill=WHITE, weight=600 if lab == "BORN" else 400)
f.text(x0 + 10, CY + CH - 6.4, "D44719920<<HOLDER<<MARIA<<040317<<<<", size=4.8, fill=LAB_A, family=MONO)
status(x0, [("Birth date", "revealed exactly", True),
            ("Linkable across services", "yes", True),
            ("Issuer", "revealed", True)])

# ============ B: selective disclosure (plum and amber) ============
x0 = X[1]
LAB_B = "#E0CBE2"
header(x0, "ISO/IEC 18013-5 baseline", "Selective disclosure", tcol=PLUM)
dark_card(x0, "mdoc presentation", "#74397A", PLUM, PLUM_D, PLUM_L, GOLD_L, GOLD_L)
f.icon("check", x0 + 9.5, CY + 18.0, s=8.2, color=GOLD_L, sw=1.5)
f.text(x0 + 21, CY + 25.2, "age_over_21", size=6.6, fill=WHITE, family=MONO)
f.text(x0 + 76, CY + 25.2, "true", size=7.6, fill=WHITE, weight=700)
hid = [("name", "9f3a…c21e"), ("address", "41d7…08b5"), ("birth_date", "e6b0…7a94")]
for k, (lab, dig) in enumerate(hid):
    yy = CY + 35.2 + k * 8.5
    f.text(x0 + 10, yy, lab, size=5.6, fill=LAB_B, family=MONO)
    f.rect(x0 + 56, yy - 5.3, 85, 6.9, r=3.4, fill=PLUM_D, stroke=PLUM_L, sw=0.35)
    f.text(x0 + 61, yy - 0.3, f"salted digest  {dig}", size=5.0, fill=LAB_B, family=MONO)
ty = CY + CH - 16.8                                   # the two linkable handles
for (tx, tw, lab) in [(x0 + 9, 64, "signature ~σ~_{I}"), (x0 + 77, 64, "device key pk_{D}")]:
    f.rect(tx, ty, tw, 11.4, r=3, fill=f.lin([(0, "#D7483B"), (1, RED_D)]), stroke="#F0A096", sw=0.5)
    f.icon("link", tx + 3.4, ty + 2.2, s=7.2, color=WHITE, sw=1.05)
    f.text(tx + 13.4, ty + 8.1, lab, size=6.3, fill=WHITE, weight=600)
status(x0, [("Birth date", "hidden", False),
            ("Linkable across services", "yes, same bytes", True),
            ("Issuer", "revealed", True)])

# ============ C: ONE BIT (white and orange) ============
x0 = X[2]
header(x0, "This design", "ONE BIT", kcol=ORANGE_D, tcol=ORANGE_D)
f.shadow(x0, CY, PW, CH, r=6, dy=1.3, spread=2.0, alpha=0.34, color=ORANGE_D)
f.rect(x0, CY, PW, CH, r=6, fill=f.lin([(0, WHITE), (1, "#FFF0E0")]), stroke=ORANGE, sw=1.2)
f.caps(x0 + 10, CY + 11.8, "Zero-knowledge presentation", fill=ORANGE_D, size=5.4, spacing="0.9")
bx, by, bs = x0 + 10, CY + 18.5, 25                   # the bit
f.shadow(bx, by, bs, bs, r=4.5, dy=1.2, spread=1.6, alpha=0.42, color=ORANGE_D)
f.rect(bx, by, bs, bs, r=4.5, fill=f.lin([(0, ORANGE_L), (0.5, ORANGE), (1, ORANGE_D)]), stroke=ORANGE_D, sw=0.6)
f.gloss(bx, by, bs, bs, r=4.5, strength=0.36, part=0.48)
f.text(bx + bs / 2, by + 19.0, "1", size=17.5, fill=WHITE, weight=700, anchor="middle")
f.text(bx + bs + 8, by + 10.6, "age ≥ 21 is true", size=8.6, fill=INK, weight=600)
f.text(bx + bs + 8, by + 20.4, "the only fact disclosed", size=6.6, fill=MUTE)
gy = CY + 51.6                                        # what is never sent
f.caps(x0 + 10, gy, "Never sent", fill=MUTE, size=4.8, spacing="0.7")
f.text(x0 + 47, gy, "name · address · birth date · issuer", size=6.1, fill=SOFT, strike=True)
f.text(x0 + 47, gy + 7.6, "signature · device key · timestamps", size=6.1, fill=SOFT, strike=True)
f.line(x0 + 10, CY + CH - 11.6, x0 + PW - 10, CY + CH - 11.6, stroke=ORANGE_L, sw=0.5)
f.text(x0 + 10, CY + CH - 4.2, "proof ~π~ and a single-use nullifier ~N~", size=6.5, fill=NAVY, weight=600)
status(x0, [("Birth date", "hidden", False),
            ("Linkable across services", "no", False),
            ("Issuer", "hidden, one of ~n~", False)])

f.save("fig1_disclosure")
