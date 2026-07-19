"""Verifier tests for the shipping delivery-date prediction task.

Checks that /app/predictions.csv matches the ground-truth held-out answers
with exact integer match on every shipment.
"""
import csv
import os

import pytest

PREDICTIONS_PATH = "/app/predictions.csv"

# Ground-truth answers (agent never sees this file)
EXPECTED = {
    "HO-0001": 7,
    "HO-0002": 8,
    "HO-0003": 9,
    "HO-0004": 11,
    "HO-0005": 8,
    "HO-0006": 7,
    "HO-0007": 7,
    "HO-0008": 5,
    "HO-0009": 10,
    "HO-0010": 9,
    "HO-0011": 7,
    "HO-0012": 11,
    "HO-0013": 9,
    "HO-0014": 9,
    "HO-0015": 7,
    "HO-0016": 6,
    "HO-0017": 5,
    "HO-0018": 6,
    "HO-0019": 3,
    "HO-0020": 4,
    "HO-0021": 6,
    "HO-0022": 10,
    "HO-0023": 8,
    "HO-0024": 5,
    "HO-0025": 6,
    "HO-0026": 10,
    "HO-0027": 6,
    "HO-0028": 6,
    "HO-0029": 11,
    "HO-0030": 5,
    "HO-0031": 10,
    "HO-0032": 7,
    "HO-0033": 7,
    "HO-0034": 7,
    "HO-0035": 9,
    "HO-0036": 8,
    "HO-0037": 8,
    "HO-0038": 4,
    "HO-0039": 8,
    "HO-0040": 11,
    "HO-0041": 2,
    "HO-0042": 5,
    "HO-0043": 11,
    "HO-0044": 10,
    "HO-0045": 6,
    "HO-0046": 3,
    "HO-0047": 9,
    "HO-0048": 3,
    "HO-0049": 10,
    "HO-0050": 7,
    "HO-0051": 8,
    "HO-0052": 5,
    "HO-0053": 7,
    "HO-0054": 12,
    "HO-0055": 9,
    "HO-0056": 3,
    "HO-0057": 6,
    "HO-0058": 3,
    "HO-0059": 6,
    "HO-0060": 10,
    "HO-0061": 8,
    "HO-0062": 7,
    "HO-0063": 11,
    "HO-0064": 6,
    "HO-0065": 5,
    "HO-0066": 8,
    "HO-0067": 6,
    "HO-0068": 9,
    "HO-0069": 9,
    "HO-0070": 5,
    "HO-0071": 2,
    "HO-0072": 6,
    "HO-0073": 7,
    "HO-0074": 9,
    "HO-0075": 5,
    "HO-0076": 6,
    "HO-0077": 6,
    "HO-0078": 6,
    "HO-0079": 8,
    "HO-0080": 7,
}


def load_predictions():
    """Load the agent's predictions from /app/predictions.csv."""
    if not os.path.exists(PREDICTIONS_PATH):
        return None
    with open(PREDICTIONS_PATH, newline="") as f:
        reader = csv.DictReader(f)
        return {row["shipment_id"]: int(row["delivery_business_days"]) for row in reader}


class TestPredictionsExist:
    """Tests that the predictions file exists and has correct structure."""

    def test_file_exists(self):
        """The predictions CSV file must exist at /app/predictions.csv."""
        assert os.path.exists(PREDICTIONS_PATH), (
            f"Predictions file not found at {PREDICTIONS_PATH}"
        )

    def test_has_all_shipments(self):
        """All 80 held-out shipment IDs must be present in predictions."""
        preds = load_predictions()
        assert preds is not None, "Cannot load predictions"
        missing = set(EXPECTED.keys()) - set(preds.keys())
        assert len(missing) == 0, f"Missing shipment IDs: {sorted(missing)}"

    def test_no_extra_shipments(self):
        """No extra shipment IDs beyond the 80 expected."""
        preds = load_predictions()
        assert preds is not None, "Cannot load predictions"
        extra = set(preds.keys()) - set(EXPECTED.keys())
        assert len(extra) == 0, f"Unexpected shipment IDs: {sorted(extra)}"


class TestPredictionAccuracy:
    """Tests that every prediction matches the ground truth exactly."""

    def test_all_predictions_correct(self):
        """Every predicted delivery_business_days must match exactly."""
        preds = load_predictions()
        assert preds is not None, "Cannot load predictions"
        errors = []
        for sid, expected_val in sorted(EXPECTED.items()):
            if sid not in preds:
                errors.append(f"{sid}: MISSING")
            elif preds[sid] != expected_val:
                errors.append(f"{sid}: got {preds[sid]}, expected {expected_val}")
        assert len(errors) == 0, (
            f"{len(errors)} prediction errors:\n" + "\n".join(errors[:20])
        )
