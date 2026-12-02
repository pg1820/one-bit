"""Figure: the statement proved. Public input, private witness, six constraints."""
from figkit import *

W, H = 486, 171
f = Fig(W, H)

LX, LW = 2, 110            # public-input card
CX, CW = 158, 170          # the circuit, drawn as a chip
RX, RW = 374, 110          # private-witness card
TOP, BOT = 2, 141
R0, R1 = TOP + 25, BOT - 5 # rows live between these two lines
RH = R1 - R0
LAB_N = "#C2CEE4"
TILE_H = 15.0


def list_card(x, w, title, sym, sub, light, base, dark, tint):
    h = BOT - TOP
    f.card(x, TOP, w, h, r=5, fill=f.lin([(0, WHITE), (1, tint)]), stroke=base, sw=1.0, shadow_color=dark)
    f.group_open(clip=f.clip_rect(x, TOP, w, h, 5))
    f.rect(x, TOP, w, 2.8, r=0, fill=f.lin([(0, light), (1, dark)], 0, 0, 1, 0))
    f.group_close()
    f.rect(x, TOP, w, h, r=5, stroke=base, sw=1.0)
    tw = f.caps(x + 7, TOP + 12.2, title, fill=dark, size=6.2)
    f.text(x + 7 + tw + 3.5, TOP + 12.4, sym, size=7.6, fill=dark)
    f.text(x + 7, TOP + 20.4, sub, size=5.8, fill=MUTE, italic=True)


def trace(pts, col, sw=0.95, r=2.3, halo=False):
    """A wire along right-angled segments with rounded corners (drawn like a board trace)."""
    d = f"M{pts[0][0]:.2f},{pts[0][1]:.2f}"
    for k in range(1, len(pts) - 1):
        (x0, y0), (x1, y1), (x2, y2) = pts[k - 1], pts[k], pts[k + 1]
        l1 = abs(x1 - x0) + abs(y1 - y0); l2 = abs(x2 - x1) + abs(y2 - y1)
        rr = min(r, l1 / 2, l2 / 2)
        ax, ay = x1 - (x1 - x0) / l1 * rr, y1 - (y1 - y0) / l1 * rr
        bx, by = x1 + (x2 - x1) / l2 * rr, y1 + (y2 - y1) / l2 * rr
        d += f" L{ax:.2f},{ay:.2f} Q{x1:.2f},{y1:.2f} {bx:.2f},{by:.2f}"
    d += f" L{pts[-1][0]:.2f},{pts[-1][1]:.2f}"
    if halo:
        f.path(d, stroke=WHITE, sw=sw + 2.4, cap="butt")
    f.path(d, stroke=col, sw=sw, cap="butt")


def route(xs, ys, xc, xt, yt, col, halo=False):
    """Leave the card at (xs, ys), turn at channel xc, enter the pin at (xt, yt)."""
    if abs(ys - yt) < 0.05:
        trace([(xs, ys), (xt, yt)], col)
    else:
        trace([(xs, ys), (xc, ys), (xc, yt), (xt, yt)], col, halo=halo)


def pin(side, y):
    """A gold pin on the edge of the chip, with a short trace to the constraint tile."""
    g = f.lin([(0, GOLD_L), (1, GOLD_D)])
    if side == "L":
        f.line(CX + 1.0, y, CX + 8, y, stroke=GOLD_L, sw=0.45, opacity=0.75)
        f.rect(CX - 3.4, y - 1.45, 4.6, 2.9, r=0.9, fill=g, stroke=GOLD_D, sw=0.3)
    else:
        f.line(CX + CW - 8, y, CX + CW - 1.0, y, stroke=GOLD_L, sw=0.45, opacity=0.75)
        f.rect(CX + CW - 1.2, y - 1.45, 4.6, 2.9, r=0.9, fill=g, stroke=GOLD_D, sw=0.3)


def mso_tab(xr, yc, on_dark=True):
    """The small tag that stands for the signed object; xr is its right edge."""
    w, h = 17.5, 8.2
    f.rect(xr - w, yc - h / 2, w, h, r=2.2, fill=f.lin([(0, ORANGE_L), (0.5, ORANGE), (1, ORANGE_D)]),
           stroke=ORANGE_D, sw=0.4)
    f.text(xr - w / 2, yc + 1.95, "MSO", size=5.4, fill=WHITE, weight=700, anchor="middle", spacing="0.25")


# =============================== the chip ===============================
ch = BOT - TOP
f.shadow(CX, TOP, CW, ch, r=7, dy=1.4, spread=2.0, alpha=0.38, color=NAVY_D)
f.rect(CX, TOP, CW, ch, r=7, fill=f.lin([(0, "#21447C"), (0.55, NAVY_M), (1, NAVY_D)], 0, 0, 1, 1),
       stroke=NAVY_D, sw=0.7)
