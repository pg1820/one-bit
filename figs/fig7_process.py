"""Figure: who did what. Two lanes (author, AI assistant) and the hand-offs between them.

The counts are passed in by scripts/make_figures.py so that the figure and the text cannot drift apart.
"""
import sys
from figkit import *

N_DRAFT, N_LATE, N_AUDIT = (sys.argv[1:4] + ["8", "3", "12"][len(sys.argv[1:4]):])
WORDS = {"6": "six", "7": "seven", "8": "eight", "12": "twelve"}
AUDIT_W = WORDS.get(N_AUDIT, N_AUDIT)

W, H = 486, 107
f = Fig(W, H)

X0 = 43.0               # first card
CW_, STEP = 64.3, 34.34
Y_A, Y_B, CH = 8, 58.5, 37
LEAD = 7.2
SIZE = 6.0
INNER = CW_ - 7.5 - 3.0  # room for a line of text inside a card

AUTHOR = (NAVY_L, NAVY_M, NAVY_D)
AI = (TAUPE_L, TAUPE, TAUPE_D)
HUMAN = (ORANGE_L, ORANGE, ORANGE_D)


def step(n, lane, lines, accent=None, dashed=False):
    x = X0 + STEP * (n - 1)
    y = Y_A if lane == "A" else Y_B
    light, base, dark = AUTHOR if lane == "A" else AI
    bar = accent or (light, base, dark)
    if dashed:
        f.rect(x, y, CW_, CH, r=4, fill=WHITE, stroke=base, sw=1.0, dash="3 2.2")
    else:
        f.card(x, y, CW_, CH, r=4, fill=WHITE, stroke=base, sw=0.9, spread=1.3, alpha=0.24, shadow_color=dark)
        f.group_open(clip=f.clip_rect(x, y, CW_, CH, 4))
        f.rect(x, y, 2.8, CH, r=0, fill=f.lin([(0, bar[0]), (1, bar[2])]))
        f.group_close()
        f.rect(x, y, CW_, CH, r=4, stroke=bar[1] if accent else base, sw=0.9)
    # the step number sits on the top edge of the card, clear of the text
    f.ring(x + 8.4, y - 2.2, n, color=bar[2] if accent else dark, r=5.0, size=6.2)
    y0 = y + (CH - LEAD * len(lines)) / 2 + 6.3
    for k, s in enumerate(lines):
        wline = text_width(s, SIZE, 600 if k == 0 else 400)
        if wline > INNER:
            print(f"   TOO WIDE in step {n}: {s!r} is {wline:.1f} pt, room {INNER:.1f} pt")
        f.text(x + 7.5, y0 + k * LEAD, s, size=SIZE, fill=INK, weight=600 if k == 0 else 400)
    return x


steps = [
    ("B", ["Reads the brief,", "recommends", "Scenario 7, post-", "quantum messaging"], None, False),
    ("A", ["Asks why, then", "sets the objective:", "unique, deep,", "visual, full marks"], HUMAN, False),
    ("B", ["Re-ranks:", "Scenario 6. Asks:", "consult at each fork", "or review a draft?"], None, False),
    ("A", ["Does not answer.", "Default taken:", "draft first,", "review after"], None, True),
    ("B", ["Researches,", "designs, drafts,", "typesets; logs", f"{N_DRAFT} corrections"], None, False),
    ("A", ["Rejects the", "figures; sets four", "requirements for", "the redraw"], HUMAN, False),
    ("B", ["Redraws all seven", "with an automatic", "overlap check;", "typesets"], None, False),
    ("A", ["Asks whether the", "two stated limits", "can be overcome"], HUMAN, False),
    ("B", ["Builds a verifier", "and the prover:", "18 models,", f"{N_LATE} corrections"], None, False),
    ("A", ["Has a second AI", "agent audit the", "report, twice"], HUMAN, False),
    ("B", [f"Tests the {AUDIT_W}", "audit points in", "the text; corrects", f"all {AUDIT_W}"], None, False),
    ("A", ["Has the pages", "reset for print;", "submits and", "answers for it"], HUMAN, False),
]
xs = []
for n, (lane, lines, accent, dashed) in enumerate(steps, start=1):
    xs.append(step(n, lane, lines, accent, dashed))

# hand-offs: straight down or up through the strip where two consecutive cards overlap
for n in range(1, len(steps)):
    xa = xs[n - 1] + STEP + (CW_ - STEP) / 2 + 2.2      # clear of the step number on the card below
    lane = steps[n - 1][0]
    dashed = steps[n - 1][3]
    col = (ORANGE_D if steps[n - 1][2] else NAVY_M) if lane == "A" else TAUPE_D
    if lane == "A":
        f.arrow(xa, Y_A + CH + 1.6, xa, Y_B - 1.8, stroke=col, sw=1.3, dash="2.6 2" if dashed else None)
    else:
        f.arrow(xa, Y_B - 1.6, xa, Y_A + CH + 1.8, stroke=col, sw=1.3)

# lane labels
f.icon("user", 3, Y_A + 2.5, s=12, color=NAVY_M, sw=1.2)
f.caps(3, Y_A + 24.0, "Author", fill=NAVY_D, size=5.8)
f.icon("spark", 3, Y_B + 2.5, s=12, color=TAUPE, sw=1.2)
f.caps(3, Y_B + 22.6, "AI", fill=TAUPE_D, size=5.8)
f.caps(3, Y_B + 29.6, "assistant", fill=TAUPE_D, size=5.8)

# legend, in the two free corners of the lower lane's row
ly = H - 3.2
f.rect(X0, ly - 6.2, 2.8, 7.4, r=1.2, fill=f.lin([(0, ORANGE_L), (1, ORANGE_D)]))
f.text(X0 + 6, ly, "human judgement changed the outcome", size=5.9, fill=ORANGE_D, weight=600)
lx = 226
f.rect(lx, ly - 6.2, 13, 7.4, r=2, stroke=NAVY_M, sw=0.9, dash="2.4 1.8", fill=WHITE)
f.text(lx + 17, ly, "a decision left to a default", size=5.9, fill=NAVY_D, weight=600)

f.save("fig7_process")
