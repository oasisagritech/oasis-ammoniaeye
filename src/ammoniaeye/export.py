"""Write rows in the shared Oasis export format (see oasis-discovery)."""
import csv

ENVELOPE = ["site_id", "entity_id", "batch_id", "timestamp_utc", "kit_slug", "kit_version",
            "kit_doi", "quality_flag", "operator_id", "data_origin"]


def write_export(path, rows, metric_columns):
    """rows: list of dicts holding the envelope fields plus the metric columns."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=ENVELOPE + list(metric_columns))
        wr.writeheader()
        for r in rows:
            wr.writerow({k: r.get(k, "") for k in wr.fieldnames})