f.gloss(CX, TOP, CW, ch, r=7, strength=0.13, part=0.32)
f.rect(CX + 0.9, TOP + 0.9, CW - 1.8, ch - 1.8, r=6.2, stroke=NAVY_L, sw=0.45, opacity=0.7)
f.icon("chip", CX + 8, TOP + 5.4, s=12, color=GOLD_L, sw=1.1)
tw = f.caps(CX + 24.5, TOP + 14.4, "Circuit", fill=GOLD_L, size=6.4)
f.text(CX + 24.5 + tw + 3.5, TOP + 14.6, "~C~_{age}", size=7.8, fill=WHITE)
f.text(CX + CW - 9, TOP + 14.4, "hash ~h~_{C} is in the log", size=5.9, fill=LAB_N, italic=True, anchor="end")

CONS = [("C1", "issuer signature ~σ~_{I} on the MSO verifies", True),
        ("C2", "issuer key pk_{I} is one of the set IS", False),
        ("C3", "credential is valid on day ~d~", True),
        ("C4", "signed birth date is on or before ~T~", True),
        ("C5", "device key pk_{D} signed transcript ~τ~", True),
        ("C6", "~N~ = H(~s~ ‖ rp ‖ ~d~ ‖ ~i~), ~i~ < ~L~, ~s~ committed", True)]
pitch_c = RH / len(CONS)
cy = {}
for k, (tagname, txt, reads_mso) in enumerate(CONS):
    y = R0 + pitch_c * k + (pitch_c - TILE_H) / 2
    cy[tagname] = y + TILE_H / 2
    f.rect(CX + 8, y, CW - 16, TILE_H, r=3, fill=NAVY_D, stroke=NAVY_L, sw=0.4)
    f.text(CX + 13, y + 10.1, tagname, size=6.9, fill=GOLD_L, weight=700)
    f.text(CX + 27.5, y + 10.1, txt, size=6.45, fill=WHITE)
    if reads_mso:
        mso_tab(CX + CW - 11, y + TILE_H / 2)

# =============================== public input (left) ===============================
list_card(LX, LW, "Public input", "~x~", "what the verifier checks against", PLUM_L, PLUM_M, PLUM_D, "#F8EFF8")
XS_L, XT_L = LX + LW + 1.9, CX - 3.4
# (symbol, description, [(constraint, pin offset, turning channel)]); upper wires turn nearer the chip
PUB = [("IS", "accepted issuer keys", [("C2", 0, 148.4)]),
       ("~d~", "today's date", [("C3", 0, 144.0), ("C6", -5.1, 130.8)]),
       ("~T~", "threshold date thr(~d~, ~a~)", [("C4", 0, 139.6)]),
       ("~τ~", "session transcript hash", [("C5", 0, 135.2)]),
       ("rp", "verifier identifier", [("C6", -1.7, 126.4)]),
       ("~L~", "daily limit", [("C6", 1.7, 122.0)]),
       ("~N~", "nullifier, sent with ~π~", [("C6", 5.1, 117.6)])]
pitch_p = RH / len(PUB)
late = []
for k, (sym, desc, targets) in enumerate(PUB):
    yc = R0 + pitch_p * (k + 0.5)
    if k:
        f.line(LX + 6, R0 + pitch_p * k, LX + LW - 6, R0 + pitch_p * k, stroke=PLUM_L, sw=0.4, opacity=0.8)
    f.text(LX + 8, yc + 2.4, sym, size=7.1, fill=PLUM_D, weight=600)
    f.text(LX + 23, yc + 2.3, desc, size=6.3, fill=INK)
    for t, off, xc in targets:
        if sym == "~d~" and t == "C6":
            late.append((yc, xc, cy[t] + off))      # crosses two wires: drawn last, with a halo
        else:
            route(XS_L, yc, xc, XT_L, cy[t] + off, PLUM_M)
        pin("L", cy[t] + off)
    f.circle(LX + LW, yc, 1.9, fill=WHITE, stroke=PLUM_M, sw=0.9)
for yc, xc, yt in late:
    trace([(xc, yc), (xc, yt), (XT_L, yt)], PLUM_M, halo=True)
    f.circle(xc, yc, 1.55, fill=PLUM_M)

