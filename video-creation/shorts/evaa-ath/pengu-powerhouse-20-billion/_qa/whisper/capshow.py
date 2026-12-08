"""print a captions .ts file as start / hold / text (dev view)."""
import re, sys
rows = []
for line in open(sys.argv[1], encoding='utf-8'):
    m = re.match(r"\s*\{ t:\s*([\d.]+), h: '(.*)' \},\s*$", line)
    if m:
        rows.append((float(m.group(1)), m.group(2)))
for i, (t, h) in enumerate(rows):
    nt = rows[i + 1][0] if i + 1 < len(rows) else 28.9
    print(f'{t:6.2f} {nt - t:4.2f} {re.sub("<[^>]+>", "", h)}')
