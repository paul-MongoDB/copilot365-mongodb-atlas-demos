"""Run the Atlas side of every demo prompt, and print the expected answers. Read-only.

    python demos/leafy-healthcare/scripts/demo_queries.py           # print the answers
    python demos/leafy-healthcare/scripts/demo_queries.py --check   # also exit 1 if a number drifted
    python demos/leafy-healthcare/scripts/demo_queries.py --hood    # the "under the hood" view for the audience
    python demos/leafy-healthcare/scripts/demo_queries.py --pipeline  # the readmission aggregation, for the audience
"""

from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[3] / "common"))
import _env  # noqa: F401  loads the top-level .env

import argparse
import datetime as dt
import json
import os
import sys

from pymongo import MongoClient

REYES = "DC-2026-31877"
REYES_CALL_WORDS = ("My ankles are so swollen I can't get my shoes on, and I've been sleeping in the recliner because I "
                    "can't breathe when I lie down flat. The scale says I'm up five pounds since I got home.")
# Atlas work list: the five highest LACE scores among discharges in the last seven days.
TOP5 = [("Dolores Reyes", 13), ("Harold Kim", 12), ("Evelyn Marsh", 11), ("Ruth Abernathy", 10), ("Samuel Ortiz", 9)]
# Related calls: the six nurse line calls that describe fluid overload in the caller's own words.
HF_CALLERS = {"Dolores Reyes", "Gerald Finch", "Marlene Oduya", "Frank Delgado", "Bernice Tolliver", "Luis Camacho"}
# Q&A: heart failure readmissions by hospital. Only discharges at least 30 days old count, so every member
# has had the full window. Cedar Ridge is first by a clear margin.
CEDAR_RIDGE = ("Cedar Ridge Medical Center", 36, 12)
OVERDUE_BY_REVIEWER = {"Ben Okoro, RN": 4, "Hannah Park, RN": 1}
UNFILLED_SACUBITRIL = 8

failures: list[str] = []


def check(label: str, got, want, hint: str = "") -> None:
    ok = got == want
    print(f"  {'ok ' if ok else 'BAD'} {label}: {got}" + ("" if ok else f" (expected {want})"))
    if not ok:
        failures.append(label)
        if hint:
            print(f"      {hint}")


def anchor(db) -> dt.datetime:
    state = db["_demo_state"].find_one({"_id": "leafy_healthcare"})
    if not state:
        sys.exit("No _demo_state marker. Run load_atlas.py first.")
    return state["anchor"]


def today_utc() -> dt.date:
    return dt.datetime.now(dt.timezone.utc).date()


def work_list(db, now: dt.datetime) -> list[dict]:
    return list(db.discharges.find({"discharged": {"$gte": now - dt.timedelta(days=7)}},
                                   {"_id": 0, "member_name": 1, "age": 1, "hospital": 1, "primary_diagnosis.group": 1,
                                    "discharged": 1, "lace.score": 1, "followup.scheduled": 1, "discharge_meds": 1,
                                    "prior_auth_id": 1}).sort("lace.score", -1).limit(5))


def vector_match(db, limit: int = 6) -> list[dict]:
    return list(db.nurse_line_calls.aggregate([
        {"$vectorSearch": {"index": "calls_semantic", "path": "summary", "query": {"text": REYES_CALL_WORDS},
                           "numCandidates": 200, "limit": limit}},
        {"$project": {"_id": 0, "member_name": 1, "reason": 1, "recent_discharge": 1, "score": {"$meta": "vectorSearchScore"}}}]))


def readmission_pipeline(now: dt.datetime) -> list[dict]:
    return [
        {"$match": {"primary_diagnosis.group": "Heart failure",
                    "discharged": {"$gte": now - dt.timedelta(days=180), "$lt": now - dt.timedelta(days=30)}}},
        {"$group": {"_id": "$hospital", "discharges": {"$sum": 1},
                    "readmitted": {"$sum": {"$cond": ["$readmitted_within_30_days", 1, 0]}}}},
        {"$project": {"discharges": 1, "readmitted": 1,
                      "rate_pct": {"$round": [{"$multiply": [{"$divide": ["$readmitted", "$discharges"]}, 100]}, 1]}}},
        {"$sort": {"rate_pct": -1}},
    ]


def readmissions(db, now: dt.datetime) -> list[dict]:
    return list(db.discharges.aggregate(readmission_pipeline(now)))


def overdue(db, now: dt.datetime) -> dict:
    rows = db.prior_auths.aggregate([{"$match": {"status": "pending", "decision_due": {"$lt": now}}},
                                     {"$group": {"_id": "$reviewer", "n": {"$sum": 1}}}])
    return {r["_id"]: r["n"] for r in rows}


def unfilled(db, now: dt.datetime) -> list[dict]:
    return list(db.discharges.find({"primary_diagnosis.group": "Heart failure", "discharged": {"$gte": now - dt.timedelta(days=30)},
                                    "discharge_meds": {"$elemMatch": {"drug": {"$regex": "^sacubitril"}, "filled": False}}},
                                   {"_id": 0, "member_name": 1, "discharged": 1, "care_manager": 1}).sort("discharged", -1))


def show_pipeline(db, now: dt.datetime) -> None:
    print("The pipeline, one stage per step:\n")
    print(json.dumps(readmission_pipeline(now), indent=2, default=lambda d: d.strftime("%Y-%m-%d")))
    print("\nThe result:\n")
    for r in readmissions(db, now):
        print(f"  {r['rate_pct']:>5}%  {r['readmitted']:>2} of {r['discharges']:>2}  {r['_id']}")


