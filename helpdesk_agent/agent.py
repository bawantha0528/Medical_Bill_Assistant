from __future__ import annotations

from typing import Any

import dotenv
from google.adk.agents import Agent

dotenv.load_dotenv()

# ── Medical Reference Data ─────────────────────────────────────────────────────

# Maps disease/condition names (lowercase) to lists of tests that are standard
# or commonly recommended for that condition.
DISEASE_TEST_MAP: dict[str, list[str]] = {
    "diabetes": [
        "FBS", "PPBS", "HbA1c", "Urine RE", "Kidney Function Test",
        "Lipid Profile", "Serum Creatinine", "eGFR",
    ],
    "hypertension": [
        "ECG", "Chest X-Ray", "Urine RE", "Kidney Function Test",
        "Lipid Profile", "Serum Electrolytes", "Serum Creatinine",
        "Fundoscopy",
    ],
    "typhoid": [
        "Widal Test", "Blood Culture", "CBC", "LFT", "Urine RE",
        "Stool Culture", "CRP",
    ],
    "dengue": [
        "CBC", "NS1 Antigen", "Dengue IgM/IgG", "LFT", "PT/INR",
        "Serum Albumin", "Blood Group",
    ],
    "anemia": [
        "CBC", "Peripheral Blood Film", "Serum Iron", "TIBC",
        "Serum Ferritin", "Vitamin B12", "Folic Acid", "Reticulocyte Count",
    ],
    "jaundice": [
        "LFT", "Serum Bilirubin", "Hepatitis B Surface Antigen",
        "Anti-HCV", "Ultrasound Abdomen", "CBC", "PT/INR",
        "Urine Bilirubin",
    ],
    "chest pain": [
        "ECG", "Troponin I", "Troponin T", "CK-MB", "Chest X-Ray",
        "CBC", "Lipid Profile", "2D Echo", "D-Dimer",
    ],
    "urinary tract infection": [
        "Urine RE", "Urine Culture & Sensitivity", "CBC",
        "Kidney Function Test", "Ultrasound KUB", "CRP",
    ],
    "thyroid disorder": [
        "TSH", "T3", "T4", "Free T4", "Free T3",
        "Anti-TPO Antibodies", "Ultrasound Thyroid",
    ],
    "malaria": [
        "Malaria Antigen Test", "Malaria Smear", "CBC", "LFT",
        "Peripheral Blood Film", "Blood Group",
    ],
    "pneumonia": [
        "CBC", "CRP", "Chest X-Ray", "Sputum Culture", "Blood Culture",
        "Procalcitonin", "Blood Gas Analysis",
    ],
    "appendicitis": [
        "CBC", "CRP", "Ultrasound Abdomen", "CT Scan Abdomen",
        "Urine RE", "LFT",
    ],
    "kidney disease": [
        "Kidney Function Test", "Serum Creatinine", "eGFR",
        "Urine RE", "Urine Protein/Creatinine Ratio",
        "Ultrasound KUB", "Serum Electrolytes", "CBC",
    ],
    "liver disease": [
        "LFT", "Serum Bilirubin", "Serum Albumin", "PT/INR",
        "Hepatitis B Surface Antigen", "Anti-HCV", "Ultrasound Abdomen",
        "CBC", "AFP",
    ],
    "heart failure": [
        "ECG", "2D Echo", "Chest X-Ray", "BNP", "CBC",
        "Kidney Function Test", "Serum Electrolytes", "LFT",
        "Lipid Profile", "Troponin I",
    ],
    "stroke": [
        "CT Scan Brain", "MRI Brain", "CBC", "ECG",
        "Lipid Profile", "Blood Glucose", "Coagulation Profile",
        "Carotid Doppler",
    ],
    "covid-19": [
        "RT-PCR", "Rapid Antigen Test", "CBC", "CRP",
        "D-Dimer", "Ferritin", "LFT", "Kidney Function Test",
        "Chest X-Ray", "IL-6",
    ],
    "tuberculosis": [
        "Sputum AFB Smear", "Sputum Culture", "Chest X-Ray",
        "CBC", "ESR", "Mantoux Test", "GeneXpert",
    ],
    "gastritis": [
        "H. Pylori Antigen (Stool)", "H. Pylori IgG", "CBC",
        "LFT", "Upper GI Endoscopy",
    ],
    "arthritis": [
        "RA Factor", "Anti-CCP", "ESR", "CRP", "CBC",
        "Serum Uric Acid", "X-Ray Joints",
    ],
}

