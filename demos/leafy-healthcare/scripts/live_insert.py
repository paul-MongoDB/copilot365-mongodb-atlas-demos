"""Land a new hospital discharge during the demo, to prove Copilot reads Atlas live.

    python demos/leafy-healthcare/scripts/live_insert.py          # Walter Jennings is discharged from Cedar Ridge "20 minutes ago"
    python demos/leafy-healthcare/scripts/live_insert.py --undo   # remove it again after the demo

Health plans receive admit, discharge and transfer (ADT) notifications from hospitals. This script plays
one: a heart failure discharge with a LACE score of 12, nothing booked and nothing filled yet. Copilot's
next answer includes it, with no sync job and no re-index. Running it twice is safe: the second run
replaces the first insert.
"""

from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[3] / "common"))
import _env  # noqa: F401  loads the top-level .env

import argparse
import datetime as dt
import os
import sys

from pymongo import MongoClient

DISCHARGE_ID = "DC-2026-31944"
MEMBER_ID = "LH-0054306"   # Walter Jennings, already in members


def build(now: dt.datetime) -> dict:
    discharged = now - dt.timedelta(minutes=20)
    admitted = discharged - dt.timedelta(days=4, hours=6)
    return {
        "discharge_id": DISCHARGE_ID, "member_id": MEMBER_ID, "member_name": "Walter Jennings", "age": 68,
        "plan": "Medicare Advantage", "hospital": "Cedar Ridge Medical Center", "admitted": admitted,
        "discharged": discharged, "length_of_stay_days": 4, "admission_source": "Emergency department",
        "primary_diagnosis": {"code": "I50.33", "description": "Acute on chronic diastolic heart failure", "group": "Heart failure"},
        "disposition": "Home with home health",
        "lace": {"length_of_stay": 4, "acuity": 3, "comorbidity": 3, "ed_visits": 2, "score": 12, "risk": "high"},
        "discharge_meds": [{"drug": "furosemide 40 mg daily", "filled": False, "filled_on": None},
                           {"drug": "empagliflozin 10 mg daily", "filled": False, "filled_on": None},
                           {"drug": "sacubitril/valsartan 24/26 mg twice daily", "filled": False, "filled_on": None}],
        "followup": {"due_within_days": 7, "due_by": discharged + dt.timedelta(days=7), "scheduled": False,
                     "date": None, "provider": None},
        "prior_auth_id": None,
        "outreach": {"attempts": [], "reached": False, "last_attempt": None},
        "care_manager": None, "readmitted_within_30_days": False, "readmitted_on": None, "readmission_hospital": None,
        "status": "open", "received_via": "ADT discharge notification",
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--undo", action="store_true", help="remove the inserted discharge")
    args = ap.parse_args()
    uri = os.environ.get("MONGODB_URI") or sys.exit("Set MONGODB_URI first.")
    db = MongoClient(uri)[os.environ.get("MONGODB_DB_HEALTHCARE", "leafy_healthcare")]

    if args.undo:
        n = db.discharges.delete_one({"discharge_id": DISCHARGE_ID}).deleted_count
        print(f"removed {n} discharge. Data is back to the scripted state.")
        return

    doc = build(dt.datetime.now(dt.timezone.utc).replace(microsecond=0, tzinfo=None))
    db.discharges.replace_one({"discharge_id": DISCHARGE_ID}, doc, upsert=True)
    print(f"inserted {DISCHARGE_ID}: Walter Jennings, 68, Cedar Ridge Medical Center, heart failure, LACE 12, "
          f"discharged {doc['discharged']:%H:%M} UTC")


if __name__ == "__main__":
    main()
