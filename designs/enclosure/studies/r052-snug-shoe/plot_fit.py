from pathlib import Path
import json
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
out = Path(__file__).resolve().parents[4] / "generated/enclosure/r052-snug-shoe"
v = json.loads((out/"verification.json").read_text())
fig, ax = plt.subplots(figsize=(6, 4))
for sign in (-1, 1):
    ax.plot([125,106,100], [sign*w/2 for w in (18.584,18.28,17.8)],color="#ae641a",lw=3)
y = 100 + v["seating_offset_mm"]
ax.add_patch(FancyBboxPatch((y,-9),18,18,boxstyle="round,pad=0,rounding_size=1",fc="#a8cfc9",ec="#206661"))
ax.axvspan(119.7,122.2,color="#536276",alpha=.8)
ax.text(y+9,0,"18 mm foot",ha="center")
ax.set(xlim=(98,126),ylim=(-12,12),aspect="equal",xlabel="Along insertion axis (mm)    ← insert",ylabel="Across receiver (mm)",title="Seated plate and M2.5 crossbolt · plan section")
ax.grid(alpha=.15)
fig.tight_layout()
fig.savefig(out/"shoe-fit.png",dpi=170)
