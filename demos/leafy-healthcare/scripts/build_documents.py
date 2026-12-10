"""Build the Word documents for the Leafy Healthcare demo, and the Teams post sheet.

    python demos/leafy-healthcare/scripts/build_documents.py
        ->  onedrive/*.docx            (upload these to OneDrive)
        ->  teams/TEAMS_MESSAGES.md    (post these in Teams)
        ->  fallback/Transitions of Care East Valley channel export.docx   (upload only if Teams is not indexed)

All wording is original and fictional. Leafy Healthcare is not a real health plan, and these documents are
not clinical guidance.
"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
FOOTER = "Leafy Healthcare. Fictional document created for a product demonstration. Not clinical guidance."
TEAM, CHANNEL = "Leafy Healthcare (DEMO)", "Transitions of Care East Valley"

# (subject, sender, role, paragraphs). No weekday names, so the posts stay true whenever you present.
POSTS = [
    ("$0 copay for heart failure medicines after discharge", "Priya Nair", "Clinical Pharmacist",
     ["Reminder for anyone working heart failure discharges: our Heart Failure Medication Program gives members a $0 "
      "copay for 90 days on their heart failure medicines, including sacubitril/valsartan, which is normally tier 3 "
      "with a $47 copay. The pharmacy does not apply it on its own. Message me the member ID and I will call the "
      "pharmacy with the override, usually within the hour."]),
    ("7-day cardiology follow-ups: use Riverbend", "Tom Whitaker", "Hospital Liaison",
     ["Cedar Ridge cardiology's next open follow-up slot is more than two weeks out. For a 7-day follow-up after a "
      "heart failure admission, use the heart failure clinic at Riverbend Cardiology. They hold same-week slots for "
      "our members. Call their scheduling line and say it is a transitions of care referral."]),
    ("This week's Cedar Ridge discharges", "Jasmine Carter", "Care Coordinator",
     ["Cedar Ridge sent this week's discharge list: six of our members, including Dolores Reyes, heart failure, LACE "
      "13, going home with home health. I called Ms. Reyes twice the day after she got home, at 10:40 and 3:15, no "
      "answer, and left voicemails both times. Nobody is assigned as her care manager yet. I will keep trying."]),
    ("Home health queue from Cedar Ridge", "Ben Okoro", "Utilization Management Nurse",
     ["Heads up on home health requests from Cedar Ridge: their fax line was down for an afternoon and everything "
      "landed in my queue at once the next morning. I have about a dozen and I am working them in the order received. "
      "If one is time-critical, tell me and I will pull it forward. If the criteria in MP-114 are met I can approve "
      "it the same day."]),
    ("Dolores Reyes: daughter called", "Jasmine Carter", "Care Coordinator",
     ["Ms. Reyes' daughter Carmen called the main line this morning. Her mother's discharge paperwork says a home "
      "nurse will visit, and nobody has come. She says her mother is more swollen than when she left the hospital. "
      "I have asked our team lead to take a look this morning."]),
]


def new_doc(title: str, subtitle: str, created=datetime(2026, 2, 3, 9, 0), modified=datetime(2026, 9, 14, 9, 0)) -> Document:
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10.5)
    r = doc.add_paragraph().add_run("LEAFY HEALTHCARE")
    r.bold = True
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0x00, 0x68, 0x4A)
    doc.add_heading(title, level=0)
    doc.add_paragraph(subtitle).runs[0].italic = True
    cp = doc.core_properties  # python-docx defaults to 2013 and 'python-docx'; Copilot shows these
    cp.author = cp.last_modified_by = "Leafy Healthcare Clinical Operations"
    cp.title = title
    cp.comments = ""
    cp.created, cp.modified = created, modified
    footer = doc.sections[0].footer.paragraphs[0]
    footer.text = FOOTER
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.runs[0].font.size = Pt(8)
    return doc


def numbered(doc: Document, *items: str) -> None:
    # Literal numbers, so "rule 2" means the same thing in Word and in Copilot's text extract.
    for i, t in enumerate(items, 1):
        p = doc.add_paragraph(f"{i}.\t{t}")
        p.paragraph_format.left_indent = Inches(0.35)
        p.paragraph_format.first_line_indent = Inches(-0.25)
        p.paragraph_format.tab_stops.add_tab_stop(Inches(0.35))


def program_guide() -> None:
    doc = new_doc("Transitions of Care Program Guide",
                  "How the care management team follows members home from the hospital. Owner: Clinical Operations. "
                  "Revision 2026-09.")
    doc.add_heading("1. Who is in the program", level=1)
    doc.add_paragraph("Every member discharged from an inpatient stay enters the program for 30 days. The LACE index "
                      "(length of stay, acuity, comorbidity and emergency visits) sets the risk level. A LACE score of 10 "
                      "or more is high risk.")
    numbered(doc,
             "High-risk members are assigned a named care manager, a registered nurse, within one business day of "
             "discharge, and the care manager contacts them at least weekly for 30 days.",
             "Moderate-risk members (LACE 5 to 9) receive the outreach call and the follow-up visit check. Low-risk "
             "members receive the outreach call.")
    doc.add_heading("2. Timelines", level=1)
    numbered(doc,
             "Outreach call within two business days of discharge. On the first contact, reconcile every discharge "
             "medicine: confirm it was filled and the member knows how to take it.",
             "A follow-up visit within 7 days of discharge for heart failure, COPD, heart attack, pneumonia and stroke. "
             "Within 14 days for everything else. If the discharging hospital cannot offer a slot in time, book the visit "
             "with an in-network clinic that can.",
             "Home health ordered at discharge must start within 48 hours of the member arriving home. If the "
             "authorization is still pending at 48 hours, the care manager escalates it to utilization management the "
             "same day.")
    doc.add_heading("3. Red flags: same-day clinical callback", level=1)
    doc.add_paragraph("Any of these, reported by the member, a family member or the nurse line, requires a callback from "
                      "a registered nurse the same day, and a call to the treating physician's office:")
    numbered(doc,
             "Weight gain of 3 pounds or more in 2 days, or 5 pounds or more in a week, after a heart failure admission.",
             "New or worsening swelling of the legs, ankles or abdomen.",
             "Needing to sleep sitting up, or waking at night short of breath.",
             "Shortness of breath at rest, or a new cough that is worse lying down.",
             "Chest pain, fainting or confusion: tell the member to call 911.")
    doc.add_heading("4. Members we cannot reach", level=1)
    numbered(doc,
             "After two attempts on different days with no answer, send the outreach letter, try the emergency contact "
             "on file and notify the primary care office.",
             "A call from a family member counts as contact. Return it the same day.")
    doc.add_heading("5. Escalation to the team lead", level=1)
    doc.add_paragraph("The team lead reviews, the same day, any high-risk member with no successful contact by the third "
                      "day after discharge, any home health authorization that has passed its decision deadline, and "
                      "any red flag without a completed callback.")
    doc.add_heading("6. What we measure", level=1)
    doc.add_paragraph("The 30-day all-cause readmission rate, by hospital and by diagnosis. The target for heart failure "
                      "discharges is under 15%. The follow-up visit rate within 7 days. The share of discharge medicines "
                      "filled within 3 days.")
    doc.save(ROOT / "onedrive" / "Leafy Healthcare Transitions of Care Program Guide (Rev 2026-09).docx")


def medical_policy() -> None:
    doc = new_doc("Medical Policy MP-114: Home Health Skilled Nursing",
                  "Coverage criteria and review timelines for skilled nursing in the home. Owner: Utilization Management. "
                  "Effective 2026-01-01. This copy is an excerpt.")
    doc.add_heading("1. Coverage criteria", level=1)
    doc.add_paragraph("Skilled nursing in the home is covered when all of the following are met:")
    numbered(doc,
             "The treating physician has ordered it, and the order is on file.",
             "The member is homebound: leaving home requires considerable and taxing effort, or the help of another "
             "person or a device.",
             "There is a skilled need that only a licensed nurse can meet. Examples: medication titration with "
             "physician parameters, daily weight or vital sign monitoring with action thresholds, disease self-care "
             "education after a new diagnosis or a change in treatment, wound care, or intravenous therapy.",
             "The initial approval covers up to 6 visits over 30 days after discharge. Further visits need a progress "
             "note.")
    doc.add_heading("2. Review timelines", level=1)
    numbered(doc,
             "Expedited review: a decision within 72 hours of receiving the request, when a delay could seriously "
             "jeopardize the member's health. Every home health request that follows an inpatient discharge for heart "
             "failure, COPD, stroke or pneumonia is reviewed as expedited.",
             "Standard review: a decision within 7 calendar days of receiving the request.",
             "A request that has passed its deadline is reported to the utilization management supervisor and the "
             "care management team lead the same day.")
    doc.add_heading("3. Who decides", level=1)
    numbered(doc,
             "A nurse reviewer may approve a request that meets the criteria in section 1.",
             "Only a physician reviewer may deny a request, and only after offering the requesting physician a "
             "peer-to-peer conversation.",
             "Services needed to avoid a readmission are never delayed for missing paperwork that the plan can obtain "
             "itself.")
    doc.save(ROOT / "onedrive" / "Leafy Healthcare Medical Policy MP-114 Home Health Skilled Nursing.docx")


def pharmacy_program() -> None:
    doc = new_doc("Heart Failure Medication Program 2026",
                  "Pharmacy benefit summary for members discharged after a heart failure admission. Owner: Pharmacy "
                  "Services.")
    doc.add_heading("How the program works", level=1)
    numbered(doc,
             "A member discharged with a heart failure diagnosis pays a $0 copay for 90 days on the heart failure "
             "medicines below, at any in-network pharmacy.",
             "Covered medicines: sacubitril/valsartan; empagliflozin and dapagliflozin; metoprolol succinate and "
             "carvedilol; spironolactone and eplerenone; furosemide, torsemide and bumetanide.",
             "Outside the program, sacubitril/valsartan is a tier 3 medicine with a $47 copay for a 30-day supply. "
             "Cost is the most common reason a member leaves it at the pharmacy counter.",
             "The pharmacy does not apply the program automatically. A clinical pharmacist on the care management team "
             "calls the pharmacy with the override, or the member calls member services. A reversed claim can be "
             "re-run the same day.",
             "The program starts on the discharge date, so the 90 days are not extended by a late start.")
    doc.save(ROOT / "onedrive" / "Leafy Healthcare Heart Failure Medication Program 2026.docx")


def channel_export() -> None:
    doc = new_doc(f"{CHANNEL} channel export",
                  f"Team: {TEAM}. Channel: {CHANNEL}. Posts in the order they were made.",
                  created=datetime(2026, 12, 8, 9, 0), modified=datetime(2026, 12, 8, 9, 0))
    for subject, sender, role, paras in POSTS:
        doc.add_heading(subject, level=2)
        doc.add_paragraph(f"Posted by {sender} ({role})").runs[0].italic = True
        for t in paras:
            doc.add_paragraph(t)
    doc.save(ROOT / "fallback" / f"{CHANNEL} channel export.docx")


def teams_sheet() -> None:
    lines = [
        "# Teams posts for the Leafy Healthcare demo", "",
        f"Create a team called **{TEAM}** with a standard channel called **{CHANNEL}**.",
        "For each post below, start a new post, paste the subject into the subject box, and paste the",
        "message into the message box. Change nothing. Post them in this order, at least two days before",
        "you present, so Copilot can find them. Upload `fallback/Transitions of Care East Valley channel",
        "export.docx` to the **Leafy Healthcare Demo** folder in OneDrive at the same time, in case Teams has",
        "not indexed the posts by demo day.", "", "---", ""]
    for i, (subject, sender, role, paras) in enumerate(POSTS, 1):
        lines += [f"## Post {i}", "", "**Subject:**", "", "```", subject, "```", "", "**Message:**", "", "```",
                  f"Posting for {sender}, {role}:", "", *paras, "```", "", "---", ""]
    (ROOT / "teams" / "TEAMS_MESSAGES.md").write_text("\n".join(lines))


def main() -> None:
    for d in ("onedrive", "teams", "fallback"):
        (ROOT / d).mkdir(exist_ok=True)
    program_guide()
    medical_policy()
    pharmacy_program()
    channel_export()
    teams_sheet()
    for p in sorted((ROOT / "onedrive").glob("*.docx")):
        print(p.name)


if __name__ == "__main__":
    # No options: this only makes --help print the description instead of running.
    argparse.ArgumentParser(description=__doc__,
                            formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    main()
