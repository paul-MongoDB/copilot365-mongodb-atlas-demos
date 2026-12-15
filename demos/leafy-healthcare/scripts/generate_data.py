"""Generate the fictional Leafy Healthcare data set into data/*.json.

    python demos/leafy-healthcare/scripts/generate_data.py

Leafy Healthcare is a fictional regional health plan. Every member, clinician, hospital, call and
authorization here is made up. No real patient data was used, and none of this is clinical advice.

The random seed is fixed, so every run produces the same data and the expected answers in
stage/prompts.md stay true. The records the story depends on (Dolores Reyes and the other recent
discharges) are written by hand.

Dates are written relative to ANCHOR, the demo's "today". load_atlas.py shifts every date so that
ANCHOR lands on the day you load, which keeps "discharged four days ago" true on stage.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import random
from pathlib import Path

from bson import json_util

ROOT = Path(__file__).resolve().parent.parent
ANCHOR = dt.datetime(2026, 12, 8, 12, 0)   # noon UTC on the day the data was written
rng = random.Random(31877)


def day(n: int, hour: int = 12, minute: int = 0) -> dt.datetime:
    """n days before the anchor, at the given time."""
    return (ANCHOR - dt.timedelta(days=n)).replace(hour=hour, minute=minute)


# ---------------------------------------------------------------- reference lists

# (hospital, city, 30-day readmission rate for heart failure discharges)
HOSPITALS = [("Cedar Ridge Medical Center", "Mesa", 0.30), ("Harbor Point General Hospital", "Tempe", 0.16),
             ("Summit View Hospital", "Chandler", 0.12), ("Prairie Lakes Medical Center", "Gilbert", 0.22),
             ("Riverbend Regional Hospital", "Scottsdale", 0.08)]
OTHER_READMIT_RATE = 0.11

CARE_MANAGERS = ["Renee Alvarez, RN", "Kofi Mensah, RN", "Dana Whitfield, RN", "Sofia Lindqvist, RN"]
UM_NURSES = ["Ben Okoro, RN", "Hannah Park, RN", "Marcus Bell, RN"]
UM_PHYSICIAN = "Ellen Shaw, MD"
NURSE_LINE = ["Angela Brooks, RN", "Derek Mwangi, RN", "Lupe Castillo, RN", "Joan Petrakis, RN"]
PCPS = ["Alan Whitcomb, MD (Desert Sage Family Medicine)", "Maria Esposito, DO (Red Mountain Primary Care)",
        "Kevin Liang, MD (Gilbert Family Health)", "Nadia Rahman, MD (Tempe Internal Medicine)",
        "Owen Fitzgerald, MD (Camelback Primary Care)", "Grace Adeyemi, MD (East Valley Medical Group)"]
CITIES = ["Mesa", "Tempe", "Chandler", "Gilbert", "Scottsdale", "Phoenix", "Glendale", "Peoria",
          "Queen Creek", "Apache Junction"]
PLANS = ["Medicare Advantage"] * 5 + ["Commercial"] * 4 + ["Medicaid"] * 2

# condition -> comorbidity weight (a simplified Charlson-style index)
CONDITIONS = {"Heart failure": 1, "COPD": 1, "Type 2 diabetes": 1, "Type 2 diabetes with kidney complications": 2,
              "Chronic kidney disease stage 3": 2, "Hypertension": 0, "Atrial fibrillation": 0,
              "Coronary artery disease": 1, "Prior stroke": 1, "Dementia": 1, "Cancer, in treatment": 2,
              "Peripheral vascular disease": 1, "Rheumatoid arthritis": 1, "Depression": 0,
              "Osteoarthritis": 0, "Asthma": 0, "Hypothyroidism": 0, "Obesity": 0}

# code, description, group, follow-up due in days, typical length of stay range, discharge medicines
DIAGNOSES = [
    ("I50.23", "Acute on chronic systolic heart failure", "Heart failure", 7, (3, 7),
     ["furosemide 40 mg daily", "metoprolol succinate 25 mg daily", "sacubitril/valsartan 24/26 mg twice daily",
      "spironolactone 25 mg daily"]),
    ("I50.33", "Acute on chronic diastolic heart failure", "Heart failure", 7, (3, 6),
     ["furosemide 40 mg daily", "empagliflozin 10 mg daily", "sacubitril/valsartan 24/26 mg twice daily"]),
    ("I50.9", "Heart failure, unspecified", "Heart failure", 7, (2, 6),
     ["furosemide 20 mg daily", "carvedilol 6.25 mg twice daily", "sacubitril/valsartan 24/26 mg twice daily"]),
    ("J44.1", "COPD with acute exacerbation", "COPD", 7, (3, 6),
     ["prednisone 40 mg taper", "azithromycin 250 mg daily", "tiotropium inhaler daily"]),
    ("J18.9", "Pneumonia, unspecified organism", "Pneumonia", 7, (3, 6), ["amoxicillin-clavulanate 875 mg twice daily"]),
    ("I21.4", "Non-ST elevation myocardial infarction", "Heart attack", 7, (2, 4),
     ["aspirin 81 mg daily", "ticagrelor 90 mg twice daily", "atorvastatin 80 mg daily", "metoprolol tartrate 25 mg twice daily"]),
    ("E11.65", "Type 2 diabetes with hyperglycemia", "Diabetes", 14, (2, 4), ["insulin glargine 20 units nightly", "metformin 1000 mg twice daily"]),
    ("N39.0", "Urinary tract infection", "Infection", 14, (1, 3), ["cephalexin 500 mg four times daily"]),
    ("A41.9", "Sepsis, unspecified organism", "Infection", 7, (4, 9), ["amoxicillin-clavulanate 875 mg twice daily"]),
    ("S72.001A", "Fracture of neck of right femur, initial encounter", "Hip fracture", 14, (3, 6),
     ["apixaban 2.5 mg twice daily", "acetaminophen 650 mg every 6 hours"]),
    ("I63.9", "Cerebral infarction, unspecified", "Stroke", 7, (2, 6), ["clopidogrel 75 mg daily", "atorvastatin 40 mg daily"]),
    ("K80.00", "Gallstones with acute cholecystitis", "Surgical", 14, (1, 3), ["oxycodone 5 mg as needed", "ondansetron 4 mg as needed"]),
    ("M17.11", "Primary osteoarthritis, right knee (joint replacement)", "Surgical", 14, (1, 3),
     ["apixaban 2.5 mg twice daily", "acetaminophen 650 mg every 6 hours"]),
    ("I48.91", "Atrial fibrillation, unspecified", "Cardiac", 7, (1, 3), ["apixaban 5 mg twice daily", "diltiazem 120 mg daily"]),
    ("K92.2", "Gastrointestinal hemorrhage", "Gastrointestinal", 14, (2, 5), ["pantoprazole 40 mg twice daily"]),
]
DX_WEIGHTS = [10, 6, 4, 9, 8, 5, 6, 7, 4, 4, 4, 5, 6, 5, 4]
DX_CONDITION = {"Heart failure": "Heart failure", "COPD": "COPD", "Diabetes": "Type 2 diabetes"}

FIRST = ["James", "Mary", "Robert", "Patricia", "John", "Jennifer", "Michael", "Linda", "David", "Elizabeth",
         "William", "Barbara", "Richard", "Susan", "Joseph", "Jessica", "Thomas", "Sarah", "Charles", "Karen",
         "Daniel", "Nancy", "Matthew", "Lisa", "Anthony", "Betty", "Mark", "Margaret", "Donald", "Sandra",
         "Steven", "Ashley", "Calvin", "Dorothy", "Andrew", "Kimberly", "Joshua", "Emily", "Kenneth", "Donna",
         "Kevin", "Michelle", "Brian", "Carol", "George", "Amanda", "Edward", "Melissa", "Ronald", "Deborah",
         "Carlos", "Rosa", "Miguel", "Ana", "Jorge", "Guadalupe", "Luis", "Teresa", "Ramon", "Yolanda",
         "Hiroshi", "Mei", "Wei", "Priya", "Raj", "Fatima", "Omar", "Amara", "Kwame", "Ngozi"]
LAST = ["Anderson", "Baker", "Campbell", "Dawson", "Ellis", "Foster", "Graham", "Hayes", "Ingram", "Jenkins",
        "Keller", "Lawson", "Mitchell", "Nolan", "Owens", "Parker", "Quinn", "Russell", "Sanders", "Turner",
        "Underwood", "Vaughn", "Walsh", "Young", "Zimmerman", "Alvarado", "Benitez", "Cordova", "Dominguez",
        "Escobar", "Fuentes", "Gallegos", "Herrera", "Ibarra", "Jimenez", "Lozano", "Medina", "Navarro",
        "Ochoa", "Pacheco", "Rios", "Salazar", "Trujillo", "Valdez", "Zavala", "Chen", "Nguyen", "Patel",
        "Kim", "Singh", "Okafor", "Mensah", "Haddad", "Nakamura", "Petrov"]


# ---------------------------------------------------------------- helpers

def lace(los: int, via_ed: bool, charlson: int, ed_visits: int) -> dict:
    """The LACE index: Length of stay, Acuity, Comorbidity, Emergency visits. 10 or more is high risk."""
    if los < 1:
        length = 0
    elif los <= 3:
        length = los
    elif los <= 6:
        length = 4
    elif los <= 13:
        length = 5
    else:
        length = 7
    acuity = 3 if via_ed else 0
    comorbidity = 5 if charlson >= 4 else charlson
    emergency = min(ed_visits, 4)
    score = length + acuity + comorbidity + emergency
    return {"length_of_stay": length, "acuity": acuity, "comorbidity": comorbidity, "ed_visits": emergency,
            "score": score, "risk": "high" if score >= 10 else "moderate" if score >= 5 else "low"}


def charlson(conditions: list[str]) -> int:
    return sum(CONDITIONS[c] for c in conditions)


def member(member_id: str, name: str, age: int, sex: str, plan: str, city: str, conditions: list[str],
           ed_visits_6m: int, pcp: str | None = None, **extra) -> dict:
    birth = ANCHOR.replace(year=ANCHOR.year - age) - dt.timedelta(days=rng.randint(0, 364))
    return {"member_id": member_id, "name": name, "age": age, "sex": sex, "date_of_birth": birth.replace(hour=0, minute=0),
            "plan": plan, "city": city, "state": "AZ", "pcp": pcp or rng.choice(PCPS), "conditions": conditions,
            "charlson_index": charlson(conditions), "ed_visits_last_6_months": ed_visits_6m,
            "phone": f"480-555-{rng.randint(1000, 9999):04d}", "preferred_language": "English", **extra}


# The members the story depends on.
STORY_MEMBERS = [
    member("LH-0048213", "Dolores Reyes", 72, "F", "Medicare Advantage", "Mesa",
           ["Heart failure", "Type 2 diabetes with kidney complications", "Chronic kidney disease stage 3",
            "Hypertension", "Atrial fibrillation"], 1,
           pcp=PCPS[0], emergency_contact="Carmen Reyes (daughter), 480-555-0188"),
    member("LH-0031590", "Harold Kim", 77, "M", "Medicare Advantage", "Tempe",
           ["COPD", "Coronary artery disease", "Type 2 diabetes", "Hypertension"], 2, pcp=PCPS[3]),
    member("LH-0027744", "Evelyn Marsh", 84, "F", "Medicare Advantage", "Chandler",
           ["Dementia", "Hypothyroidism", "Osteoarthritis", "Chronic kidney disease stage 3"], 1, pcp=PCPS[5]),
    member("LH-0019082", "Ruth Abernathy", 88, "F", "Medicare Advantage", "Gilbert",
           ["Osteoarthritis", "Hypertension", "Depression", "Hypothyroidism", "Prior stroke"], 2, pcp=PCPS[2]),
    member("LH-0062917", "Samuel Ortiz", 61, "M", "Commercial", "Scottsdale",
           ["Type 2 diabetes", "Hypertension", "Obesity"], 2, pcp=PCPS[4]),
    member("LH-0054306", "Walter Jennings", 68, "M", "Medicare Advantage", "Mesa",
           ["Heart failure", "Chronic kidney disease stage 3", "Hypertension"], 2, pcp=PCPS[1]),
    member("LH-0040125", "Gerald Finch", 79, "M", "Medicare Advantage", "Tempe",
           ["Heart failure", "Coronary artery disease", "Atrial fibrillation"], 1, pcp=PCPS[3]),
    member("LH-0036871", "Marlene Oduya", 68, "F", "Medicare Advantage", "Chandler",
           ["Heart failure", "Type 2 diabetes", "Obesity"], 0, pcp=PCPS[5]),
    member("LH-0022458", "Frank Delgado", 81, "M", "Medicare Advantage", "Glendale",
           ["Heart failure", "COPD", "Hypertension"], 1, pcp=PCPS[4]),
    member("LH-0045733", "Bernice Tolliver", 75, "F", "Medicare Advantage", "Mesa",
           ["Heart failure", "Chronic kidney disease stage 3", "Hypertension", "Depression"], 2, pcp=PCPS[0]),
    member("LH-0058204", "Luis Camacho", 66, "M", "Medicare Advantage", "Gilbert",
           ["Heart failure", "Type 2 diabetes", "Hypertension"], 1, pcp=PCPS[2]),
]
REYES, KIM, MARSH, ABERNATHY, ORTIZ, JENNINGS, FINCH, ODUYA, DELGADO, TOLLIVER, CAMACHO = STORY_MEMBERS


def members() -> list[dict]:
    out = list(STORY_MEMBERS)
    seen = {m["name"] for m in out}
    n = 0
    while len(out) < 2000:
        name = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
        if name in seen:
            continue
        seen.add(name)
        plan = rng.choice(PLANS)
        age = rng.randint(65, 92) if plan == "Medicare Advantage" else rng.randint(21, 64)
        k = rng.choices([0, 1, 2, 3, 4, 5], [15, 25, 25, 18, 11, 6])[0] if age >= 65 else rng.choices([0, 1, 2, 3], [45, 30, 18, 7])[0]
        conditions = rng.sample(list(CONDITIONS), k)
        ed = rng.choices([0, 1, 2, 3, 4], [55, 25, 12, 5, 3])[0]
        n += 1
        out.append(member(f"LH-{1000000 + n * 7 + rng.randint(0, 6):07d}", name, age, rng.choice("FM"), plan,
                          rng.choice(CITIES), conditions, ed))
    return out


# ---------------------------------------------------------------- discharges

def meds(names: list[str], filled_on: dt.datetime, fill_prob: float = 0.85) -> list[dict]:
    out = []
    for n in names:
        p = 0.6 if n.startswith("sacubitril") else fill_prob   # the expensive one gets left at the counter
        filled = rng.random() < p
        row = {"drug": n, "filled": filled, "filled_on": filled_on if filled else None}
        if not filled and n.startswith("sacubitril"):
            row["pharmacy_note"] = "Claim reversed at pickup. Member declined, copay $47.00."
        out.append(row)
    return out


def discharge(discharge_id: str, m: dict, dx: tuple, hospital: str, admitted: dt.datetime, discharged: dt.datetime,
              via_ed: bool, disposition: str, discharge_meds: list[dict], followup: dict, prior_auth_id: str | None,
              outreach: dict, care_manager: str | None, readmitted_on: dt.datetime | None = None,
              readmit_hospital: str | None = None) -> dict:
    code, desc, group, due_days, _, _ = dx
    los = max(1, (discharged.date() - admitted.date()).days)
    days_since = (ANCHOR.date() - discharged.date()).days
    readmitted = readmitted_on is not None and readmitted_on <= ANCHOR
    return {"discharge_id": discharge_id, "member_id": m["member_id"], "member_name": m["name"], "age": m["age"],
            "plan": m["plan"], "hospital": hospital, "admitted": admitted, "discharged": discharged,
            "length_of_stay_days": los, "admission_source": "Emergency department" if via_ed else "Direct admission",
            "primary_diagnosis": {"code": code, "description": desc, "group": group},
            "disposition": disposition, "lace": lace(los, via_ed, m["charlson_index"], m["ed_visits_last_6_months"]),
            "discharge_meds": discharge_meds, "followup": {"due_within_days": due_days,
                                                           "due_by": discharged + dt.timedelta(days=due_days), **followup},
            "prior_auth_id": prior_auth_id, "outreach": outreach, "care_manager": care_manager,
            "readmitted_within_30_days": readmitted, "readmitted_on": readmitted_on if readmitted else None,
            "readmission_hospital": readmit_hospital if readmitted else None,
            "status": "open" if days_since <= 30 else "closed"}


def attempts(discharged: dt.datetime, reached: bool, n: int) -> dict:
    rows = []
    for i in range(n):
        when = discharged + dt.timedelta(days=i + 1, hours=rng.randint(-3, 5))
        if when > ANCHOR:
            break
        last = i == n - 1
        rows.append({"at": when, "by": rng.choice(["Jasmine Carter", "Noah Bergstrom", "Tess Okonkwo"]),
                     "outcome": "Reached. Medication reconciliation completed." if (reached and last)
                     else "No answer. Voicemail left."})
    return {"attempts": rows, "reached": reached and bool(rows), "last_attempt": rows[-1]["at"] if rows else None}


def dx_by_code(code: str) -> tuple:
    return next(d for d in DIAGNOSES if d[0] == code)


def story_discharges() -> tuple[list[dict], list[dict]]:
    """The hand-written discharges, and the prior authorizations attached to them."""
    hf = dx_by_code("I50.23")
    ds, pas = [], []

    # Dolores Reyes: the member the demo is about. Four days home, and everything is stuck.
    d4 = day(4, 14, 30)
    ds.append(discharge(
        "DC-2026-31877", REYES, hf, HOSPITALS[0][0], day(9, 3, 15), d4, True, "Home with home health",
        [{"drug": "furosemide 40 mg daily", "filled": True, "filled_on": day(4, 17, 5)},
         {"drug": "metoprolol succinate 25 mg daily", "filled": True, "filled_on": day(4, 17, 5)},
         {"drug": "sacubitril/valsartan 24/26 mg twice daily", "filled": False, "filled_on": None,
          "pharmacy_note": "Claim reversed at pickup. Member declined, copay $47.00."}],
        {"scheduled": False, "date": None, "provider": None,
         "note": "Cedar Ridge cardiology next available appointment is 16 days after discharge."},
        "PA-2026-88412",
        {"attempts": [{"at": day(3, 10, 40), "by": "Jasmine Carter", "outcome": "No answer. Voicemail left."},
                      {"at": day(3, 15, 15), "by": "Jasmine Carter", "outcome": "No answer. Voicemail left."}],
         "reached": False, "last_attempt": day(3, 15, 15)},
        None))
    pas.append({"auth_id": "PA-2026-88412", "member_id": REYES["member_id"], "member_name": REYES["name"],
                "service": "Home health skilled nursing, 6 visits over 30 days",
                "requesting_provider": "Cedar Ridge Medical Center discharge planning (Lena Hoffman, MD, attending)",
                "received": day(4, 16, 10), "urgency": "expedited", "decision_due": day(1, 16, 10),
                "status": "pending", "decided_on": None, "reviewer": UM_NURSES[0], "related_discharge_id": "DC-2026-31877",
                "clinical_summary": ("72-year-old woman discharged after a 5-day admission for acute on chronic systolic "
                                     "heart failure, ejection fraction 30%. Started on sacubitril/valsartan; diuretic "
                                     "titration in progress. Homebound: short of breath on minimal exertion, cannot leave "
                                     "home without assistance. Skilled need: daily weight monitoring with diuretic "
                                     "adjustment parameters, medication teaching and heart failure self-care education. "
                                     "Physician order attached.")})

    # The other four high-risk discharges this week. Their care is on track, which is the contrast.
    ds.append(discharge("DC-2026-31902", KIM, dx_by_code("J44.1"), HOSPITALS[1][0], day(9, 22, 10), day(3, 11, 0), True, "Home",
                        meds(dx_by_code("J44.1")[5], day(3, 15, 0), 1.0),
                        {"scheduled": True, "date": day(-2, 9, 30), "provider": KIM["pcp"]}, None,
                        {"attempts": [{"at": day(2, 10, 5), "by": "Noah Bergstrom", "outcome": "Reached. Medication reconciliation completed."}],
                         "reached": True, "last_attempt": day(2, 10, 5)}, CARE_MANAGERS[1]))
    ds.append(discharge("DC-2026-31918", MARSH, dx_by_code("J18.9"), HOSPITALS[2][0], day(6, 1, 40), day(2, 13, 15), True,
                        "Home with home health", meds(dx_by_code("J18.9")[5], day(2, 16, 0), 1.0),
                        {"scheduled": True, "date": day(-3, 14, 0), "provider": MARSH["pcp"]}, "PA-2026-88377",
                        {"attempts": [{"at": day(1, 11, 20), "by": "Tess Okonkwo", "outcome": "Reached son (caregiver). Medication reconciliation completed."}],
                         "reached": True, "last_attempt": day(1, 11, 20)}, CARE_MANAGERS[2]))
    pas.append({"auth_id": "PA-2026-88377", "member_id": MARSH["member_id"], "member_name": MARSH["name"],
                "service": "Home health skilled nursing, 4 visits over 14 days",
                "requesting_provider": "Summit View Hospital discharge planning", "received": day(3, 9, 30),
                "urgency": "expedited", "decision_due": day(0, 9, 30), "status": "approved", "decided_on": day(3, 14, 45),
                "reviewer": UM_NURSES[1], "related_discharge_id": "DC-2026-31918",
                "clinical_summary": "84-year-old woman with dementia after pneumonia admission. Antibiotic completion, hydration monitoring, caregiver teaching."})
    ds.append(discharge("DC-2026-31861", ABERNATHY, dx_by_code("S72.001A"), HOSPITALS[3][0], day(10, 19, 50), day(5, 10, 0), True,
                        "Skilled nursing facility (Desert Willow Rehabilitation)", [],
                        {"scheduled": True, "date": day(-9, 10, 0), "provider": "Orthopedic surgery, Prairie Lakes Medical Center"},
                        "PA-2026-88340",
                        {"attempts": [{"at": day(4, 9, 0), "by": "Jasmine Carter", "outcome": "Reached at facility. Plan confirmed with facility nurse."}],
                         "reached": True, "last_attempt": day(4, 9, 0)}, CARE_MANAGERS[0]))
    pas.append({"auth_id": "PA-2026-88340", "member_id": ABERNATHY["member_id"], "member_name": ABERNATHY["name"],
                "service": "Skilled nursing facility admission, 14 days", "requesting_provider": "Prairie Lakes Medical Center case management",
                "received": day(6, 11, 0), "urgency": "expedited", "decision_due": day(3, 11, 0), "status": "approved",
                "decided_on": day(6, 15, 20), "reviewer": UM_NURSES[2], "related_discharge_id": "DC-2026-31861",
                "clinical_summary": "88-year-old woman after hip fracture repair. Needs daily physical therapy and skilled nursing for mobility and anticoagulation."})
    ds.append(discharge("DC-2026-31849", ORTIZ, dx_by_code("I21.4"), HOSPITALS[4][0], day(9, 6, 30), day(6, 12, 0), True, "Home",
                        meds(dx_by_code("I21.4")[5], day(6, 15, 30), 1.0),
                        {"scheduled": True, "date": day(-1, 8, 45), "provider": "Riverbend Cardiology"}, "PA-2026-88351",
                        {"attempts": [{"at": day(5, 13, 10), "by": "Noah Bergstrom", "outcome": "Reached. Medication reconciliation completed."}],
                         "reached": True, "last_attempt": day(5, 13, 10)}, CARE_MANAGERS[3]))
    pas.append({"auth_id": "PA-2026-88351", "member_id": ORTIZ["member_id"], "member_name": ORTIZ["name"],
                "service": "Cardiac rehabilitation, 36 sessions", "requesting_provider": "Riverbend Cardiology",
                "received": day(5, 10, 0), "urgency": "standard", "decision_due": day(-2, 10, 0), "status": "approved",
                "decided_on": day(4, 9, 15), "reviewer": UM_NURSES[1], "related_discharge_id": "DC-2026-31849",
                "clinical_summary": "61-year-old man after non-ST elevation myocardial infarction with stent. Standard cardiac rehabilitation referral."})

    # Heart failure discharges from the last month whose nurse line calls sound like Ms. Reyes'.
    for did, m, code, hosp, days_ago, los, cm in [
            ("DC-2026-31790", FINCH, "I50.23", HOSPITALS[1][0], 12, 4, CARE_MANAGERS[1]),
            ("DC-2026-31722", ODUYA, "I50.33", HOSPITALS[2][0], 19, 3, None),
            ("DC-2026-31655", TOLLIVER, "I50.9", HOSPITALS[0][0], 25, 5, CARE_MANAGERS[0]),
            ("DC-2026-31820", CAMACHO, "I50.23", HOSPITALS[3][0], 9, 4, None)]:
        dx = dx_by_code(code)
        out = day(days_ago, 13, 0)
        ds.append(discharge(did, m, dx, hosp, out - dt.timedelta(days=los, hours=5), out, True, "Home",
                            meds(dx[5], out + dt.timedelta(hours=3), 0.9),
                            {"scheduled": True, "date": out + dt.timedelta(days=rng.randint(5, 9), hours=-3), "provider": m["pcp"]},
                            None, attempts(out, True, 1), cm))
    return ds, pas


def random_discharges(pool: list[dict], story_ids: set[str]) -> tuple[list[dict], list[dict]]:
    ds, pas = [], []
    by_condition = {c: [m for m in pool if c in m["conditions"] and m["member_id"] not in story_ids] for c in DX_CONDITION.values()}
    others = [m for m in pool if m["member_id"] not in story_ids]
    n_d, n_pa = 20000, 80000   # below the hand-written 31xxx and 88xxx IDs, so they never collide
    for i in range(720):
        dx = rng.choices(DIAGNOSES, DX_WEIGHTS)[0]
        code, desc, group, due_days, los_range, med_names = dx
        recent = i < 20                      # twenty more discharges in the last week, all lower risk
        days_ago = rng.randint(1, 7) if recent else rng.randint(8, 180)   # none today: the pre-insert query expects none
        hospital = pick_hospital()
        cond = DX_CONDITION.get(group)
        m = rng.choice(by_condition[cond] if cond else others)
        if group in ("Hip fracture", "Stroke", "Heart failure") and m["age"] < 55:
            m = rng.choice([x for x in others if x["age"] >= 55])
        los = rng.randint(*los_range)
        via_ed = rng.random() < 0.75
        if recent:  # keep the week's random discharges below the five hand-written ones
            while lace(los, via_ed, m["charlson_index"], m["ed_visits_last_6_months"])["score"] > 8:
                m = rng.choice(others)
                via_ed = rng.random() < 0.5
                los = rng.randint(1, 3)
        out = day(days_ago, rng.randint(9, 17), rng.choice([0, 15, 30, 45]))
        admitted = out - dt.timedelta(days=los, hours=rng.randint(1, 9))
        if group == "Hip fracture":
            disposition = rng.choice(["Skilled nursing facility (Desert Willow Rehabilitation)", "Skilled nursing facility (Sonoran Care Center)", "Home with home health"])
        elif group in ("Heart failure", "COPD", "Stroke", "Pneumonia") and rng.random() < 0.35:
            disposition = "Home with home health"
        else:
            disposition = "Home"
        n_d += rng.randint(1, 3)
        did = f"DC-2026-{n_d}"
        pa_id = None
        if disposition != "Home" and days_ago >= 1:
            n_pa += rng.randint(1, 4)
            pa_id = f"PA-2026-{n_pa}"
            received = admitted + dt.timedelta(days=max(0, los - 1), hours=2)
            expedited = True
            due = received + dt.timedelta(hours=72)
            decided = received + dt.timedelta(hours=rng.randint(3, 60))
            pas.append({"auth_id": pa_id, "member_id": m["member_id"], "member_name": m["name"],
                        "service": ("Skilled nursing facility admission, 14 days" if disposition.startswith("Skilled")
                                    else f"Home health skilled nursing, {rng.choice([4, 6])} visits over {rng.choice([14, 30])} days"),
                        "requesting_provider": f"{hospital} discharge planning", "received": received,
                        "urgency": "expedited" if expedited else "standard", "decision_due": due,
                        "status": "approved", "decided_on": min(decided, ANCHOR), "reviewer": rng.choice(UM_NURSES),
                        "related_discharge_id": did,
                        "clinical_summary": f"{m['age']}-year-old {'woman' if m['sex'] == 'F' else 'man'} after admission for {desc.lower()}. Post-discharge skilled services requested."})
        scheduled = rng.random() < 0.72
        followup = {"scheduled": scheduled,
                    "date": out + dt.timedelta(days=rng.randint(2, due_days), hours=-2) if scheduled else None,
                    "provider": (m["pcp"] if group not in ("Heart failure", "Heart attack", "Cardiac") else "Riverbend Cardiology") if scheduled else None}
        if disposition.startswith("Skilled"):
            med_rows = []
        else:
            med_rows = meds(med_names, out + dt.timedelta(hours=rng.randint(2, 30)))
        score = lace(los, via_ed, m["charlson_index"], m["ed_visits_last_6_months"])["score"]
        cm = rng.choice(CARE_MANAGERS) if (score >= 10 and rng.random() < 0.9) or rng.random() < 0.3 else None
        rate = next(r for h, _, r in HOSPITALS if h == hospital) if group == "Heart failure" else OTHER_READMIT_RATE
        readmitted_on = out + dt.timedelta(days=rng.randint(2, 28), hours=rng.randint(0, 20)) if rng.random() < rate else None
        ds.append(discharge(did, m, dx, hospital, admitted, out, via_ed, disposition, med_rows, followup, pa_id,
                            attempts(out, rng.random() < 0.8, rng.randint(1, 3)), cm, readmitted_on,
                            rng.choice([h for h, _, _ in HOSPITALS]) if readmitted_on else None))
    return ds, pas


def pick_hospital() -> str:
    return rng.choices([h for h, _, _ in HOSPITALS], [30, 22, 18, 16, 14])[0]


# ---------------------------------------------------------------- prior authorizations

SERVICES = [("Durable medical equipment: hospital bed", "standard"), ("MRI lumbar spine without contrast", "standard"),
            ("Outpatient physical therapy, 12 visits", "standard"), ("CPAP device and supplies", "standard"),
            ("Home infusion antibiotics, 14 days", "expedited"), ("Cardiac rehabilitation, 36 sessions", "standard"),
            ("Continuous glucose monitor", "standard"), ("Power wheelchair", "standard"),
            ("Inpatient rehabilitation facility admission", "expedited"), ("Home oxygen", "expedited")]


def other_prior_auths(pool: list[dict], start_n: int) -> list[dict]:
    out = []
    n = start_n
    # Decided requests over the last 90 days.
    for _ in range(220):
        m = rng.choice(pool)
        service, urgency = rng.choice(SERVICES)
        received = day(rng.randint(8, 90), rng.randint(8, 17), rng.choice([0, 20, 40]))
        due = received + dt.timedelta(hours=72 if urgency == "expedited" else 24 * 7)
        denied = rng.random() < 0.08
        decided = received + dt.timedelta(hours=rng.randint(4, 60 if urgency == "expedited" else 140))
        n += rng.randint(1, 3)
        out.append({"auth_id": f"PA-2026-{n}", "member_id": m["member_id"], "member_name": m["name"], "service": service,
                    "requesting_provider": m["pcp"], "received": received, "urgency": urgency, "decision_due": due,
                    "status": "denied" if denied else "approved", "decided_on": decided,
                    "reviewer": UM_PHYSICIAN if denied else rng.choice(UM_NURSES), "related_discharge_id": None,
                    "clinical_summary": f"{m['age']}-year-old {'woman' if m['sex'] == 'F' else 'man'}. {service}. Documentation reviewed against medical policy."})
    # Pending requests still inside their decision window.
    for _ in range(9):
        m = rng.choice(pool)
        service, urgency = rng.choice(SERVICES)
        if urgency == "expedited":
            received = day(rng.randint(0, 2), rng.randint(8, 17))
        else:
            received = day(rng.randint(0, 5), rng.randint(8, 17))
        n += rng.randint(1, 3)
        out.append({"auth_id": f"PA-2026-{n}", "member_id": m["member_id"], "member_name": m["name"], "service": service,
                    "requesting_provider": m["pcp"], "received": received, "urgency": urgency,
                    "decision_due": received + dt.timedelta(hours=72 if urgency == "expedited" else 24 * 7),
                    "status": "pending", "decided_on": None, "reviewer": rng.choice(UM_NURSES), "related_discharge_id": None,
                    "clinical_summary": f"{m['age']}-year-old {'woman' if m['sex'] == 'F' else 'man'}. {service}. Awaiting review."})
    # Ben's backlog from the Cedar Ridge fax outage: three more overdue expedited home health requests.
    for days_ago, hour in [(3, 9), (4, 15), (3, 11)]:
        m = rng.choice([x for x in pool if x["age"] >= 65])
        received = day(days_ago, hour)
        n += rng.randint(1, 3)
        out.append({"auth_id": f"PA-2026-{n}", "member_id": m["member_id"], "member_name": m["name"],
                    "service": "Home health skilled nursing, 6 visits over 30 days",
                    "requesting_provider": "Cedar Ridge Medical Center discharge planning", "received": received,
                    "urgency": "expedited", "decision_due": received + dt.timedelta(hours=72), "status": "pending",
                    "decided_on": None, "reviewer": UM_NURSES[0], "related_discharge_id": None,
                    "clinical_summary": f"{m['age']}-year-old {'woman' if m['sex'] == 'F' else 'man'} discharged from Cedar Ridge Medical Center. Skilled nursing requested for medication management and monitoring."})
    # One overdue standard request for Hannah.
    m = rng.choice(pool)
    n += 2
    received = day(9, 10)
    out.append({"auth_id": f"PA-2026-{n}", "member_id": m["member_id"], "member_name": m["name"],
                "service": "Durable medical equipment: hospital bed", "requesting_provider": m["pcp"], "received": received,
                "urgency": "standard", "decision_due": received + dt.timedelta(days=7), "status": "pending", "decided_on": None,
                "reviewer": UM_NURSES[1], "related_discharge_id": None,
                "clinical_summary": f"{m['age']}-year-old {'woman' if m['sex'] == 'F' else 'man'}. Hospital bed for home use. Awaiting supplier documentation."})
    return out


# ---------------------------------------------------------------- nurse line calls

# The calls that mean the same thing as Ms. Reyes' call, in each caller's own words. None says "heart failure".
HF_CALLS = [
    (REYES, 1, 22, 40, "Swelling and trouble breathing", "DC-2026-31877",
     "Member says: \"I got home from Cedar Ridge four days ago. My ankles are so swollen I can't get my shoes on, and "
     "I've been sleeping in the recliner because I can't breathe when I lie down flat. The scale says I'm up five "
     "pounds since I got home. The pharmacy wanted forty-seven dollars for the new heart pill and I told them I'd "
     "come back for it.\" No chest pain. Speaking in full sentences. Advised to call her primary care doctor first "
     "thing in the morning, and to call 911 if her breathing gets worse or she has chest pain. Flagged for care "
     "management follow-up.", "Call PCP in the morning"),
    (FINCH, 3, 20, 15, "Swelling and night cough", "DC-2026-31790",
     "Member says: \"My wedding ring won't come off and my socks leave deep marks in my legs by dinner time. I've "
     "been coughing at night and I need three pillows to get any sleep. I'm up six pounds in a week.\" "
     "Denies chest pain. Advised to call his cardiologist in the morning and weigh himself daily.", "Call PCP in the morning"),
    (ODUYA, 6, 19, 5, "Winded and legs feel heavy", "DC-2026-31722",
     "Member says: \"My legs feel like they're full of water and I get winded just walking to the mailbox. I've "
     "been sleeping in my chair for three nights because lying down makes me cough.\" Advised to call her doctor "
     "in the morning and to go to the emergency department if breathing worsens.", "Call PCP in the morning"),
    (DELGADO, 11, 23, 30, "Waking up gasping", None,
     "Member says: \"My shoes don't fit anymore, both feet. I wake up around two in the morning gasping and have to "
     "sit on the edge of the bed until it passes. My belt is two notches tighter than it was a month ago.\" No chest "
     "pain. Advised same-day appointment with his primary care doctor.", "Same-day appointment"),
    (TOLLIVER, 14, 18, 20, "Bloating and ankle swelling", "DC-2026-31655",
     "Member says: \"My belly feels bloated and tight, my ankles puff up by the evening, and I've put on four pounds "
     "in three days. I can't lie flat without feeling like I'm drowning.\" Advised to call her doctor in the morning "
     "and to call 911 if breathing becomes difficult at rest.", "Call PCP in the morning"),
    (CAMACHO, 2, 21, 10, "Short of breath with chores", "DC-2026-31820",
     "Member says: \"I get so short of breath doing the dishes that I have to sit down halfway through. My feet are "
     "swollen and my pants are tight around the waist even though I'm not eating any more than usual.\" Advised to "
     "call his primary care doctor in the morning and weigh himself every day.", "Call PCP in the morning"),
]

# Calls that share a keyword with Ms. Reyes' call but mean something else.
DECOY_CALLS = [
    ("Ankle injury", "Member says: \"I rolled my ankle on the stairs this afternoon and it's swollen and purple. I can "
     "put a little weight on it.\" Advised rest, ice, elevation, and urgent care tomorrow if no better.", "Self-care advice"),
    ("Insect sting", "Member says: \"I got stung by a bee on the back of my hand an hour ago and it's swollen and itchy.\" "
     "No trouble breathing, no hives elsewhere. Advised cold compress and an antihistamine.", "Self-care advice"),
    ("Sore throat", "Member says: \"I have a swollen gland under my jaw and a sore throat for two days.\" No fever. "
     "Advised fluids and to see primary care if not better in three days.", "Self-care advice"),
    ("Knee swelling", "Member says: \"My knee swelled up after my long run yesterday and it's stiff this morning.\" "
     "Advised rest, ice and an anti-inflammatory, and a primary care visit if swelling persists a week.", "Self-care advice"),
    ("Dental swelling", "Member says: \"My face is swollen after a tooth extraction yesterday and it hurts to open my "
     "mouth.\" Advised to call the dental office this morning.", "Call dentist"),
]

# (reason, phrasings, disposition)
CALL_TEMPLATES = [
    ("Child with fever", ["My three-year-old has had a fever of 101 since this afternoon and is fussy but drinking.",
                          "My toddler woke up hot, 102 under the arm, and pulling at her ear."], "Self-care advice"),
    ("Urinary symptoms", ["It burns when I go to the bathroom and I'm going every twenty minutes.",
                          "I have burning when I urinate and some pressure low in my belly."], "Same-day appointment"),
    ("Medication refill", ["I ran out of my blood pressure pills and the pharmacy says they need a new prescription.",
                           "My inhaler refill was denied at the pharmacy and I have two puffs left."], "Refill routed to PCP"),
    ("Rash", ["I have an itchy red rash on both forearms since I did yard work.",
              "There's a rash on my chest that started after I switched laundry detergent."], "Self-care advice"),
    ("Back pain", ["I lifted a box over the weekend and my lower back has been seizing up ever since.",
                   "My back went out this morning and I can barely stand up straight."], "Self-care advice"),
    ("Headache", ["I've had a pounding headache behind my eyes for two days and light bothers me.",
                  "I get these migraines and this one won't quit, I've taken my usual medicine twice."], "Same-day appointment"),
    ("Cough and cold", ["I've had a cough and runny nose for four days, no fever.",
                        "My head is congested and my throat is scratchy, I think it's a cold."], "Self-care advice"),
    ("Nausea", ["I've been throwing up since last night and can't keep water down.",
                "I've had an upset stomach and diarrhea since the barbecue yesterday."], "Self-care advice"),
    ("Blood pressure reading", ["My home monitor says 168 over 98 and I feel fine, should I worry?",
                                "My blood pressure was 90 over 55 this morning and I felt dizzy standing up."], "Call PCP in the morning"),
    ("Blood sugar question", ["My sugar was 310 this morning and I don't know whether to take extra insulin.",
                              "My glucose has been in the 60s before breakfast all week."], "Call PCP in the morning"),
    ("Anxiety", ["I've been having a racing heart and feeling panicky at night, I can't sleep.",
                 "I feel on edge all the time since my father passed and I'm not sleeping."], "Behavioral health referral"),
    ("Dizziness", ["I've been lightheaded getting out of bed the last few mornings.",
                   "The room spins when I turn my head to the left."], "Same-day appointment"),
    ("Eye irritation", ["My eye is red and crusty this morning and my kid had the same thing last week.",
                        "My left eye is pink and watery and feels gritty."], "Same-day appointment"),
    ("Ear pain", ["My ear has been aching since my flight yesterday and I can't hear well out of it.",
                  "My son says his ear hurts and he had a cold last week."], "Same-day appointment"),
    ("Chest pain", ["I've had a tight pressure in my chest for twenty minutes and my left arm feels heavy.",
                    "I'm having chest pain that started while I was mowing the lawn."], "Go to the emergency department now"),
    ("Wound care", ["My surgical incision from last week is red around the edges and a little warm.",
                    "I cut my hand slicing vegetables, it's deep and still bleeding through the bandage."], "Urgent care today"),
    ("Insurance question", ["I got a bill from the hospital and I'm not sure if I should pay it.",
                            "Do I need a referral to see a dermatologist?"], "Transferred to member services"),
    ("Flu symptoms", ["I woke up with body aches, chills and a fever of 101.", "I've got the flu I think, fever and aches since yesterday."], "Same-day appointment"),
    ("Allergies", ["My seasonal allergies are terrible, sneezing and itchy eyes, what can I take?",
                   "My allergy medicine isn't working and I'm congested all day."], "Self-care advice"),
    ("Fall at home", ["My mother slipped in the bathroom this morning, she's bruised but says she's fine.",
                      "I tripped over the dog and landed on my hip, it's sore but I can walk."], "Same-day appointment"),
]


def nurse_line_calls(pool: list[dict], discharges: list[dict]) -> list[dict]:
    out = []
    n = 9000
    recent_by_member = {d["member_id"]: d for d in discharges if (ANCHOR - d["discharged"]).days <= 30}

    def row(m: dict, when: dt.datetime, reason: str, summary: str, disposition: str, discharge_id: str | None) -> dict:
        nonlocal n
        n += rng.randint(1, 3)
        return {"call_id": f"NL-2026-{n:05d}", "member_id": m["member_id"], "member_name": m["name"], "age": m["age"],
                "called_at": when, "nurse": rng.choice(NURSE_LINE), "reason": reason, "summary": summary,
                "disposition": disposition, "recent_discharge": discharge_id is not None, "discharge_id": discharge_id}

    for m, days_ago, h, mi, reason, did, summary, dispo in HF_CALLS:
        out.append(row(m, day(days_ago, h, mi), reason, summary, dispo, did))
    for reason, summary, dispo in DECOY_CALLS:
        m = rng.choice(pool)
        out.append(row(m, day(rng.randint(1, 28), rng.randint(8, 22), rng.randint(0, 59)), reason, summary, dispo,
                       recent_by_member.get(m["member_id"], {}).get("discharge_id")))
    story_ids = {m["member_id"] for m in STORY_MEMBERS}
    for _ in range(180):
        reason, phrasings, dispo = rng.choice(CALL_TEMPLATES)
        m = rng.choice([x for x in pool if x["member_id"] not in story_ids])
        summary = f"Member says: \"{rng.choice(phrasings)}\" {rng.choice(['Advice given per protocol.', 'Reviewed warning signs with the caller.', 'Caller agreed with the plan.'])}"
        out.append(row(m, day(rng.randint(0, 29), rng.randint(7, 23), rng.randint(0, 59)), reason, summary, dispo,
                       recent_by_member.get(m["member_id"], {}).get("discharge_id")))
    out.sort(key=lambda c: c["called_at"])
    return out


# ---------------------------------------------------------------- main

def main() -> None:
    pool = members()
    story_ds, story_pas = story_discharges()
    rand_ds, rand_pas = random_discharges(pool, {m["member_id"] for m in STORY_MEMBERS})
    discharges = story_ds + rand_ds
    prior_auths = story_pas + rand_pas + other_prior_auths(pool, 88500)
    calls = nurse_line_calls(pool, discharges)
    # Members who got a care manager on a discharge carry that assignment.
    cm_by_member = {d["member_id"]: d["care_manager"] for d in discharges if d["care_manager"]}
    for m in pool:
        m["care_manager"] = cm_by_member.get(m["member_id"])

    out = ROOT / "data"
    out.mkdir(exist_ok=True)
    for name, docs in (("members", pool), ("discharges", discharges), ("prior_auths", prior_auths),
                       ("nurse_line_calls", calls)):
        (out / f"{name}.json").write_text(json_util.dumps(docs, indent=1))
        print(f"{name}: {len(docs)}")
    (out / "meta.json").write_text(json.dumps({"anchor": ANCHOR.isoformat()}, indent=1) + "\n")
    print(f"anchor: {ANCHOR:%Y-%m-%d} (load_atlas.py shifts this to the load day)")


if __name__ == "__main__":
    # No options: this only makes --help print the description instead of running.
    argparse.ArgumentParser(description=__doc__,
                            formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    main()
