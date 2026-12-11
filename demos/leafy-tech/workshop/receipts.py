"""Manage synthetic receipts for a shared Leafy Tech workshop."""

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

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "common"))
import _env  # noqa: E402, F401  loads the top-level .env


COLLECTION = "lab_events"
EVENT_KIND = "leafy_tech_workshop_receipt"
RETENTION = timedelta(hours=24)


def receipt_number(run_id: UUID) -> str:
    return f"RCV-{sha256(run_id.bytes).hexdigest()[:12].upper()}"


def receipt_filter(run_id: UUID) -> dict:
    return {"_id": receipt_number(run_id), "kind": EVENT_KIND, "run_id": str(run_id)}


def receive(events, run_id: UUID) -> tuple[dict, int]:
    identity = receipt_filter(run_id)
    reference = {"receipt_number": identity["_id"]}
    received_at = datetime.now(timezone.utc).replace(microsecond=0)
    try:
        events.insert_one({
            **identity,
            "receipt_number": identity["_id"],
            "sku": "FB-MB14C",
            "product": "Fabrikam MedBook 14 Clinical",
            "warehouse": "Chicago",
            "quantity": 180,
            "received_at": received_at,
            "confirmation_code": secrets.token_hex(6).upper(),
            "expires_at": received_at + RETENTION,
        })
    except DuplicateKeyError:
        if events.find_one(identity, {"_id": 1}) is None:
            return {**reference, "status": "receipt_number_unavailable"}, 1
        return {**reference, "status": "already_received"}, 0
    return {**reference, "status": "received"}, 0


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
        lookup_index = events.create_index("receipt_number", name="leafy_tech_receipt_number")
        ttl_index = events.create_index(
            "expires_at",
            name="leafy_tech_workshop_expiry",
            expireAfterSeconds=0,
            partialFilterExpression={"kind": EVENT_KIND},
        )
        return {"collection": COLLECTION, "lookup_index": lookup_index, "ttl_index": ttl_index}, 0

    identity = receipt_filter(args.run_id)
    reference = {"receipt_number": identity["_id"]}
    if args.command == "receive":
        return receive(events, args.run_id)
    if args.command == "cleanup":
        result = events.delete_one(identity)
        return {**reference, "removed": result.deleted_count}, 0
    if args.command == "status":
        found = events.find_one(identity, {"_id": 1}) is not None
        return {**reference, "recorded": found}, 0

    receipt = events.find_one(identity, {"_id": 0, "confirmation_code": 1, "received_at": 1})
    verified = (
        receipt is not None
        and receipt["confirmation_code"] == args.confirmation_code.strip().upper()
        and receipt["received_at"] == args.received_at
    )
    return {**reference, "verified": verified}, 0 if verified else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    assign = commands.add_parser("assign", help="generate an attempt UUID and its receipt number")
    assign.add_argument("--run-id", type=UUID, help="reuse a UUID already assigned by the lab")
    commands.add_parser("setup", help="install the lookup and retention indexes once per database")
    for command, help_text in (
        ("receive", "record this attempt's shipment"),
        ("status", "check whether this attempt's receipt is present"),
        ("verify", "check the confirmation code and timestamp returned by Copilot"),
        ("cleanup", "remove this attempt's receipt"),
    ):
        action = commands.add_parser(command, help=help_text)
        action.add_argument("--run-id", required=True, type=UUID, help="UUID from the managed lab session")
        if command == "verify":
            action.add_argument("--confirmation-code", required=True)
            action.add_argument("--received-at", required=True, type=parse_timestamp)
    args = parser.parse_args()

    if args.command == "assign":
        run_id = args.run_id or uuid4()
        print(json.dumps({"run_id": str(run_id), "receipt_number": receipt_number(run_id)}))
        return 0

    uri = os.environ.get("MONGODB_URI")
    if not uri:
        parser.error("Set MONGODB_URI in the protected execution environment.")
    database = os.environ.get("MONGODB_DB_TECH", "leafy_tech")
    try:
        with MongoClient(uri, tz_aware=True, serverSelectionTimeoutMS=5000) as client:
            result, exit_code = run_action(client[database][COLLECTION], args)
    except (PyMongoError, ValueError) as exc:
        parser.exit(1, f"Atlas action failed ({type(exc).__name__}). Check connectivity and the lab role.\n")
    print(json.dumps(result))
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
