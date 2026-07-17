# nlu_engine.py
# Lightweight rule-based Natural Language Understanding engine for the KSP
# Conversational Crime Intelligence Interface. Performs intent classification,
# entity extraction (FIR numbers, names, districts, crime types), maintains
# conversational context for follow-up queries, and returns an explainable
# "evidence trail" alongside every answer (records + fields actually used).

import re
from crime_data import (
    FIR_RECORDS, FIR_INDEX, ACCUSED_PROFILES, VICTIM_PROFILES,
    ACCUSED_FINANCIAL_LINKS, get_case_summary, DISTRICT_GEO,
)

DISTRICTS = {
    "dharwad": "Dharwad (Hubli)", "hubli": "Dharwad (Hubli)",
    "belgaum": "Belgaum Division", "belagavi": "Belgaum Division",
    "mysore": "Mysore Division", "mysuru": "Mysore Division",
    "bangalore": "Bangalore Urban", "bengaluru": "Bangalore Urban",
}

ALL_NAMES = list(ACCUSED_PROFILES.keys()) + list(VICTIM_PROFILES.keys())
FIR_PATTERN = re.compile(r"\b\d{15,18}\b")


def _find_names(text_lower, name_list):
    found = []
    for n in name_list:
        if n.lower() in text_lower:
            found.append(n)
    return found


def _find_district(text_lower):
    for key, full in DISTRICTS.items():
        if key in text_lower:
            return full, key
    return None, None


def _extract_fir(text):
    m = FIR_PATTERN.search(text)
    return m.group(0) if m else None


TRANSLATIONS_LABELS = {
    "en": {"evidence": "Evidence Trail", "confidence": "Confidence",
           "fir": "FIR", "accused": "Accused", "victim": "Victim(s)",
           "status": "Status", "no_match": "No matching record found in CaseMaster for that query. Try a FIR number, an accused/victim name, or a district."},
    "hi": {"evidence": "साक्ष्य पथ", "confidence": "विश्वास स्तर",
           "fir": "एफआईआर", "accused": "आरोपी", "victim": "पीड़ित",
           "status": "स्थिति", "no_match": "इस प्रश्न के लिए कोई मिलान रिकॉर्ड नहीं मिला। कृपया एफआईआर नंबर, नाम या जिला आज़माएं।"},
    "mr": {"evidence": "पुरावा मार्ग", "confidence": "विश्वासार्हता",
           "fir": "एफआयआर", "accused": "आरोपी", "victim": "पीडित",
           "status": "स्थिती", "no_match": "या प्रश्नासाठी जुळणारी नोंद आढळली नाही. एफआयआर क्रमांक, नाव किंवा जिल्हा वापरून पहा."},
    "kn": {"evidence": "ಸಾಕ್ಷ್ಯ ಹಾದಿ", "confidence": "ವಿಶ್ವಾಸಾರ್ಹತೆ",
           "fir": "ಎಫ್‌ಐಆರ್", "accused": "ಆರೋಪಿ", "victim": "ಸಂತ್ರಸ್ತ",
           "status": "ಸ್ಥಿತಿ", "no_match": "ಈ ಪ್ರಶ್ನೆಗೆ ಹೊಂದಾಣಿಕೆಯ ದಾಖಲೆ ಕಂಡುಬಂದಿಲ್ಲ. ಎಫ್‌ಐಆರ್ ಸಂಖ್ಯೆ, ಹೆಸರು ಅಥವಾ ಜಿಲ್ಲೆಯನ್ನು ಪ್ರಯತ್ನಿಸಿ."},
}


