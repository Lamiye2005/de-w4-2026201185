import collections
import re
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "logs/pipeline.log"
http = re.compile(r"HTTP page=(\S+) attempt=(\d+) status=(\S+)")
retry = re.compile(r"RETRY page=(\S+) attempt=(\d+) wait=([\d.]+)")

status = collections.Counter()
waits = []
with open(path, encoding="utf-8") as f:
    for line in f:
        m = http.search(line)
        if m:
            status[m.group(3)] += 1
        m = retry.search(line)
        if m:
            waits.append(float(m.group(3)))

print("Cemi sorgu:", sum(status.values()))
for k in sorted(status):
    print(f"  status {k}: {status[k]}")
print("Tekrar cehd (RETRY):", len(waits))
print("En uzun gozleme (san):", max(waits) if waits else 0)
print("Cemi gozleme (san):", round(sum(waits), 1))
