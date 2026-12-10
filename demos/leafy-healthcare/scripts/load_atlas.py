"""Load the Leafy Healthcare data into Atlas, anchored to today, and create the indexes the demo needs.

    python demos/leafy-healthcare/scripts/load_atlas.py                       # first load into an empty sandbox
    python demos/leafy-healthcare/scripts/load_atlas.py --replace-demo-data   # reload, which also re-anchors the dates
    python demos/leafy-healthcare/scripts/load_atlas.py --as-of 2026-12-15    # anchor to another day instead of today

Database: leafy_healthcare (override with MONGODB_DB_HEALTHCARE). It touches only that database. It drops and
reloads members, discharges and prior_auths, drops the live insert's leftovers, and empties and reloads
nurse_line_calls without dropping it, so the vector index on that collection survives. Atlas Automated
Embedding embeds nurse_line_calls.summary, so $vectorSearch takes plain English and no vectors live in
the documents.

The data is written relative to an anchor day (see data/meta.json). Every date is shifted by whole days so
the anchor lands on the day you load. That keeps "discharged four days ago" true. Reload on the morning you
present if you loaded on an earlier day. demo_queries.py --check tells you when the anchor has drifted.
"""

from __future__ import annotations

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "common"))
import _env  # noqa: F401  loads the top-level .env

import argparse
import datetime as dt
import json
import os
import time

from bson import json_util
from pymongo import ASCENDING, DESCENDING, MongoClient
from pymongo.errors import OperationFailure
from pymongo.operations import SearchIndexModel

ROOT = Path(__file__).resolve().parent.parent
COLLECTIONS = ("members", "discharges", "prior_auths", "nurse_line_calls")
VECTOR_INDEX = "calls_semantic"
VECTOR_DEFINITION = {
    "fields": [
        {"type": "autoEmbed", "modality": "text", "path": "summary", "model": "voyage-4"},
        {"type": "filter", "path": "recent_discharge"},
        {"type": "filter", "path": "reason"},
    ]
}


def shift(doc, delta: dt.timedelta):
    """Return doc with every datetime moved by delta, recursively."""
    if isinstance(doc, dt.datetime):
        return doc + delta
    if isinstance(doc, dict):
        return {k: shift(v, delta) for k, v in doc.items()}
    if isinstance(doc, list):
        return [shift(v, delta) for v in doc]
    return doc


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--replace-demo-data", action="store_true", help="explicitly replace existing demo collections")
    ap.add_argument("--as-of", metavar="YYYY-MM-DD", help="anchor the data to this day instead of today")
    ap.add_argument("--no-vector", action="store_true", help="local integration testing only; skips semantic search setup")
    args = ap.parse_args()
    uri = os.environ.get("MONGODB_URI") or sys.exit("Set MONGODB_URI first.")
    db = MongoClient(uri, serverSelectionTimeoutMS=10000)[os.environ.get("MONGODB_DB_HEALTHCARE", "leafy_healthcare")]

    if not args.replace_demo_data and any(db[n].count_documents({}, limit=1) for n in COLLECTIONS):
        sys.exit("Demo data already exists. Loader stopped before changes. Run demo_queries.py --check, or explicitly "
                 "pass --replace-demo-data only in your dedicated sandbox.")

    anchor = dt.datetime.fromisoformat(json.loads((ROOT / "data" / "meta.json").read_text())["anchor"])
    today = dt.datetime.strptime(args.as_of, "%Y-%m-%d") if args.as_of else dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    delta = dt.timedelta(days=(today.date() - anchor.date()).days)
    new_anchor = anchor + delta
    print(f"dates anchored to {new_anchor:%Y-%m-%d} ({new_anchor:%A})")

    for name in ("members", "discharges", "prior_auths"):
        docs = shift(json_util.loads((ROOT / "data" / f"{name}.json").read_text()), delta)
        db[name].drop()
        db[name].insert_many(docs)
        print(f"{name}: {len(docs)}")
    # nurse_line_calls keeps its vector index across reloads, so replace the documents, not the collection.
    docs = shift(json_util.loads((ROOT / "data" / "nurse_line_calls.json").read_text()), delta)
    db.nurse_line_calls.delete_many({})
    db.nurse_line_calls.insert_many(docs)
    print(f"nurse_line_calls: {len(docs)}")
    db["_demo_state"].replace_one({"_id": "leafy_healthcare"}, {"_id": "leafy_healthcare", "anchor": new_anchor,
                                                         "loaded_at": dt.datetime.now(dt.timezone.utc)}, upsert=True)

    db.members.create_index([("member_id", ASCENDING)], unique=True)
    db.members.create_index([("name", ASCENDING)])
    db.discharges.create_index([("discharge_id", ASCENDING)], unique=True)
    db.discharges.create_index([("discharged", DESCENDING), ("lace.score", DESCENDING)])
    db.discharges.create_index([("member_id", ASCENDING)])
    db.discharges.create_index([("hospital", ASCENDING), ("primary_diagnosis.group", ASCENDING)])
    db.prior_auths.create_index([("auth_id", ASCENDING)], unique=True)
    db.prior_auths.create_index([("status", ASCENDING), ("decision_due", ASCENDING)])
    db.prior_auths.create_index([("member_id", ASCENDING)])
    db.nurse_line_calls.create_index([("call_id", ASCENDING)], unique=True)
    db.nurse_line_calls.create_index([("called_at", DESCENDING)])
    db.nurse_line_calls.create_index([("member_id", ASCENDING)])
    print("b-tree indexes created")

    if args.no_vector:
        print("Vector setup skipped. Semantic search has not been configured or verified.")
        return

    existing = next(iter(db.nurse_line_calls.list_search_indexes(VECTOR_INDEX)), None)
    if existing and existing.get("latestDefinition") != VECTOR_DEFINITION:
        sys.exit(f"Existing {VECTOR_INDEX} definition differs. Inspect it in Atlas before continuing.")
    if not existing:
        try:
            db.nurse_line_calls.create_search_index(
                SearchIndexModel(definition=VECTOR_DEFINITION, name=VECTOR_INDEX, type="vectorSearch"))
        except OperationFailure as e:
            sys.exit(f"Could not create the vector index: {e}")

    print(f"vector index '{VECTOR_INDEX}': waiting for it to build", end="", flush=True)
    for _ in range(120):
        idx = next(iter(db.nurse_line_calls.list_search_indexes(VECTOR_INDEX)), None)
        if idx and idx.get("queryable"):
            print(" ready")
            return
        print(".", end="", flush=True)
        time.sleep(5)
    sys.exit("\nStill building after 10 minutes. Preparation is incomplete. Check the Atlas UI.")


if __name__ == "__main__":
    main()
