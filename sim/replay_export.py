"""Repeatable synthetic measurements through the existing calculation and CSV writer."""
import csv
from datetime import datetime, timedelta, timezone
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from ammoniaeye import core, export


def readings():
    # Both ammonia columns use mg/L as nitrogen in these freshwater fixtures.
    for ph, tan in [(7, 0), (7, 1), (8, 1), (9, 1)]:
        free = core.unionized_nh3(tan, ph, 25)
        yield {"tan_mg_l": tan, "ph": ph, "water_temp_c": 25, "do_mg_l": 6,
               "unionized_nh3_mg_l": free, "ammonia_basis": "N"}


def verify(rows):
    values = [float(row["unionized_nh3_mg_l"]) for row in rows]
    assert values[0] == 0 and 0 < values[1] < values[2] < values[3] < 1
    assert 0.05 < values[2] < 0.06


def replay(path):
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf8")
    doi = re.search(r"^doi: (10\.5281/zenodo\.\d+)", citation, re.M)[1]
    version = re.search(r"^version: ([\d.]+)", citation, re.M)[1]
    rows = []
    for i, metrics in enumerate(readings()):
        stamp = start + timedelta(minutes=i*10)
        rows.append({"site_id":"SIM", "entity_id":"SIM01", "batch_id":"SIM01",
                     "kit_slug":"ammoniaeye", "kit_version":version, "kit_doi":doi,
                     "operator_id":"REPLAY", "quality_flag":"OK", "data_origin":"SYNTHETIC",
                     "timestamp_utc":stamp.strftime("%Y-%m-%dT%H:%M:%SZ"), **metrics})
    columns = [key for key in rows[0] if key not in export.ENVELOPE]
    export.write_export(path, rows, columns)
    with path.open(encoding="utf8", newline="") as stream:
        saved = list(csv.DictReader(stream))
    assert len(saved) == len(rows)
    assert all(row["data_origin"] == "SYNTHETIC" for row in saved)
    assert len({row["timestamp_utc"] for row in saved}) == len(saved)
    verify(saved)
    print(len(saved), "synthetic rows checked after export")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run Python with assertions enabled")
    replay(Path(sys.argv[1]))