def hood(db) -> None:
    idx = next(iter(db.nurse_line_calls.list_search_indexes("calls_semantic")), None)
    if not idx:
        sys.exit("The vector index calls_semantic does not exist. Run load_atlas.py first.")
    print("1. The whole vector index. Atlas embeds `summary` itself with voyage-4:\n")
    print(json.dumps(idx["latestDefinition"], indent=2))
    doc = db.discharges.find_one({"discharge_id": REYES}, {"_id": 0, "member_name": 1, "hospital": 1, "primary_diagnosis": 1,
                                                           "lace": 1, "discharge_meds": 1, "followup": 1, "prior_auth_id": 1,
                                                           "outreach.reached": 1, "care_manager": 1})
    print("\n2. The discharge document. Medicines, follow-up, outreach and the risk score live inside it, so one read gets everything:\n")
    print(json.dumps(doc, indent=2, default=str))
    print("\n3. The query. Plain English goes straight into $vectorSearch:\n")
    print(json.dumps({"$vectorSearch": {"index": "calls_semantic", "path": "summary",
                                        "query": {"text": REYES_CALL_WORDS[:60] + "..."},
                                        "numCandidates": 200, "limit": 6}}, indent=2))
    print()
    for r in vector_match(db):
        print(f"  {r['score']:.3f}  {r['member_name']:<18} {r['reason']}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="exit 1 if a checked number drifted")
    ap.add_argument("--hood", action="store_true", help="print the index, a document and the query")
    ap.add_argument("--pipeline", action="store_true", help="print the readmission aggregation and its result")
    args = ap.parse_args()
    uri = os.environ.get("MONGODB_URI") or sys.exit("Set MONGODB_URI first.")
    db = MongoClient(uri)[os.environ.get("MONGODB_DB_HEALTHCARE", "leafy_healthcare")]
    now = anchor(db)
    if args.hood:
        hood(db)
        return
    if args.pipeline:
        show_pipeline(db, now)
        return

    print(f"Data anchored to {now:%Y-%m-%d} ({now:%A}). Today is {today_utc()} UTC.")
    check("anchor is today", now.date(), today_utc(),
          "Copilot counts days from the real date. Run load_atlas.py --replace-demo-data to re-anchor.")

    print("Atlas work list (discharges in the last seven days, highest LACE first)")
    rows = work_list(db, now)
    for d in rows:
        filled = sum(m["filled"] for m in d["discharge_meds"])
        print(f"  {d['lace']['score']:>2}  {d['member_name']:<16} {d['hospital']:<30} {d['primary_diagnosis']['group']:<14} "
              f"{(now.date() - d['discharged'].date()).days}d  follow-up {'booked' if d['followup']['scheduled'] else 'NOT booked'}  "
              f"meds {filled}/{len(d['discharge_meds'])}  auth {d['prior_auth_id'] or 'none'}")
    check("top five in order", [(d["member_name"], d["lace"]["score"]) for d in rows], TOP5)

    print("Care plan: Dolores Reyes")
    r = db.discharges.find_one({"discharge_id": REYES})
    pa = db.prior_auths.find_one({"auth_id": r["prior_auth_id"]})
    check("days since discharge", (now.date() - r["discharged"].date()).days, 4)
    check("follow-up not booked", r["followup"]["scheduled"], False)
    check("sacubitril/valsartan not filled", [m["filled"] for m in r["discharge_meds"]], [True, True, False])
    check("home health auth pending", pa["status"], "pending")
    check("auth past its 72-hour deadline", pa["decision_due"] < now, True)
    check("no care manager", r["care_manager"], None)
    check("not reached", r["outreach"]["reached"], False)
    call = db.nurse_line_calls.find_one({"member_id": r["member_id"]}, sort=[("called_at", -1)])
    check("nurse line call last night", (now.date() - call["called_at"].date()).days, 1)

    print("Related calls: meaning search over nurse line calls")
    matches = vector_match(db)
    for m in matches:
        print(f"  {m['score']:.3f}  {m['member_name']:<18} {m['reason']:<34} recent discharge: {m['recent_discharge']}")
    check("top match", matches[0]["member_name"] if matches else "no results", "Dolores Reyes",
          "" if matches else "Vector search returned nothing. Is the index calls_semantic built? See load_atlas.py.")
    check("top six are the six fluid-overload calls", {m["member_name"] for m in matches}, HF_CALLERS)

    print("Before the live insert: Cedar Ridge discharges today, before the live insert")
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    n_today = db.discharges.count_documents({"hospital": "Cedar Ridge Medical Center", "discharged": {"$gte": today_start}})
    check("none yet", n_today, 0, "The live insert from an earlier run is still in. Run live_insert.py --undo first.")

    print("Q&A: heart failure readmissions by hospital, discharges 30 to 180 days ago")
    rates = readmissions(db, now)
    for x in rates:
        print(f"  {x['rate_pct']:>5}%  {x['readmitted']:>2} of {x['discharges']:>2}  {x['_id']}")
    check("Cedar Ridge first", (rates[0]["_id"], rates[0]["discharges"], rates[0]["readmitted"]), CEDAR_RIDGE)

    print("Q&A: pending authorizations past their deadline, by reviewer")
    od = overdue(db, now)
    print(f"  {od}")
    check("overdue by reviewer", od, OVERDUE_BY_REVIEWER)

    print("Q&A: heart failure discharges in the last 30 days with sacubitril/valsartan unfilled")
    uf = unfilled(db, now)
    for x in uf:
        print(f"  {x['discharged']:%b %d}  {x['member_name']:<18} care manager: {x['care_manager'] or 'none'}")
    check("unfilled count", len(uf), UNFILLED_SACUBITRIL)

    if args.check and failures:
        sys.exit(f"\nDRIFT: {', '.join(failures)}")
    print("\nall checks passed" if not failures else f"\n{len(failures)} check(s) differ")


if __name__ == "__main__":
    main()
