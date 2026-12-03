"""Figure 2: architecture, trust boundaries and the order of the flows."""
import math
from figkit import *

W, H = 486, 197
f = Fig(W, H)


def dark_panel(x, y, w, h, top, mid, deep, rim, wave=None):
    f.shadow(x, y, w, h, r=6, dy=1.3, spread=1.9, alpha=0.36, color=deep)
    f.rect(x, y, w, h, r=6, fill=f.lin([(0, mix(top, WHITE, 0.10)), (0.55, mid), (1, deep)], 0, 0, 1, 1),
           stroke=deep, sw=0.7)
    if wave:
        cid = f.clip_rect(x, y, w, h, 6)
        f.group_open(clip=cid)
        for j in range(int(h / 7.6) + 2):
            pts = []
            for i in range(0, 61):
                xx = x - 4 + i * (w + 8) / 60
                yy = y + 4 + j * 7.6 + 5.0 * math.sin(i / 60 * 2 * math.pi * 1.7 + j * 0.6)
                pts.append(f"{xx:.1f},{yy:.1f}")
            f.path("M" + " L".join(pts), stroke=mix(mid, wave, 0.16), sw=0.32)
        f.group_close()
    f.rect(x + 0.9, y + 0.9, w - 1.8, h - 1.8, r=5.2, stroke=mix(mid, rim, 0.7), sw=0.45)


def inset(x, y, w, h, deep, rim, bg):
    f.rect(x, y, w, h, r=3.5, fill=mix(bg, deep, 0.9), stroke=mix(bg, rim, 0.9), sw=0.4)


# =============== trust registry (top centre, gold) ===============
RX, RY, RW, RH = 156, 3, 174, 40
f.card(RX, RY, RW, RH, r=5, fill=f.lin([(0, WHITE), (1, "#FBF1D6")]), stroke=GOLD, sw=1.0, shadow_color=GOLD_D)
f.group_open(clip=f.clip_rect(RX, RY, RW, RH, 5))
f.rect(RX, RY, RW, 2.8, r=0, fill=f.lin([(0, GOLD_L), (1, GOLD_D)], 0, 0, 1, 0))
f.group_close()
f.rect(RX, RY, RW, RH, r=5, stroke=GOLD, sw=1.0)
f.icon("log", RX + 7, RY + 8, s=12, color=GOLD_D, sw=1.15)
f.caps(RX + 24, RY + 13.2, "Trust registry R", fill=GOLD_D, size=6.2)
f.text(RX + 24, RY + 22.6, "public, append-only, witnessed log", size=6.6, fill=INK)
f.text(RX + 24, RY + 31.4, "issuer sets, circuit hash ~h~_{C}, verifier certificates", size=6.0, fill=MUTE)
f.text(RX + RW - 7, RY + 13.2, "authorities sign each entry", size=5.7, fill=MUTE, italic=True, anchor="end")

# =============== issuer (left, navy) ===============
IX, IY, IW, IH = 3, 66, 112, 92
LAB_N = "#C2CEE4"
dark_panel(IX, IY, IW, IH, "#21447C", NAVY_M, NAVY_D, NAVY_L, wave=GOLD_L)
f.icon("building", IX + 8, IY + 6.5, s=12.5, color=GOLD_L, sw=1.15)
f.caps(IX + 25, IY + 12.6, "Issuer I", fill=GOLD_L, size=6.4)
f.text(IX + 25, IY + 20.8, "trusted for attributes only", size=5.7, fill=LAB_N, italic=True)
f.text(IX + 9, IY + 35.2, "Motor-vehicle agency or", size=6.7, fill=WHITE)
f.text(IX + 9, IY + 43.6, "national identity provider", size=6.7, fill=WHITE)
inset(IX + 8, IY + 53, IW - 16, 30, NAVY_D, NAVY_L, NAVY_M)
f.icon("key", IX + 13, IY + 61.5, s=11, color=GOLD_L, sw=1.1)
f.text(IX + 28, IY + 65.4, "HSM", size=6.8, fill=WHITE, weight=700)
f.text(IX + 28, IY + 74.6, "signing key sk_{I}", size=6.5, fill=LAB_N)

# =============== holder's phone (centre, orange on a dark bezel) ===============
PX, PY, PW_, PH = 188, 62, 110, 122
f.caps(PX + 4, PY - 4.8, "Holder's phone", fill=ORANGE_D, size=6.2)
f.shadow(PX, PY, PW_, PH, r=13, dy=1.6, spread=2.2, alpha=0.40, color=NAVY_D)
f.rect(PX, PY, PW_, PH, r=13, fill=f.lin([(0, "#3A3F4A"), (0.5, "#1B1E25"), (1, "#0B0C10")], 0, 0, 1, 1),
       stroke="#05060A", sw=0.7)
