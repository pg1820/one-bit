"""Figure: three relay variants and where each one is cut."""
from figkit import *

W, H = 486, 103
f = Fig(W, H)
PWD, GAP = 156.5, 7.25
X = [1, 1 + PWD + GAP, 1 + 2 * (PWD + GAP)]
TOP, PH = 2, 99
TS = 23                       # node tile edge
TY = TOP + 21                 # top of the node tiles

HUES = {"wallet": (ORANGE_L, ORANGE, ORANGE_D), "attacker": (RED_L, RED, RED_D),
        "verifier": (PLUM_L, PLUM_M, PLUM_D), "device": (TAUPE_L, TAUPE, TAUPE_D)}


def tile(cx, role, ico):
    light, base, dark = HUES[role]
    x, y = cx - TS / 2, TY
    f.shadow(x, y, TS, TS, r=5.5, dy=1.0, spread=1.4, alpha=0.36, color=dark)
    f.rect(x, y, TS, TS, r=5.5, fill=f.lin([(0, light), (0.5, base), (1, dark)]), stroke=dark, sw=0.6)
    f.gloss(x, y, TS, TS, r=5.5, strength=0.34, part=0.5)
    f.icon(ico, x + 4.5, y + 4.5, s=14, color=WHITE, sw=1.25)


def cut_mark(cx, cy):
    f.circle(cx, cy, 5.0, fill=WHITE, stroke=RED, sw=1.15)
    f.line(cx - 2.4, cy - 2.4, cx + 2.4, cy + 2.4, stroke=RED, sw=1.35, cap="round")
    f.line(cx - 2.4, cy + 2.4, cx + 2.4, cy - 2.4, stroke=RED, sw=1.35, cap="round")


def panel(k, title, nodes, links, explain, verdict, stopped):
    x0 = X[k]
    f.card(x0, TOP, PWD, PH, r=5, fill=WHITE, stroke=HAIR, sw=0.7, alpha=0.22)
    f.ring(x0 + 12.5, TOP + 11.2, k + 1, color=RED, r=5.0, size=6.6)
    f.text(x0 + 21.5, TOP + 13.6, title, size=7.7, fill=INK, weight=700)
    cxs = [x0 + 27, x0 + PWD / 2, x0 + PWD - 27]
    ym = TY + TS / 2
    for j, (kind, col, lab) in enumerate(links):
        xa, xb = cxs[j] + TS / 2 + 2.2, cxs[j + 1] - TS / 2 - 2.6
        if kind == "ok":
            f.arrow(xa, ym, xb, ym, stroke=col, sw=1.35)
        elif kind == "cut":
            f.line(xa, ym, xb, ym, stroke=RED, sw=1.15, dash="3 2.2")
            cut_mark((xa + xb) / 2, ym)
        else:
            f.line(xa, ym, xb, ym, stroke=SOFT, sw=0.9, dash="1.2 2.4", cap="round")
        if lab:
            f.text((xa + xb) / 2, ym - 7.4, lab, size=5.7, fill=RED if kind == "cut" else (MUTE if kind == "none" else col),
                   anchor="middle", weight=600 if kind != "none" else 400, italic=(kind == "none"))
    for (role, ico, l1, l2), cx in zip(nodes, cxs):
        tile(cx, role, ico)
        f.text(cx, TY + TS + 8.4, l1, size=6.2, fill=INK, anchor="middle", weight=600)
        f.text(cx, TY + TS + 15.4, l2, size=5.8, fill=MUTE, anchor="middle")
    for j, s in enumerate(explain):
        f.text(x0 + 8, TY + TS + 27.6 + j * 7.9, s, size=6.2, fill=INK)
    yv = TOP + PH - 15.5
    f.line(x0 + 8, yv, x0 + PWD - 8, yv, stroke=HAIR, sw=0.5)
    if stopped:
        f.icon("shield", x0 + 7.5, yv + 2.7, s=10, color=NAVY, sw=1.15)
        f.text(x0 + 20.5, yv + 10.6, verdict, size=6.6, fill=NAVY, weight=700)
    else:
        f.icon("warn", x0 + 7.5, yv + 2.7, s=10, color=RED, sw=1.15)
        f.text(x0 + 20.5, yv + 10.6, verdict, size=6.6, fill=RED_D, weight=700)


panel(0, "Phishing relay",
      [("wallet", "phone", "Victim's wallet", "honest adult"),
       ("attacker", "browser", "Attacker's page", "relays the request"),
       ("verifier", "server", "Shop verifier", "checks the origin")],
      [("ok", ORANGE_D, "proof"), ("cut", RED, "rejected")],
      ["The proof carries the attacker's origin inside ~τ~.",
       "The shop computes ~τ~ from its own origin: no match."],
      "Cut by origin binding (P2, P4)", True)

panel(1, "Remote helper",
      [("attacker", "laptop", "Minor's laptop", "shows a QR code"),
       ("wallet", "phone", "Adult's phone", "in another place"),
       ("verifier", "server", "Shop verifier", "never reached")],
      [("cut", RED, "too far"), ("none", SOFT, "no proof")],
      ["The QR code is forwarded by chat, but the phone must",
       "first hear the laptop over Bluetooth, and it cannot."],
      "Cut by the proximity check (P2)", True)

panel(2, "Adult in the room",
      [("attacker", "laptop", "Minor's laptop", "shows a QR code"),
       ("wallet", "phone", "Adult's phone", "in the same room"),
       ("verifier", "server", "Shop verifier", "accepts")],
      [("ok", TAUPE_D, "in range"), ("ok", ORANGE_D, "proof")],
      ["A valid proof from a willing adult. No protocol can",
       "tell this from an adult buying for a minor."],
      "Not cut: capped at ~L~ per verifier per day (C6)", False)

f.save("fig3_relay")
