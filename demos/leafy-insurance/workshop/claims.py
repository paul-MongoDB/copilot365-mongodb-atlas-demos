"""Manage synthetic claim reports for a shared Leafy Insurance workshop."""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import secrets
import sys
from uuid import UUID, uuid4

from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError, PyMongoError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from live_insert import build  # noqa: E402  also loads the root .env


COLLECTION = "lab_events"
EVENT_KIND = "leafy_insurance_workshop_claim"
RETENTION = timedelta(hours=24)


def claim_number(run_id: UUID) -> str:
    return f"CLM-LAB-{sha256(run_id.bytes).hexdigest()[:16].upper()}"


def claim_filter(run_id: UUID) -> dict:
    return {"_id": claim_number(run_id), "kind": EVENT_KIND, "run_id": str(run_id)}


def insert_claim(events, run_id: UUID) -> tuple[dict, int]:
    identity = claim_filter(run_id)
    reference = {"claim_number": identity["_id"]}
    reported = datetime.now(timezone.utc).replace(microsecond=0)
    # Reuse the Holloway story without writing the presenter's claim or linking its policy.
    claim, _ = build(reported)
    del claim["policy_number"]
    try:
        events.insert_one({
            **claim,
            **identity,
            **reference,
            "confirmation_code": secrets.token_hex(6).upper(),
            "expires_at": reported + RETENTION,
        })
    except DuplicateKeyError:
        if events.find_one(identity, {"_id": 1}) is None:
            return {**reference, "status": "claim_number_unavailable"}, 1
        return {**reference, "status": "already_inserted"}, 0
    return {**reference, "status": "inserted"}, 0


def parse_timestamp(value: str) -> datetime:
    try:
        timestamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if timestamp.tzinfo is not None:
            return timestamp
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("Use an ISO 8601 timestamp with a time zone.")


def run_action(events, args) -> tuple[dict, int]:
    if args.command == "setup":
        lookup = events.create_index(
            "claim_number", name="leafy_insurance_claim_number", unique=True,
            partialFilterExpression={"kind": EVENT_KIND},
        )
        ttl = events.create_index(
            "expires_at", name="leafy_insurance_workshop_expiry", expireAfterSeconds=0,
            partialFilterExpression={"kind": EVENT_KIND},
        )
        return {"collection": COLLECTION, "lookup_index": lookup, "ttl_index": ttl}, 0

    if args.command == "insert":
        return insert_claim(events, args.run_id)
    identity = claim_filter(args.run_id)
    reference = {"claim_number": identity["_id"]}
    if args.command == "cleanup":
        result = events.delete_one(identity)
        return {**reference, "removed": result.deleted_count}, 0
    if args.command == "status":
        found = events.find_one(identity, {"_id": 1}) is not None
        return {**reference, "recorded": found}, 0

    claim = events.find_one(identity, {"_id": 0, "confirmation_code": 1, "date_reported": 1})
    verified = (
        claim is not None
        and claim["confirmation_code"] == args.confirmation_code.strip().upper()
        and claim["date_reported"] == args.date_reported
    )
    return {**reference, "verified": verified}, 0 if verified else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    assign = commands.add_parser("assign", help="generate an attempt UUID and its claim number")
    assign.add_argument("--run-id", type=UUID, help="reuse a UUID already assigned by the lab")
    commands.add_parser("setup", help="install the lookup and retention indexes once per database")
    for command, help_text in (
        ("insert", "report this attempt's Holloway claim"),
        ("status", "check whether this attempt's claim is present"),
        ("verify", "check the confirmation code and reported time returned by Copilot"),
        ("cleanup", "remove this attempt's claim"),
    ):
        action = commands.add_parser(command, help=help_text)
        action.add_argument("--run-id", required=True, type=UUID, help="UUID from the managed lab session")
        if command == "verify":
            action.add_argument("--confirmation-code", required=True)
            action.add_argument("--date-reported", required=True, type=parse_timestamp)
    args = parser.parse_args()

    if args.command == "assign":
        run_id = args.run_id or uuid4()
        print(json.dumps({"run_id": str(run_id), "claim_number": claim_number(run_id)}))
        return 0

    uri = os.environ.get("MONGODB_URI")
    if not uri:
        parser.error("Set MONGODB_URI in the protected execution environment.")
    database = os.environ.get("MONGODB_DB_INSURANCE", "leafy_insurance")
    try:
        with MongoClient(uri, tz_aware=True, serverSelectionTimeoutMS=5000) as client:
            result, exit_code = run_action(client[database][COLLECTION], args)
    except (PyMongoError, ValueError) as exc:
        parser.exit(1, f"Atlas action failed ({type(exc).__name__}). Check connectivity and the lab role.\n")
    print(json.dumps(result))
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
