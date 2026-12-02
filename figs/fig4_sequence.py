"""Figure: the presentation protocol as a message sequence (steps P1 to P7)."""
from figkit import *

W, H = 486, 243
f = Fig(W, H)

LX = {"SE": 47, "W": 180, "B": 330, "V": 441}
COL = {"SE": (GOLD_L, GOLD, GOLD_D), "W": (ORANGE_L, ORANGE, ORANGE_D),
       "B": (TAUPE_L, TAUPE, TAUPE_D), "V": (PLUM_L, PLUM_M, PLUM_D)}
HEAD = [("SE", "Secure hardware", "chip", NAVY_D), ("W", "Wallet W", "shield", WHITE),
        ("B", "Browser / OS", "browser", WHITE), ("V", "Verifier V", "server", WHITE)]
TOP = 21
BAND = "#FFF6DC"

# ---- the P4 band goes underneath everything
f.rect(4, 111, 322, 45, r=5, fill=BAND, stroke=GOLD_L, sw=0.6)

# ---- lifelines and header pills
for key, name, ico, tcol in HEAD:
    x = LX[key]
    light, base, dark = COL[key]
    w = 88
    x0 = max(2, min(x - w / 2, W - 2 - w))
    f.line(x, TOP, x, H - 3, stroke=base, sw=0.8, opacity=0.55)
    f.shadow(x0, 2, w, TOP - 3, r=5, dy=1.0, spread=1.3, alpha=0.32, color=dark)
    if key == "SE":
        fill = f.lin([(0, "#F6DE9C"), (0.5, GOLD_L), (1, "#D2A63C")])
    else:
        fill = f.lin([(0, light), (0.5, base), (1, dark)])
    f.rect(x0, 2, w, TOP - 3, r=5, fill=fill, stroke=dark, sw=0.7)
    f.gloss(x0, 2, w, TOP - 3, r=5, strength=0.32, part=0.5)
    tw = text_width(name, 7.4, 700)
    gx = x0 + (w - (tw + 13)) / 2
    f.icon(ico, gx, 5.6, s=10.5, color=tcol, sw=1.1)
    f.text(gx + 13, 14.6, name, size=7.4, fill=tcol, weight=700)


def tag(x, y, s, col):
    """Step tag: a small outlined capsule, baseline y."""
    f.rect(x, y - 7.0, 14.5, 9.4, r=4.7, fill=WHITE, stroke=col, sw=0.9)
    f.text(x + 7.25, y, s, size=6.4, fill=col, weight=700, anchor="middle")
    return 18.5


def note(x, y, w, rows, key, tagname, lead=8.7, size=6.6):
    light, base, dark = COL[key]
    h = 6.6 + lead * len(rows)
    f.card(x, y, w, h, r=4, fill=WHITE, stroke=base, sw=0.8, spread=1.3, alpha=0.24, shadow_color=dark)
    f.group_open(clip=f.clip_rect(x, y, w, h, 4))
    f.rect(x, y, 2.6, h, r=0, fill=f.lin([(0, light), (1, dark)]))
    f.group_close()
    tx = x + 7.5 + tag(x + 7.5, y + 9.6, tagname, dark)
    for k, r in enumerate(rows):
        f.text(tx, y + 9.6 + k * lead, r, size=size, fill=INK)
    return h


# ---- P1: verifier prepares the request
note(350, 26, 134, ["nonce ~n~_{V}, HPKE keys (~esk~_{V}, ~epk~_{V});",
                    "sign request ~ρ~ with cert_{V}"], "V", "P1")

# ---- P2: request travels through the platform
y = 64
f.arrow(LX["V"], y, LX["B"] + 1, y, stroke=PLUM_M, sw=1.4)
dx = tag(LX["B"] + 8, y - 4.4, "P2", PLUM_D)
f.plate(LX["B"] + 8 + dx, y - 4.4, "signed request ~ρ~", size=6.6, fill=INK)
y = 78
f.arrow(LX["B"], y, LX["W"] + 1, y, stroke=TAUPE, sw=1.4)
f.plate(LX["W"] + 8, y - 4.4, "~ρ~ plus the calling origin ~o~, attached by the platform", size=6.6, fill=INK)
f.icon("bluetooth", LX["B"] + 7, y + 4.0, s=9, color=TAUPE_D, sw=1.0)
f.text(LX["B"] + 17.5, y + 9.2, "cross-device: Bluetooth", size=5.9, fill=TAUPE_D, italic=True)
f.text(LX["B"] + 17.5, y + 16.2, "proximity check first", size=5.9, fill=TAUPE_D, italic=True)