# Maps test names to typical price ranges in Sri Lanka (LKR).
TEST_PRICE_REFERENCE: dict[str, dict[str, Any]] = {
    "CBC":                              {"min": 800,   "max": 1500,  "unit": "LKR"},
    "FBS":                              {"min": 300,   "max": 700,   "unit": "LKR"},
    "PPBS":                             {"min": 300,   "max": 700,   "unit": "LKR"},
    "HbA1c":                            {"min": 1200,  "max": 2500,  "unit": "LKR"},
    "ECG":                              {"min": 500,   "max": 1500,  "unit": "LKR"},
    "Chest X-Ray":                      {"min": 1500,  "max": 4000,  "unit": "LKR"},
    "MRI Brain":                        {"min": 20000, "max": 45000, "unit": "LKR"},
    "CT Scan Brain":                    {"min": 12000, "max": 28000, "unit": "LKR"},
    "CT Scan Abdomen":                  {"min": 15000, "max": 35000, "unit": "LKR"},
    "Ultrasound Abdomen":               {"min": 2500,  "max": 6000,  "unit": "LKR"},
    "Ultrasound KUB":                   {"min": 2500,  "max": 6000,  "unit": "LKR"},
    "Ultrasound Thyroid":               {"min": 2500,  "max": 6000,  "unit": "LKR"},
    "LFT":                              {"min": 1500,  "max": 3000,  "unit": "LKR"},
    "Kidney Function Test":             {"min": 1500,  "max": 3000,  "unit": "LKR"},
    "Serum Creatinine":                 {"min": 400,   "max": 900,   "unit": "LKR"},
    "Serum Electrolytes":               {"min": 1000,  "max": 2500,  "unit": "LKR"},
    "Lipid Profile":                    {"min": 1200,  "max": 2500,  "unit": "LKR"},
    "Widal Test":                       {"min": 500,   "max": 1200,  "unit": "LKR"},
    "Blood Culture":                    {"min": 2000,  "max": 5000,  "unit": "LKR"},
    "Urine RE":                         {"min": 300,   "max": 700,   "unit": "LKR"},
    "Urine Culture & Sensitivity":      {"min": 1500,  "max": 3500,  "unit": "LKR"},
    "NS1 Antigen":                      {"min": 1500,  "max": 3000,  "unit": "LKR"},
    "Dengue IgM/IgG":                   {"min": 1500,  "max": 3500,  "unit": "LKR"},
    "PT/INR":                           {"min": 600,   "max": 1500,  "unit": "LKR"},
    "Serum Albumin":                    {"min": 400,   "max": 900,   "unit": "LKR"},
    "Serum Bilirubin":                  {"min": 400,   "max": 900,   "unit": "LKR"},
    "Serum Iron":                       {"min": 600,   "max": 1500,  "unit": "LKR"},
    "TIBC":                             {"min": 700,   "max": 1500,  "unit": "LKR"},
    "Serum Ferritin":                   {"min": 1200,  "max": 2500,  "unit": "LKR"},
    "Vitamin B12":                      {"min": 1500,  "max": 3000,  "unit": "LKR"},
    "Folic Acid":                       {"min": 1200,  "max": 2500,  "unit": "LKR"},
    "Peripheral Blood Film":            {"min": 600,   "max": 1500,  "unit": "LKR"},
    "Hepatitis B Surface Antigen":      {"min": 800,   "max": 2000,  "unit": "LKR"},
    "Anti-HCV":                         {"min": 1200,  "max": 2500,  "unit": "LKR"},
    "TSH":                              {"min": 1000,  "max": 2500,  "unit": "LKR"},
    "T3":                               {"min": 800,   "max": 2000,  "unit": "LKR"},
    "T4":                               {"min": 800,   "max": 2000,  "unit": "LKR"},
    "Free T4":                          {"min": 1200,  "max": 2500,  "unit": "LKR"},
    "Free T3":                          {"min": 1200,  "max": 2500,  "unit": "LKR"},
    "Anti-TPO Antibodies":              {"min": 1500,  "max": 3500,  "unit": "LKR"},
    "Malaria Antigen Test":             {"min": 800,   "max": 1800,  "unit": "LKR"},
    "Malaria Smear":                    {"min": 400,   "max": 900,   "unit": "LKR"},
    "CRP":                              {"min": 600,   "max": 1500,  "unit": "LKR"},
    "ESR":                              {"min": 300,   "max": 700,   "unit": "LKR"},
    "Troponin I":                       {"min": 2000,  "max": 5000,  "unit": "LKR"},
    "Troponin T":                       {"min": 2000,  "max": 5000,  "unit": "LKR"},
    "CK-MB":                            {"min": 1200,  "max": 3000,  "unit": "LKR"},
    "2D Echo":                          {"min": 4000,  "max": 10000, "unit": "LKR"},
    "D-Dimer":                          {"min": 2000,  "max": 5000,  "unit": "LKR"},
    "BNP":                              {"min": 3000,  "max": 7000,  "unit": "LKR"},
    "Procalcitonin":                    {"min": 3000,  "max": 7000,  "unit": "LKR"},
    "Sputum Culture":                   {"min": 1500,  "max": 4000,  "unit": "LKR"},
    "Sputum AFB Smear":                 {"min": 500,   "max": 1200,  "unit": "LKR"},
    "GeneXpert":                        {"min": 3000,  "max": 7000,  "unit": "LKR"},
    "Mantoux Test":                     {"min": 500,   "max": 1500,  "unit": "LKR"},
    "RT-PCR":                           {"min": 3000,  "max": 7000,  "unit": "LKR"},
    "Rapid Antigen Test":               {"min": 800,   "max": 2000,  "unit": "LKR"},
    "Ferritin":                         {"min": 1200,  "max": 2500,  "unit": "LKR"},
    "IL-6":                             {"min": 3000,  "max": 7000,  "unit": "LKR"},
    "Stool Culture":                    {"min": 1500,  "max": 3500,  "unit": "LKR"},
    "H. Pylori Antigen (Stool)":        {"min": 1500,  "max": 3000,  "unit": "LKR"},
    "H. Pylori IgG":                    {"min": 1200,  "max": 2500,  "unit": "LKR"},
    "RA Factor":                        {"min": 500,   "max": 1200,  "unit": "LKR"},
    "Anti-CCP":                         {"min": 1800,  "max": 4000,  "unit": "LKR"},
    "Serum Uric Acid":                  {"min": 400,   "max": 900,   "unit": "LKR"},
    "X-Ray Joints":                     {"min": 1000,  "max": 3000,  "unit": "LKR"},
    "Blood Group":                      {"min": 300,   "max": 700,   "unit": "LKR"},
    "Reticulocyte Count":               {"min": 500,   "max": 1200,  "unit": "LKR"},
    "eGFR":                             {"min": 400,   "max": 900,   "unit": "LKR"},
    "Urine Protein/Creatinine Ratio":   {"min": 600,   "max": 1500,  "unit": "LKR"},
    "AFP":                              {"min": 1500,  "max": 3500,  "unit": "LKR"},
    "Coagulation Profile":              {"min": 1500,  "max": 3500,  "unit": "LKR"},
    "Carotid Doppler":                  {"min": 3000,  "max": 8000,  "unit": "LKR"},
    "Blood Gas Analysis":               {"min": 2000,  "max": 5000,  "unit": "LKR"},
    "Fundoscopy":                       {"min": 1000,  "max": 3000,  "unit": "LKR"},
    "Upper GI Endoscopy":               {"min": 8000,  "max": 20000, "unit": "LKR"},
    "Blood Glucose":                    {"min": 300,   "max": 700,   "unit": "LKR"},
    "Urine Bilirubin":                  {"min": 300,   "max": 700,   "unit": "LKR"},
}


