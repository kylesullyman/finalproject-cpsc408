import csv
from pathlib import Path


def write_csv(directory, filename, headers, rows):
    if not rows:
        return None
    path = (Path(directory) / filename).resolve()
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(headers)
        writer.writerows(rows)
    return path