# =============================== private witness (right) ===============================
list_card(RX, RW, "Private witness", "~w~", "never leaves the phone", ORANGE_L, ORANGE, ORANGE_D, "#FFF3E6")
XS_R, XT_R = RX - 1.9, CX + CW + 3.4
pitch_w = RH / 9
yw = [R0 + pitch_w * (k + 0.5) for k in range(9)]
# pk_I and i run straight into their pins; pk_I forks upwards to C1
PRV = [("MSO", "signed security object", []),
       ("~σ~_{I}", "issuer signature", [("C1", -2.9, 362.0)]),
       ("pk_{I}", "issuer public key", [("C2", yw[2] - cy["C2"], None), ("C1", 2.9, 350.0)]),
       ("item_{dob}", "birth date, salt", [("C4", 0, 338.0)]),
       ("pk_{D}", "device public key", [("C5", -2.9, 344.0)]),
       ("~σ~_{D}", "device signature", [("C5", 2.9, 350.0)]),
       ("item_{c}", "commitment, salt", [("C6", -3.9, 356.0)]),
       ("~s~", "holder seed", [("C6", 0, 362.0)]),
       ("~i~", "use counter", [("C6", yw[8] - cy["C6"], None)])]
for k, (sym, desc, targets) in enumerate(PRV):
    yc = yw[k]
    if k:
        f.line(RX + 6, R0 + pitch_w * k, RX + RW - 6, R0 + pitch_w * k, stroke=ORANGE_L, sw=0.4, opacity=0.8)
    if sym == "MSO":
        mso_tab(RX + 9 + 17.5, yc)
    else:
        f.text(RX + 9, yc + 2.3, sym, size=6.9, fill=ORANGE_D, weight=600)
    f.text(RX + 40, yc + 2.2, desc, size=6.2, fill=INK)
    for n, (t, off, xc) in enumerate(targets):
        if xc is None:
            route(XS_R, yc, 0, XT_R, yc, ORANGE)
        elif n == 0:
            route(XS_R, yc, xc, XT_R, cy[t] + off, ORANGE)
        else:                                       # a fork off a straight wire
            trace([(xc, yc), (xc, cy[t] + off), (XT_R, cy[t] + off)], ORANGE)
            f.circle(xc, yc, 1.55, fill=ORANGE)
        pin("R", cy[t] + off)
    if targets:
        f.circle(RX, yc, 1.9, fill=WHITE, stroke=ORANGE, sw=0.9)

# =============================== output ===============================
ox = CX + CW / 2
oy = BOT + 11
f.arrow(ox, BOT + 1.6, ox, oy - 1.2, stroke=NAVY, sw=1.4)
parts = [("proof ~π~", 7.0, 700), ("Verify(~h~_{C}; ~x~; ~π~) =", 6.8, 400), ("means all six hold", 6.8, 400)]
ws = [text_width(t, sz, wt) for t, sz, wt in parts]
pw = 11 + ws[0] + 14 + ws[1] + 3.2 + 9.5 + 4.2 + ws[2] + 11
f.card(ox - pw / 2, oy, pw, 16.5, r=8.2, fill=WHITE, stroke=ORANGE, sw=1.0, spread=1.3, alpha=0.24, shadow_color=ORANGE_D)
x = ox - pw / 2 + 11
x += f.text(x, oy + 10.9, parts[0][0], size=7.0, fill=ORANGE_D, weight=700) + 7
f.line(x, oy + 3.6, x, oy + 12.9, stroke=ORANGE_L, sw=0.6)
x += 7
x += f.text(x, oy + 10.9, parts[1][0], size=6.8, fill=INK) + 3.2
f.shadow(x, oy + 3.5, 9.5, 9.5, r=2.2, dy=0.6, spread=0.9, alpha=0.36, color=ORANGE_D)
f.rect(x, oy + 3.5, 9.5, 9.5, r=2.2, fill=f.lin([(0, ORANGE_L), (0.5, ORANGE), (1, ORANGE_D)]), stroke=ORANGE_D, sw=0.4)
f.gloss(x, oy + 3.5, 9.5, 9.5, r=2.2, strength=0.36, part=0.48)
f.text(x + 4.75, oy + 10.9, "1", size=7.4, fill=WHITE, weight=700, anchor="middle")
x += 9.5 + 4.2
f.text(x, oy + 10.9, parts[2][0], size=6.8, fill=INK)

f.icon("eye", LX + 2, oy + 3.6, s=9.5, color=PLUM_M, sw=1.0)
f.text(LX + 14.5, oy + 10.9, "the verifier sees ~x~ and ~π~, no more", size=6.1, fill=PLUM_D)
f.icon("lock", W - 2 - 9.5, oy + 3.2, s=9.5, color=ORANGE_D, sw=1.0)
f.text(W - 14.5, oy + 10.9, "~π~ reveals nothing about ~w~", size=6.1, fill=ORANGE_D, anchor="end")

f.save("fig5_circuit")