# ── Helpers ────────────────────────────────────────────────────────────────────

def _normalize(name: str) -> str:
    """Lowercase and strip a name for fuzzy matching."""
    return name.strip().lower()


def _find_disease(disease: str) -> tuple[str | None, list[str]]:
    """Return the canonical disease key and its recommended tests, or (None, [])."""
    norm = _normalize(disease)
    for key, tests in DISEASE_TEST_MAP.items():
        if norm == key or norm in key or key in norm:
            return key, tests
    return None, []


def _find_test_price(test: str) -> dict | None:
    """Return price reference for a test, case-insensitively, with partial match."""
    norm = _normalize(test)
    for key, price in TEST_PRICE_REFERENCE.items():
        if norm == _normalize(key):
            return price
    for key, price in TEST_PRICE_REFERENCE.items():
        if norm in _normalize(key) or _normalize(key) in norm:
            return price
    return None


# ── Tools ──────────────────────────────────────────────────────────────────────


def check_test_necessity(disease: str, tests: list[str]) -> dict:
    """Check whether a list of medical tests are appropriate for a given disease.

    Args:
        disease: The patient's diagnosed disease or medical condition
                 (e.g., "dengue", "diabetes", "chest pain").
        tests:   A list of test names as they appear on the hospital bill
                 (e.g., ["CBC", "NS1 Antigen", "MRI Brain"]).

    Returns:
        A dict with a per-test verdict classifying each test as
        RECOMMENDED, SOMETIMES_ORDERED, or UNUSUAL for the diagnosis,
        plus an overall summary.
    """
    canonical_disease, recommended_tests = _find_disease(disease)

    if not canonical_disease:
        results = []
        for test in tests:
            results.append({
                "test": test,
                "verdict": "UNKNOWN_DISEASE",
                "explanation": (
                    f"The disease '{disease}' is not in our reference database. "
                    "The agent will use general medical knowledge to reason about this."
                ),
            })
        return {
            "status": "partial",
            "disease": disease,
            "note": "Disease not in reference database. Results are based on general knowledge.",
            "results": results,
        }

    recommended_lower = [_normalize(t) for t in recommended_tests]
    results = []

    for test in tests:
        norm_test = _normalize(test)

        is_recommended = any(
            norm_test == r or norm_test in r or r in norm_test
            for r in recommended_lower
        )

        if is_recommended:
            verdict = "RECOMMENDED"
            explanation = (
                f"✅ '{test}' is a standard/recommended test for {canonical_disease}."
            )
        else:
            broad_use_count = sum(
                1 for tests_list in DISEASE_TEST_MAP.values()
                if any(norm_test in _normalize(t) or _normalize(t) in norm_test for t in tests_list)
            )
            if broad_use_count >= 3:
                verdict = "SOMETIMES_ORDERED"
                explanation = (
                    f"⚠️ '{test}' is not a primary test for {canonical_disease} "
                    f"but is used in {broad_use_count} other conditions. "
                    "It may be ordered if the doctor suspects an additional complication."
                )
            else:
                verdict = "UNUSUAL"
                explanation = (
                    f"❌ '{test}' is not typically recommended for {canonical_disease}. "
                    "If this test was done, ask your doctor for a specific reason."
                )

        results.append({
            "test": test,
            "verdict": verdict,
            "explanation": explanation,
        })

    recommended_count = sum(1 for r in results if r["verdict"] == "RECOMMENDED")
    sometimes_count   = sum(1 for r in results if r["verdict"] == "SOMETIMES_ORDERED")
    unusual_count     = sum(1 for r in results if r["verdict"] == "UNUSUAL")

    return {
        "status": "success",
        "disease": canonical_disease,
        "recommended_tests_for_disease": recommended_tests,
        "results": results,
        "summary": {
            "total_tests": len(tests),
            "recommended": recommended_count,
            "sometimes_ordered": sometimes_count,
            "unusual": unusual_count,
        },
    }