# ---- P3: wallet checks
note(92, 84, 230, ["signature on ~ρ~ and cert_{V}; origin ~o~ registered; threshold ~a~ allowed;",
                   "limit ~L~; date ~d~ equals own date; IS and ~h~_{C} in the log; unused ~i~ < ~L~"],
     "W", "P3")

# ---- P4: consent, user verification, device signature (the shaded band)
dx = tag(9, 121.6, "P4", GOLD_D)
f.icon("finger", 9 + dx, 114.0, s=10, color=GOLD_D, sw=1.0)
f.text(9 + dx + 12.5, 121.6, "consent screen, then biometric or PIN", size=6.6, fill=INK)
y = 134.5
f.arrow(LX["W"], y, LX["SE"] + 1, y, stroke=ORANGE_D, sw=1.4)
f.text(LX["SE"] + 9, y - 4.0, "sign DA(~τ~)", size=6.5, fill=INK)
f.text(LX["W"] + 9, y + 2.3, "~τ~ = H(~o~ ‖ rp ‖ ~n~_{V} ‖ ~epk~_{V} ‖ H(~ρ~))", size=6.6, fill=INK)
y = 149.0
f.arrow(LX["SE"], y, LX["W"] - 1, y, stroke=GOLD_D, sw=1.4)
f.text(LX["SE"] + 9, y - 4.0, "device signature ~σ~_{D}", size=6.5, fill=INK)
f.text(LX["W"] + 9, y + 2.3, "now bound to this device and its user", size=6.2, fill=MUTE, italic=True)

# ---- P5: proof
note(92, 160, 230, ["~T~ = thr(~d~, ~a~);   ~N~ = H(~s~ ‖ rp ‖ ~d~ ‖ ~i~);   ~x~ = (IS, ~d~, ~T~, ~τ~, rp, ~L~, ~N~)",
                    "~π~ ← Prove(~C~_{age}; ~x~; ~w~), about 1.5 s on a 2021 phone"],
     "W", "P5")

# ---- P6: sealed response
y = 199
f.arrow(LX["W"], y, LX["V"] - 1, y, stroke=ORANGE_D, sw=1.5)
f.circle(LX["B"], y, 2.3, fill=WHITE, stroke=ORANGE_D, sw=1.0)
dx = tag(LX["W"] + 8, y - 4.6, "P6", ORANGE_D)
f.plate(LX["W"] + 8 + dx, y - 4.6, "HPKE.Seal(~epk~_{V}; aad = ~τ~; (~π~, ~N~))", size=6.6, fill=INK)
f.plate(LX["B"] + 8, y - 4.6, "passes through, unreadable", size=5.9, fill=TAUPE_D, italic=True)

# ---- P7: verification
note(338, 205.5, 146, ["recompute ~T~ and ~τ~ from own state;",
                     "~n~_{V} live and unused; ~N~ not seen today;",
                     "Verify(~h~_{C}; ~x~; ~π~) = 1"], "V", "P7")
# the outcome: one bit
bx, by = 312, 219.5
f.arrow(338 - 1.5, by + 7, bx + 16.5, by + 7, stroke=PLUM_M, sw=1.4)
f.shadow(bx, by, 14, 14, r=3, dy=0.9, spread=1.2, alpha=0.4, color=ORANGE_D)
f.rect(bx, by, 14, 14, r=3, fill=f.lin([(0, ORANGE_L), (0.5, ORANGE), (1, ORANGE_D)]), stroke=ORANGE_D, sw=0.5)
f.gloss(bx, by, 14, 14, r=3, strength=0.36, part=0.48)
f.text(bx + 7, by + 10.8, "1", size=10, fill=WHITE, weight=700, anchor="middle")
f.text(bx - 6, by + 5.6, "accept or reject", size=6.6, fill=INK, weight=600, anchor="end")
f.text(bx - 6, by + 13.4, "one bit, nothing else", size=6.0, fill=MUTE, anchor="end")

f.save("fig4_sequence")