f.rect(PX + 0.9, PY + 0.9, PW_ - 1.8, PH - 1.8, r=12.2, stroke=mix("#1B1E25", "#8A919E", 0.6), sw=0.4)
SX, SY, SW_, SH = PX + 4.2, PY + 4.2, PW_ - 8.4, PH - 8.4
f.rect(SX, SY, SW_, SH, r=9.5, fill=f.lin([(0, WHITE), (1, "#FFF3E6")]), stroke="#05060A", sw=0.5)
f.rect(PX + PW_ / 2 - 11, SY + 3.2, 22, 4.4, r=2.2, fill="#0B0C10")
# wallet
WX, WY, WW, WH = SX + 6, SY + 12.5, SW_ - 12, 47
f.card(WX, WY, WW, WH, r=4.5, fill=WHITE, stroke=ORANGE, sw=1.0, spread=1.2, alpha=0.22, shadow_color=ORANGE_D,
       bg="#FFFAF4")
f.group_open(clip=f.clip_rect(WX, WY, WW, WH, 4.5))
f.rect(WX, WY, WW, 2.8, r=0, fill=f.lin([(0, ORANGE_L), (1, ORANGE_D)], 0, 0, 1, 0))
f.group_close()
f.rect(WX, WY, WW, WH, r=4.5, stroke=ORANGE, sw=1.0)
f.icon("shield", WX + 5.5, WY + 6, s=11, color=ORANGE_D, sw=1.15)
f.text(WX + 20, WY + 14.4, "Wallet W", size=7.6, fill=INK, weight=700)
f.text(WX + 7, WY + 25.2, "credential (mdoc)", size=6.5, fill=INK)
f.text(WX + 7, WY + 33.4, "holder seed ~s~", size=6.5, fill=INK)
f.text(WX + 7, WY + 41.6, "zero-knowledge prover", size=6.5, fill=INK)
# secure hardware
HX, HY, HW, HH = SX + 6, WY + WH + 13, SW_ - 12, 36
f.shadow(HX, HY, HW, HH, r=4.5, dy=1.0, spread=1.3, alpha=0.30, color=GOLD_D, bg="#FFF5EA")
f.rect(HX, HY, HW, HH, r=4.5, fill=f.sheen([(0, "#F6DE9C"), (0.5, GOLD_L), (1, "#D2A63C")], strength=0.4, part=0.45),
       stroke=GOLD_D, sw=0.8)
f.icon("chip", HX + 5, HY + 4.5, s=12.5, color=NAVY_D, sw=1.1)
f.text(HX + 21, HY + 12.6, "Secure hardware", size=7.0, fill=NAVY_D, weight=700)
f.text(HX + 5.2, HY + 22.8, "device key sk_{D}, never exported;", size=5.9, fill=NAVY_D)
f.text(HX + 5.2, HY + 30.4, "signs only after a user check", size=5.9, fill=NAVY_D)
# step 4 between wallet and secure hardware
f.arrow(WX + 22, WY + WH + 1.2, WX + 22, HY - 1.2, stroke=ORANGE_D, sw=1.2, both=True)
f.ring(WX + 35, WY + WH + 6.5, 4, color=ORANGE_D, r=4.6, size=6.4)
f.text(WX + 42.5, WY + WH + 8.8, "sign the session", size=6.0, fill=ORANGE_D, weight=600)

# =============== verifier domain (right, plum) ===============
VX, VY, VW, VH = 371, 66, 112, 92
LAB_P = "#E2CEE4"
dark_panel(VX, VY, VW, VH, "#74397A", PLUM, PLUM_D, PLUM_L, wave=GOLD_L)
f.icon("server", VX + 8, VY + 6.5, s=12.5, color=GOLD_L, sw=1.15)
f.caps(VX + 25, VY + 12.6, "Verifier domain", fill=GOLD_L, size=6.4)
f.text(VX + 25, VY + 20.8, "not trusted for privacy", size=5.7, fill=LAB_P, italic=True)
inset(VX + 8, VY + 27, VW - 16, 25, PLUM_D, PLUM_L, PLUM)
f.icon("browser", VX + 12.5, VY + 32.5, s=11, color=GOLD_L, sw=1.05)
f.text(VX + 27, VY + 37.4, "Browser or app", size=6.8, fill=WHITE, weight=700)
f.text(VX + 27, VY + 46.0, "reports the origin ~o~", size=6.2, fill=LAB_P)
inset(VX + 8, VY + 58, VW - 16, 27, PLUM_D, PLUM_L, PLUM)
f.icon("check", VX + 13, VY + 65.5, s=10, color=GOLD_L, sw=1.4)
f.text(VX + 27, VY + 68.6, "Verifier V", size=6.8, fill=WHITE, weight=700)
f.text(VX + 27, VY + 77.6, "checks the proof", size=6.2, fill=LAB_P)