def process_query(user_query, lang, session_context):
    """
    Returns dict: {
        text: <html answer string>,
        evidence: [ {source, detail}, ... ],
        confidence: int,
        district_id/name/lat/lng/active_cases (optional, for map sync),
        new_context: dict to merge into session
    }
    """
    text = user_query.strip()
    text_lower = text.lower()
    L = TRANSLATIONS_LABELS.get(lang, TRANSLATIONS_LABELS["en"])
    new_context = {}

    fir_no = _extract_fir(text)
    names_found = _find_names(text_lower, ALL_NAMES)
    district_name, district_key = _find_district(text_lower)

    # ---- Follow-up resolution: reuse last FIR/name if current query lacks entities ----
    is_followup = False
    if not fir_no and not names_found and session_context.get("last_fir"):
        followup_triggers = ["accused", "victim", "who", "status", "network", "associate", "risk", "similar", "उसे", "त्या", "ಅವರ"]
        if any(w in text_lower for w in followup_triggers):
            fir_no = session_context["last_fir"]
            is_followup = True

    # ---- Intent: specific FIR lookup / follow-up on a case ----
    if fir_no and fir_no in FIR_INDEX:
        fir = FIR_INDEX[fir_no]
        new_context["last_fir"] = fir_no
        new_context["last_district"] = fir["district_id"]

        if any(w in text_lower for w in ["accused", "आरोपी", "आरोपी", "ಆರೋಪಿ", "who did", "suspect"]):
            names = ", ".join(fir["accused"])
            details = "; ".join(f"{a} (Risk: {ACCUSED_PROFILES[a]['risk_level']})" for a in fir["accused"] if a in ACCUSED_PROFILES)
            answer = f"{'Follow-up resolved for' if is_followup else 'Accused identified in'} **{fir_no}**: {names}. {details}"
            evidence = [{"source": f"FIR {fir_no}", "detail": "accused[] field"}] + \
                       [{"source": f"Offender Profile: {a}", "detail": "risk_score / risk_level"} for a in fir["accused"] if a in ACCUSED_PROFILES]
            return _pack(answer, evidence, 96, fir, new_context)

        if any(w in text_lower for w in ["victim", "पीड़ित", "पीडित", "ಸಂತ್ರಸ್ತ"]):
            names = ", ".join(fir["victims"])
            answer = f"{'Follow-up resolved for' if is_followup else 'Victim(s) recorded in'} **{fir_no}**: {names}."
            evidence = [{"source": f"FIR {fir_no}", "detail": "victims[] field"}]
            return _pack(answer, evidence, 95, fir, new_context)

        if any(w in text_lower for w in ["status", "स्थिति", "स्थिती", "ಸ್ಥಿತಿ"]):
            answer = f"**{fir_no}** current status: **{fir['status']}**. {fir['description']}"
            evidence = [{"source": f"FIR {fir_no}", "detail": "status / description field"}]
            return _pack(answer, evidence, 97, fir, new_context)

        if any(w in text_lower for w in ["similar", "समान", "समान", "ಹೋಲುವ", "pattern"]):
            summary = get_case_summary(fir_no)
            if summary["similar_cases"]:
                lines = "<br>".join(f"• {s['fir_no']} ({s['district']}, {s['date']}) — match {s['score']}%" for s in summary["similar_cases"])
                answer = f"Cases with similar pattern to **{fir_no}**:<br>{lines}"
                evidence = [{"source": f"FIR {s['fir_no']}", "detail": "crime_type / MO / accused overlap"} for s in summary["similar_cases"]]
            else:
                answer = f"No strongly similar prior cases found for **{fir_no}** in CaseMaster."
                evidence = [{"source": f"FIR {fir_no}", "detail": "pattern comparison across all records"}]
            return _pack(answer, evidence, 82, fir, new_context)

        if any(w in text_lower for w in ["network", "associate", "gang", "नेटवर्क", "ಸಂಪರ್ಕ"]):
            assoc_lines = []
            for a in fir["accused"]:
                p = ACCUSED_PROFILES.get(a)
                if p and p["associates"]:
                    assoc_lines.append(f"{a} → {', '.join(p['associates'])}")
            answer = f"Network links for accused in **{fir_no}**:<br>" + ("<br>".join(assoc_lines) if assoc_lines else "No known associates on record.")
            evidence = [{"source": f"Offender Profile: {a}", "detail": "associates[] field"} for a in fir["accused"] if a in ACCUSED_PROFILES]
            return _pack(answer, evidence, 88, fir, new_context)

        # Default: full case brief
        answer = (f"**{fir_no}** — {fir['crime_type']} ({fir['ipc_section']}) in {fir['district_name']}, filed {fir['date']}. "
                  f"Status: {fir['status']}. Accused: {', '.join(fir['accused'])}. Victim(s): {', '.join(fir['victims'])}. "
                  f"MO: {fir['modus_operandi']}")
        evidence = [{"source": f"FIR {fir_no}", "detail": "full record"}]
        return _pack(answer, evidence, 94, fir, new_context)

    # ---- Intent: named accused / offender risk lookup ----
    person_matches = [n for n in names_found if n in ACCUSED_PROFILES]
    if person_matches:
        name = person_matches[0]
        p = ACCUSED_PROFILES[name]
        new_context["last_district"] = None
        answer = (f"**{name}** — Risk Score {p['risk_score']}/100 ({p['risk_level']}). Tags: {', '.join(p['behavioral_tags'])}. "
                  f"Prior cases: {len(p['priors'])} ({', '.join(p['priors'])}). Known associates: {', '.join(p['associates']) if p['associates'] else 'None on record'}. "
                  f"Assessment: {p['notes']}")
        evidence = [{"source": f"Offender Profile: {name}", "detail": "risk_score / behavioral_tags / priors"}]
        if name in ACCUSED_FINANCIAL_LINKS:
            evidence.append({"source": f"Financial Link Analysis: {name}", "detail": f"linked accounts {ACCUSED_FINANCIAL_LINKS[name]}"})
            answer += f" Financially linked to flagged account(s): {', '.join(ACCUSED_FINANCIAL_LINKS[name])}."
        return _pack(answer, evidence, 91, None, new_context)

    # ---- Intent: named victim lookup ----
    victim_matches = [n for n in names_found if n in VICTIM_PROFILES]
    if victim_matches:
        name = victim_matches[0]
        related_fir = next((f for f in FIR_RECORDS if name in f["victims"]), None)
        if related_fir:
            answer = f"**{name}** is recorded as victim in FIR **{related_fir['fir_no']}** ({related_fir['crime_type']}, {related_fir['district_name']}, {related_fir['date']}). Status: {related_fir['status']}."
            evidence = [{"source": f"FIR {related_fir['fir_no']}", "detail": "victims[] field"}]
            new_context["last_fir"] = related_fir["fir_no"]
            return _pack(answer, evidence, 90, related_fir, new_context)

    # ---- Intent: district crime pattern (original behaviour, upgraded) ----
    if district_name:
        district_firs = [f for f in FIR_RECORDS if f["district_id"] == district_key or DISTRICTS.get(district_key) == f["district_name"]]
        if not district_firs:
            district_firs = [f for f in FIR_RECORDS if f["district_name"] == district_name]
        new_context["last_district"] = district_firs[0]["district_id"] if district_firs else district_key

        if district_firs:
            crime_counts = {}
            for f in district_firs:
                crime_counts[f["crime_type"]] = crime_counts.get(f["crime_type"], 0) + 1
            top_crime = max(crime_counts, key=crime_counts.get)
            fir_list = "<br>".join(f"• {f['fir_no']} — {f['crime_type']} ({f['status']})" for f in district_firs[:5])
            answer = (f"Mainframe parsing CaseMaster for **{district_name}**. Dominant pattern: **{top_crime}** "
                      f"({crime_counts[top_crime]} of {len(district_firs)} logged cases). Recent records:<br>{fir_list}")
            evidence = [{"source": f"FIR {f['fir_no']}", "detail": "crime_type / district_id"} for f in district_firs[:5]]
            rep = district_firs[0]
            return _pack(answer, evidence, 85, rep, new_context)

    return {
        "text": L["no_match"], "evidence": [], "confidence": 0,
        "district_id": session_context.get("last_district"), "district_name": None,
        "lat": None, "lng": None, "active_cases": None, "new_context": new_context,
    }


def _pack(answer, evidence, confidence, fir, new_context):
    geo = DISTRICT_GEO.get(fir["district_id"]) if fir else None
    return {
        "text": answer,
        "evidence": evidence,
        "confidence": confidence,
        "district_id": fir["district_id"] if fir else None,
        "district_name": fir["district_name"] if fir else None,
        "lat": geo["latitude"] if geo else None,
        "lng": geo["longitude"] if geo else None,
        "active_cases": geo["active_cases"] if geo else None,
        "fir_no": fir["fir_no"] if fir else None,
        "new_context": new_context,
    }