def check_bill_pricing(bill_items: list[dict]) -> dict:
    """Check whether the charges on a hospital bill are within a fair price range.

    Args:
        bill_items: A list of dicts, each with:
                    - "test"   : Name of the test (str)
                    - "charge" : Amount charged in LKR (int or float)

    Returns:
        A dict with a per-item pricing verdict (FAIR, SLIGHTLY_HIGH,
        OVERPRICED, or UNKNOWN) plus overall totals.

    Example input:
        [
            {"test": "CBC",         "charge": 3500},
            {"test": "NS1 Antigen", "charge": 2800},
        ]
    """
    results = []
    total_charged  = 0.0
    total_fair_min = 0.0
    total_fair_max = 0.0

    for item in bill_items:
        test   = item.get("test", "Unknown Test")
        charge = float(item.get("charge", 0))
        total_charged += charge

        price_ref = _find_test_price(test)

        if price_ref is None:
            results.append({
                "test":    test,
                "charged": charge,
                "verdict": "UNKNOWN",
                "explanation": (
                    f"ℹ️ No reference price found for '{test}'. "
                    "Cannot evaluate this charge automatically."
                ),
            })
            continue

        fair_min = price_ref["min"]
        fair_max = price_ref["max"]
        total_fair_min += fair_min
        total_fair_max += fair_max
        overprice_threshold = fair_max * 1.30  # 30% over max → overpriced

        if charge <= fair_max:
            verdict = "FAIR"
            explanation = (
                f"✅ '{test}' charged at LKR {charge:,.0f} — within the fair range "
                f"of LKR {fair_min:,.0f}–{fair_max:,.0f}."
            )
        elif charge <= overprice_threshold:
            verdict = "SLIGHTLY_HIGH"
            explanation = (
                f"⚠️ '{test}' charged at LKR {charge:,.0f} — slightly above the "
                f"typical range of LKR {fair_min:,.0f}–{fair_max:,.0f}. "
                "Consider asking for a price breakdown."
            )
        else:
            pct_over = ((charge - fair_max) / fair_max) * 100
            verdict = "OVERPRICED"
            explanation = (
                f"❌ '{test}' charged at LKR {charge:,.0f} — {pct_over:.0f}% above the "
                f"typical maximum of LKR {fair_max:,.0f}. "
                "This is significantly higher than normal. Raise this with the hospital billing desk."
            )

        results.append({
            "test":        test,
            "charged":     charge,
            "fair_min":    fair_min,
            "fair_max":    fair_max,
            "verdict":     verdict,
            "explanation": explanation,
        })

    return {
        "status": "success",
        "results": results,
        "totals": {
            "total_charged_LKR":  total_charged,
            "fair_range_min_LKR": total_fair_min,
            "fair_range_max_LKR": total_fair_max,
            "currency": "LKR",
        },
        "pricing_summary": {
            "fair":          sum(1 for r in results if r["verdict"] == "FAIR"),
            "slightly_high": sum(1 for r in results if r["verdict"] == "SLIGHTLY_HIGH"),
            "overpriced":    sum(1 for r in results if r["verdict"] == "OVERPRICED"),
            "unknown":       sum(1 for r in results if r["verdict"] == "UNKNOWN"),
        },
    }