# =============== flows ===============
# 0: keys are logged (issuer -> registry)
f.flow([(IX + IW / 2, IY), (IX + IW / 2, RY + 14), (RX - 2.5, RY + 14)], stroke=GOLD_D, sw=1.1, radius=6)
f.plate(IX + IW / 2 + 6, RY + 10.2, "issuer keys are logged", size=6.0, fill=GOLD_D, weight=600)
# 2: daily sync (registry -> phone, registry -> verifier)
f.arrow(PX + PW_ - 18, RY + RH + 1.5, PX + PW_ - 18, PY - 1.5, stroke=GOLD_D, sw=1.3)
f.ring(PX + PW_ - 6.5, RY + RH + 9.2, 2, color=GOLD_D, r=4.4, size=6.2)
f.flow([(RX + RW + 1.5, RY + 14), (VX + VW / 2, RY + 14), (VX + VW / 2, VY - 2)], stroke=GOLD_D, sw=1.3, radius=6)
f.ring(RX + RW + 14, RY + 14, 2, color=GOLD_D)
f.plate(RX + RW + 22, RY + 10.2, "daily sync, the same", size=6.0, fill=GOLD_D, weight=600)
f.plate(RX + RW + 22, RY + 23.4, "public data for everyone", size=6.0, fill=GOLD_D, weight=600)
# 1: issuance (issuer -> wallet)
y1 = WY + 13
f.arrow(IX + IW + 1.5, y1, PX - 2, y1, stroke=NAVY, sw=1.4)
f.ring(IX + IW + 13, y1 - 10.5, 1, color=NAVY)
f.text(IX + IW + 21, y1 - 8.2, "issue credential", size=6.4, fill=NAVY, weight=600)
f.text(IX + IW + 8, y1 + 9.4, "once per device,", size=5.9, fill=MUTE)
f.text(IX + IW + 8, y1 + 16.6, "renewed 3-weekly", size=5.9, fill=MUTE)
# 3: request (browser -> wallet)
y3 = VY + 39.5
f.arrow(VX - 1.5, y3, PX + PW_ + 2, y3, stroke=PLUM, sw=1.4)
f.ring(PX + PW_ + 13, y3 - 10.5, 3, color=PLUM)
f.text(PX + PW_ + 21, y3 - 8.2, "signed request", size=6.4, fill=PLUM, weight=600)
# 5: sealed proof (wallet -> verifier)
y5 = VY + 71.5
f.arrow(PX + PW_ + 2, y5, VX - 1.5, y5, stroke=ORANGE_D, sw=1.5)
f.ring(PX + PW_ + 13, y5 - 10.5, 5, color=ORANGE_D)
f.text(PX + PW_ + 21, y5 - 8.2, "sealed proof", size=6.4, fill=ORANGE_D, weight=600)
f.text(PX + PW_ + 8, y5 + 9.4, "no attribute inside", size=5.9, fill=MUTE)
# 6: the decision
bx, by = VX + VW - 22, VY + VH + 14
f.arrow(bx + 7, VY + VH + 1.5, bx + 7, by - 1.5, stroke=PLUM, sw=1.4)
f.shadow(bx, by, 14, 14, r=3, dy=0.9, spread=1.2, alpha=0.4, color=ORANGE_D)
f.rect(bx, by, 14, 14, r=3, fill=f.sheen([(0, ORANGE_L), (0.5, ORANGE), (1, ORANGE_D)], strength=0.36, part=0.48),
       stroke=ORANGE_D, sw=0.5)
f.text(bx + 7, by + 10.8, "1", size=10, fill=WHITE, weight=700, anchor="middle")
f.ring(bx - 9, by + 7, 6, color=PLUM)
f.text(bx - 17.5, by + 5.4, "accept or reject:", size=6.3, fill=INK, anchor="end")
f.text(bx - 17.5, by + 12.8, "one bit", size=6.6, fill=INK, weight=700, anchor="end")

# =============== no phone-home ===============
yb = 190.5
xe = VX + 14
f.path(f"M{IX + 30:.1f},{IY + IH + 1.5:.1f} L{IX + 30:.1f},{yb:.1f} L{xe:.1f},{yb:.1f} L{xe:.1f},{VY + VH + 13.5:.1f}",
       stroke=RED, sw=1.1, dash="3.4 2.4", cap="butt", join="round")
cyx = VY + VH + 8.6
f.circle(xe, cyx, 5.0, fill=WHITE, stroke=RED, sw=1.1)
f.line(xe - 2.5, cyx - 2.5, xe + 2.5, cyx + 2.5, stroke=RED, sw=1.3, cap="round")
f.line(xe - 2.5, cyx + 2.5, xe + 2.5, cyx - 2.5, stroke=RED, sw=1.3, cap="round")
f.text(IX + 38, IY + IH + 14.6, "No contact with any verifier", size=6.3, fill=RED, weight=600)
f.text(IX + 38, IY + IH + 23.0, "the issuer never learns where a credential is used", size=6.0, fill=RED)

f.save("fig2_architecture")
