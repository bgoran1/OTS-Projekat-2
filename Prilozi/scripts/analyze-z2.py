import csv
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
results = root / "results" / "Z2"

rates = sorted(int(re.search(r"-(\d+)Mbps", p.name).group(1)) for p in results.glob("upstream-rr-*Mbps.txt"))

physical_rate = 2488.32
rows = []

for rate in rates:
    path = results / f"upstream-rr-{rate}Mbps.txt"
    lines = path.read_text().splitlines()

    counters = {}
    flows = []
    time_ms = None

    for line in lines:
        match = re.match(r"(\d+),ms,From ONU,", line)
        if match:
            time_ms = int(match.group(1))

        if line.strip().startswith("Total-ONU-Upstream,"):
            counters[time_ms] = int(line.strip().split(",")[1])

        if line.startswith("FLOW,"):
            flows.append(line.split(","))

    if len(flows) != 5:
        raise ValueError(f"Unexpected flow count: {path}")

    # Stable measurement interval: 1000-1900 ms
    t1, t2 = 1000, 1900
    duration = (t2 - t1) / 1000

    ip_rate = (
        8 * (counters[t2] - counters[t1])
        / duration / 1e6
    )

    payload_rate = ip_rate * 1447 / 1475
    offered = rate * 5
    utilization = 100 * ip_rate / physical_rate

    tx = sum(int(f[4]) for f in flows)
    rx = sum(int(f[5]) for f in flows)
    missing = tx - rx
    missing_pct = 100 * missing / tx

    rows.append([
        rate, offered,
        round(ip_rate, 3),
        round(payload_rate, 3),
        round(utilization, 3),
        tx, rx, missing,
        round(missing_pct, 4)
    ])

header = [
    "PerOnuMbps", "OfferedMbps",
    "IpThroughputMbps", "PayloadThroughputMbps",
    "UtilizationPct", "TxPackets", "RxPackets",
    "MissingPackets", "MissingPct"
]

with (results / "z2-summary.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(rows)

print(
    f"{'ONU':>6} {'Offered':>9} {'IP Mbps':>10} "
    f"{'Payload':>10} {'Util %':>8} {'Missing %':>10}"
)

for r in rows:
    print(
        f"{r[0]:6} {r[1]:9} {r[2]:10.3f} "
        f"{r[3]:10.3f} {r[4]:8.3f} {r[8]:10.4f}"
    )

print("\nMaximum IP throughput:",
      max(r[2] for r in rows), "Mbps")

print("CSV saved:", results / "z2-summary.csv")