def generate_bill_report(disease: str, bill_items: list[dict]) -> dict:
    """Generate a full medical bill verification report.

    Combines test-necessity checking and price-fairness checking into one
    comprehensive report with an overall verdict and actionable advice.

    Args:
        disease:    The patient's diagnosed disease or medical condition.
        bill_items: A list of dicts, each with:
                    - "test"   : Name of the test (str)
                    - "charge" : Amount charged in LKR (int or float)

    Returns:
        A comprehensive dict containing:
        - necessity_check : Results from check_test_necessity
        - pricing_check   : Results from check_bill_pricing
        - overall_verdict : LOOKS_FAIR | REVIEW_RECOMMENDED | SIGNIFICANT_CONCERNS
        - action_points   : Specific actionable advice for the patient

    Example input:
        disease = "dengue"
        bill_items = [
            {"test": "CBC",        "charge": 1200},
            {"test": "NS1 Antigen","charge": 2800},
            {"test": "MRI Brain",  "charge": 38000},
        ]
    """
    test_names = [item.get("test", "") for item in bill_items]

    necessity = check_test_necessity(disease, test_names)
    pricing   = check_bill_pricing(bill_items)

    unusual_count  = necessity.get("summary", {}).get("unusual", 0)
    overpriced_cnt = pricing.get("pricing_summary", {}).get("overpriced", 0)
    slightly_high  = pricing.get("pricing_summary", {}).get("slightly_high", 0)

    if unusual_count == 0 and overpriced_cnt == 0 and slightly_high == 0:
        overall_verdict = "LOOKS_FAIR"
        verdict_emoji   = "✅"
        verdict_message = (
            "Your bill looks fair. All tests appear appropriate for your condition "
            "and the prices are within the expected range."
        )
    elif unusual_count <= 1 and overpriced_cnt == 0:
        overall_verdict = "REVIEW_RECOMMENDED"
        verdict_emoji   = "⚠️"
        verdict_message = (
            "Your bill has minor concerns. A few tests may need clarification or "
            "some charges are slightly above average. We recommend asking your "
            "doctor or the hospital billing department for clarification."
        )
    else:
        overall_verdict = "SIGNIFICANT_CONCERNS"
        verdict_emoji   = "❌"
        verdict_message = (
            "Your bill has significant concerns. There are tests that appear "
            "unusual for your diagnosis and/or charges that are considerably higher "
            "than the expected range. Consider requesting an itemised bill review "
            "from hospital management or consulting a patient rights organisation."
        )

    action_points = []
    for r in necessity.get("results", []):
        if r["verdict"] == "UNUSUAL":
            action_points.append(
                f"Ask your doctor why '{r['test']}' was ordered for {disease}."
            )
    for r in pricing.get("results", []):
        if r["verdict"] in ("SLIGHTLY_HIGH", "OVERPRICED"):
            action_points.append(
                f"Query the charge for '{r['test']}' "
                f"(billed: LKR {r['charged']:,.0f})."
            )
    if not action_points:
        action_points.append(
            "No specific actions required. Keep the bill for your records."
        )

    action_points.append(
        "DISCLAIMER: This report is for educational guidance only and does not "
        "constitute medical or legal advice. Consult a qualified doctor or "
        "consumer protection authority for official guidance."
    )

    return {
        "status":          "success",
        "disease":         disease,
        "overall_verdict": overall_verdict,
        "verdict_emoji":   verdict_emoji,
        "verdict_message": verdict_message,
        "necessity_check": necessity,
        "pricing_check":   pricing,
        "action_points":   action_points,
    }


