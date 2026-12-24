import csv
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[1]
results = root / "results" / "Z2"
plots = results / "plots"
plots.mkdir(exist_ok=True)

with (results / "z2-summary.csv").open() as f:
    rows = list(csv.DictReader(f))

offered = [float(r["OfferedMbps"]) for r in rows]
per_onu = [float(r["PerOnuMbps"]) for r in rows]
ip = [float(r["IpThroughputMbps"]) for r in rows]
payload = [float(r["PayloadThroughputMbps"]) for r in rows]

# Figure 1: Overall upstream capacity
plt.figure(figsize=(9, 5.5))

plt.plot(offered, ip, "o-", label="IP propusnost")
plt.plot(offered, payload, "s-", label="Korisna propusnost")
plt.plot(offered, offered, "--", label="Idealna korisna propusnost")

plt.axhline(2488.32, linestyle=":",
            label="Nominalni fizicki kapacitet")

plt.xlabel("Ukupno ponudjeno opterecenje [Mbit/s]")
plt.ylabel("Ostvarena propusnost [Mbit/s]")
plt.title("Upstream kapacitet - RoundRobin DBA")
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig(plots / "z2-capacity.pdf")
plt.savefig(plots / "z2-capacity.png", dpi=300)
plt.close()

# Figure 2: Saturation region
selected = [i for i, r in enumerate(per_onu)
            if 440 <= r <= 470]

x = [per_onu[i] for i in selected]
y = [payload[i] for i in selected]

plt.figure(figsize=(9, 5.5))

plt.plot(x, y, "o-", label="Korisna propusnost")
plt.plot(x, [5 * r for r in x], "--",
         label="Ponudjeno opterecenje")

plt.axhline(2265.55, linestyle=":",
            label="Maksimalna korisna propusnost")

plt.axvspan(453, 454, alpha=0.15,
            label="Podrucje zasicenja")

plt.xlabel("Opterecenje po ONU-u [Mbit/s]")
plt.ylabel("Ukupna propusnost [Mbit/s]")
plt.title("Detaljan prikaz zasicenja")
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig(plots / "z2-saturation.pdf")
plt.savefig(plots / "z2-saturation.png", dpi=300)
plt.close()

print("Grafikoni sacuvani u:", plots)