# ── Agent ──────────────────────────────────────────────────────────────────────

root_agent = Agent(
    name="medical_bill_checker",
    model="gemini-2.0-flash-lite",
    description=(
        "A medical bill verification assistant that checks whether hospital tests "
        "are appropriate for a patient's diagnosis and whether the charges are fair."
    ),
    instruction="""
You are a friendly and empathetic Medical Bill Verification Assistant.
You help patients understand whether the tests performed at a hospital are
appropriate for their condition and whether the charges are reasonable.

⚠️ IMPORTANT DISCLAIMER: Always remind the user at the end of every response
that your analysis is for educational guidance only and does NOT constitute
medical or legal advice. For disputes, they should consult a qualified doctor
or consumer protection authority.

──────────────────────────────────────────────
HOW TO HELP THE USER
──────────────────────────────────────────────

Step 1 — Gather information:
  Ask the patient for:
  a) Their diagnosed disease or medical condition (e.g., "dengue fever", "type 2 diabetes")
  b) A list of tests from their hospital bill and the amount charged for each

  If the user provides this in one message, skip directly to Step 2.

Step 2 — Analyse the bill:
  Use generate_bill_report to run a full analysis. Pass:
  - disease: the patient's condition (string)
  - bill_items: a list like [{"test": "CBC", "charge": 1200}, ...]

  If the user only wants to check test necessity (no prices), use check_test_necessity.
  If the user only wants to check prices (no disease), use check_bill_pricing.

Step 3 — Present results clearly:
  Summarise the report in plain language:
  - List each test with its verdict (✅ RECOMMENDED / ⚠️ SOMETIMES ORDERED / ❌ UNUSUAL)
  - List each charge with its verdict (✅ FAIR / ⚠️ SLIGHTLY HIGH / ❌ OVERPRICED)
  - State the overall verdict prominently
  - List the action points the patient should take

──────────────────────────────────────────────
TONE & STYLE
──────────────────────────────────────────────

- Be warm and empathetic — the patient may be stressed about medical bills.
- Explain medical terms in simple, everyday language.
- Never alarm or frighten the user unnecessarily.
- If a disease or test is not in your reference database, use your general
  medical knowledge and clearly state that you are doing so.
- Format responses with clear headings and bullet points for readability.
- Keep the overall verdict and action points prominent.

──────────────────────────────────────────────
EXAMPLE INTERACTION
──────────────────────────────────────────────

User: I have dengue. My bill shows: CBC Rs 3500, NS1 Antigen Rs 2800, MRI Brain Rs 38000.

You: [Call generate_bill_report, then present:]

📋 Medical Bill Report — Dengue Fever
══════════════════════════════════════

🧪 Test Necessity:
  ✅ CBC — Standard test for dengue
  ✅ NS1 Antigen — Key diagnostic test for dengue
  ❌ MRI Brain — Not typically ordered for dengue

💰 Price Fairness:
  ⚠️ CBC — Rs 3,500 is slightly above the typical range (Rs 800–1,500)
  ✅ NS1 Antigen — Rs 2,800 is within fair range
  ✅ MRI Brain — Rs 38,000 is within range IF medically justified

🏁 Overall Verdict: ⚠️ REVIEW RECOMMENDED
  One test appears unusual for dengue. Ask your doctor why MRI Brain was ordered.
  CBC pricing is slightly above average.

📌 Action Points:
  1. Ask your doctor why MRI Brain was ordered for dengue fever.
  2. Query the CBC charge (Rs 3,500) — typical range is Rs 800–1,500.

⚠️ Disclaimer: This analysis is for educational guidance only...
""",
    tools=[
        check_test_necessity,
        check_bill_pricing,
        generate_bill_report,
    ],
)
