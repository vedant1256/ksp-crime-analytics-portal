# crime_data.py
# Central synthetic "CaseMaster" intelligence dataset for the KSP Conversational AI prototype.
# Every module (chatbot NLU, network graph, offender profiling, decision support,
# forecasting) reads from this single source so records cross-reference each other
# exactly like a real investigation database would.

import random
from datetime import datetime, timedelta

random.seed(7)

# ---------------------------------------------------------------------------
# 1. FIR (First Information Report) RECORDS
# ---------------------------------------------------------------------------
FIR_RECORDS = [
    {
        "fir_no": "104430006202600001",
        "district_id": "dharwad",
        "district_name": "Dharwad (Hubli)",
        "police_station": "Hubli Rural PS",
        "date": "2026-01-14",
        "crime_type": "Motor Vehicle Theft",
        "ipc_section": "IPC 379",
        "status": "Under Investigation",
        "modus_operandi": "Duplicate key fabrication, targets unattended two-wheelers near bus stands",
        "accused": ["Ravi Naik", "Suresh Patil"],
        "victims": ["Ganesh Kulkarni"],
        "description": "Complainant's motorcycle (KA-25-AB-4432) stolen from outside Hubli bus stand between 21:00-23:00 hrs.",
    },
    {
        "fir_no": "104430006202600014",
        "district_id": "dharwad",
        "district_name": "Dharwad (Hubli)",
        "police_station": "Dharwad Town PS",
        "date": "2026-02-02",
        "crime_type": "Motor Vehicle Theft",
        "ipc_section": "IPC 379",
        "status": "Charge Sheet Filed",
        "modus_operandi": "Duplicate key fabrication, targets unattended two-wheelers near bus stands",
        "accused": ["Ravi Naik"],
        "victims": ["Ayesha Sultana"],
        "description": "Scooter stolen from residential parking; recovered stripped parts traced to Ravi Naik's associate garage.",
    },
    {
        "fir_no": "104920008202600007",
        "district_id": "belgaum",
        "district_name": "Belgaum Division",
        "police_station": "Belgaum City PS",
        "date": "2026-01-22",
        "crime_type": "Chain Snatching",
        "ipc_section": "IPC 392",
        "status": "Under Investigation",
        "modus_operandi": "Two-wheeler-borne duo, targets elderly women near temples/markets during morning hours",
        "accused": ["Iqbal Sheikh", "Ravi Naik"],
        "victims": ["Lakshmi Devi"],
        "description": "Gold chain (approx. 22g) snatched from victim near Belgaum market by two riders on a black Pulsar.",
    },
    {
        "fir_no": "104920008202600019",
        "district_id": "belgaum",
        "district_name": "Belgaum Division",
        "police_station": "Belgaum City PS",
        "date": "2026-03-05",
        "crime_type": "Chain Snatching",
        "ipc_section": "IPC 392",
        "status": "Under Investigation",
        "modus_operandi": "Two-wheeler-borne duo, targets elderly women near temples/markets during morning hours",
        "accused": ["Iqbal Sheikh"],
        "victims": ["Saraswati Bai"],
        "description": "Similar MO to FIR 104920008202600007; CCTV shows same black Pulsar, partial plate KA-22.",
    },
    {
        "fir_no": "105870012202600031",
        "district_id": "mysore",
        "district_name": "Mysore Division",
        "police_station": "Chamundi Hills PS",
        "date": "2026-02-18",
        "crime_type": "Chain Snatching",
        "ipc_section": "IPC 392",
        "status": "Under Investigation",
        "modus_operandi": "Pedestrian approach near tourist sites, distraction technique",
        "accused": ["Manjunath Gowda"],
        "victims": ["Radha Krishna"],
        "description": "Tourist's chain snatched near Chamundi Hills viewpoint during peak footfall hours.",
    },
    {
        "fir_no": "105870012202600042",
        "district_id": "mysore",
        "district_name": "Mysore Division",
        "police_station": "Mysore East PS",
        "date": "2026-03-11",
        "crime_type": "Motor Vehicle Theft",
        "ipc_section": "IPC 379",
        "status": "Under Investigation",
        "modus_operandi": "Duplicate key fabrication, targets unattended two-wheelers near bus stands",
        "accused": ["Manjunath Gowda", "Suresh Patil"],
        "victims": ["Faisal Ahmed"],
        "description": "Bike theft outside Mysore bus stand; suspects match sketch from Dharwad cases, cross-district link suspected.",
    },
    {
        "fir_no": "106540019202600003",
        "district_id": "bangalore",
        "district_name": "Bangalore Urban",
        "police_station": "Whitefield PS",
        "date": "2026-01-30",
        "crime_type": "Cyber Crime",
        "ipc_section": "IT Act 66C/66D",
        "status": "Under Investigation",
        "modus_operandi": "UPI/OTP phishing calls impersonating bank officials, mule account cash-out",
        "accused": ["Vikram Shetty", "Prakash Rao"],
        "victims": ["Deepa Nair"],
        "description": "Victim lost ₹4,50,000 via fraudulent UPI transaction after phishing call; funds traced to mule account ACC-1092.",
    },
    {
        "fir_no": "106540019202600021",
        "district_id": "bangalore",
        "district_name": "Bangalore Urban",
        "police_station": "Electronic City PS",
        "date": "2026-02-27",
        "crime_type": "Cyber Crime",
        "ipc_section": "IT Act 66C/66D",
        "status": "Under Investigation",
        "modus_operandi": "UPI/OTP phishing calls impersonating bank officials, mule account cash-out",
        "accused": ["Prakash Rao"],
        "victims": ["Ramesh Iyer"],
        "description": "Second phishing complaint this quarter matching same call-script and mule network as FIR 106540019202600003.",
    },
    {
        "fir_no": "106540019202600037",
        "district_id": "bangalore",
        "district_name": "Bangalore Urban",
        "police_station": "Koramangala PS",
        "date": "2026-03-19",
        "crime_type": "Burglary",
        "ipc_section": "IPC 457/380",
        "status": "Under Investigation",
        "modus_operandi": "Night-time forced entry, targets vacant apartments during long weekends",
        "accused": ["Vikram Shetty"],
        "victims": ["Ananya Rao"],
        "description": "Apartment burgled while owners were traveling; jewellery and electronics worth ₹3,10,000 stolen.",
    },
    {
        "fir_no": "104430006202600028",
        "district_id": "dharwad",
        "district_name": "Dharwad (Hubli)",
        "police_station": "Hubli Rural PS",
        "date": "2026-03-24",
        "crime_type": "Assault",
        "ipc_section": "IPC 324",
        "status": "Closed",
        "modus_operandi": "Altercation escalating from personal dispute",
        "accused": ["Suresh Patil"],
        "victims": ["Ganesh Kulkarni"],
        "description": "Dispute between neighbours over parking escalated to physical assault; case closed after compounding.",
    },
]

FIR_INDEX = {f["fir_no"]: f for f in FIR_RECORDS}

# District geo + active-case counters used for map sync (heatmap / chatbot sidebar)
DISTRICT_GEO = {
    "dharwad": {"district_name": "Dharwad (Hubli)", "latitude": 15.4589, "longitude": 75.0078, "active_cases": 42},
    "belgaum": {"district_name": "Belgaum Division", "latitude": 15.8497, "longitude": 74.4977, "active_cases": 29},
    "mysore": {"district_name": "Mysore Division", "latitude": 12.2958, "longitude": 76.6394, "active_cases": 54},
    "bangalore": {"district_name": "Bangalore Urban", "latitude": 12.9716, "longitude": 77.5946, "active_cases": 87},
}

# ---------------------------------------------------------------------------
# 2. ACCUSED / OFFENDER PROFILES  (Criminology-based behavioral profiling)
# ---------------------------------------------------------------------------
ACCUSED_PROFILES = {
    "Ravi Naik": {
        "age": 27, "gender": "Male", "district_base": "Dharwad (Hubli)",
        "aliases": ["Ravi Bhai"],
        "priors": ["104430006202600001", "104430006202600014", "104920008202600007"],
        "associates": ["Suresh Patil", "Iqbal Sheikh"],
        "behavioral_tags": ["Repeat Offender", "Organized MO", "Property Crime Specialist"],
        "risk_score": 87,
        "risk_level": "High",
        "notes": "Consistent MO across two districts (vehicle theft + chain snatching); suspected link-man between Dharwad and Belgaum crews.",
    },
    "Suresh Patil": {
        "age": 31, "gender": "Male", "district_base": "Dharwad (Hubli)",
        "aliases": [],
        "priors": ["104430006202600001", "105870012202600042", "104430006202600028"],
        "associates": ["Ravi Naik", "Manjunath Gowda"],
        "behavioral_tags": ["Repeat Offender", "Cross-District Mobility", "Escalating Violence Risk"],
        "risk_score": 81,
        "risk_level": "High",
        "notes": "Started with property crime, escalated to assault; cross-district travel between Dharwad and Mysore flagged.",
    },
    "Iqbal Sheikh": {
        "age": 24, "gender": "Male", "district_base": "Belgaum Division",
        "aliases": ["Bunty"],
        "priors": ["104920008202600007", "104920008202600019"],
        "associates": ["Ravi Naik"],
        "behavioral_tags": ["Habitual Offender", "Elderly-Targeting Pattern"],
        "risk_score": 74,
        "risk_level": "Medium-High",
        "notes": "Two chain-snatching FIRs in 6 weeks with identical vehicle description; likely still active.",
    },
    "Manjunath Gowda": {
        "age": 29, "gender": "Male", "district_base": "Mysore Division",
        "aliases": [],
        "priors": ["105870012202600031", "105870012202600042"],
        "associates": ["Suresh Patil"],
        "behavioral_tags": ["Repeat Offender", "Tourist-Site Targeting"],
        "risk_score": 68,
        "risk_level": "Medium",
        "notes": "Shift from opportunistic chain snatching to planned vehicle theft with an outside associate (Suresh Patil).",
    },
    "Vikram Shetty": {
        "age": 33, "gender": "Male", "district_base": "Bangalore Urban",
        "aliases": ["Vicky"],
        "priors": ["106540019202600003", "106540019202600037"],
        "associates": ["Prakash Rao"],
        "behavioral_tags": ["Financial Crime", "Escalation to Burglary", "Tech-Enabled"],
        "risk_score": 90,
        "risk_level": "Critical",
        "notes": "Cyber fraud ring leader; recently diversified into physical burglary, indicates organizational scaling.",
    },
    "Prakash Rao": {
        "age": 26, "gender": "Male", "district_base": "Bangalore Urban",
        "aliases": [],
        "priors": ["106540019202600003", "106540019202600021"],
        "associates": ["Vikram Shetty"],
        "behavioral_tags": ["Financial Crime", "Call-Script Operator"],
        "risk_score": 83,
        "risk_level": "High",
        "notes": "Operates phishing call scripts; funds routed through mule account ACC-1092 (see Financial Link Analysis).",
    },
}

# Accused -> financial entity linkage (bridges Financial Crime module with Network module)
ACCUSED_FINANCIAL_LINKS = {
    "Prakash Rao": ["ACC-1092"],
    "Vikram Shetty": ["ACC-4029"],
}

# ---------------------------------------------------------------------------
# 3. VICTIM RECORDS
# ---------------------------------------------------------------------------
VICTIM_PROFILES = {
    "Ganesh Kulkarni": {"age": 45, "gender": "Male", "district": "Dharwad (Hubli)"},
    "Ayesha Sultana": {"age": 38, "gender": "Female", "district": "Dharwad (Hubli)"},
    "Lakshmi Devi": {"age": 61, "gender": "Female", "district": "Belgaum Division"},
    "Saraswati Bai": {"age": 58, "gender": "Female", "district": "Belgaum Division"},
    "Radha Krishna": {"age": 52, "gender": "Female", "district": "Mysore Division"},
    "Faisal Ahmed": {"age": 34, "gender": "Male", "district": "Mysore Division"},
    "Deepa Nair": {"age": 41, "gender": "Female", "district": "Bangalore Urban"},
    "Ramesh Iyer": {"age": 47, "gender": "Male", "district": "Bangalore Urban"},
    "Ananya Rao": {"age": 29, "gender": "Female", "district": "Bangalore Urban"},
}

# ---------------------------------------------------------------------------
# 4. CRIMINAL NETWORK GRAPH  (accused-accused, accused-financial entity edges)
# ---------------------------------------------------------------------------
def build_criminal_network():
    nodes = []
    edges = []
    seen_edges = set()

    for name, profile in ACCUSED_PROFILES.items():
        nodes.append({
            "id": name,
            "label": name,
            "group": "accused",
            "risk_level": profile["risk_level"],
            "risk_score": profile["risk_score"],
            "district": profile["district_base"],
        })
        for assoc in profile["associates"]:
            key = tuple(sorted([name, assoc]))
            if key not in seen_edges:
                seen_edges.add(key)
                # find a shared FIR for context if it exists
                shared = [f["fir_no"] for f in FIR_RECORDS if name in f["accused"] and assoc in f["accused"]]
                edges.append({
                    "from": name, "to": assoc,
                    "label": "Co-accused" if shared else "Known Associate",
                    "shared_case": shared[0] if shared else None,
                })

    for name, accounts in ACCUSED_FINANCIAL_LINKS.items():
        for acc in accounts:
            nodes.append({"id": acc, "label": acc, "group": "financial", "risk_level": "High", "risk_score": None, "district": None})
            edges.append({"from": name, "to": acc, "label": "Controls Account", "shared_case": None})

    return {"nodes": nodes, "edges": edges}

# ---------------------------------------------------------------------------
# 5. INVESTIGATOR DECISION SUPPORT — case summaries, similar cases, leads
# ---------------------------------------------------------------------------
def get_case_summary(fir_no):
    fir = FIR_INDEX.get(fir_no)
    if not fir:
        return None

    similar = []
    for other in FIR_RECORDS:
        if other["fir_no"] == fir_no:
            continue
        score = 0
        if other["crime_type"] == fir["crime_type"]:
            score += 50
        if other["district_id"] == fir["district_id"]:
            score += 20
        if other["modus_operandi"] == fir["modus_operandi"]:
            score += 30
        common_accused = set(other["accused"]) & set(fir["accused"])
        if common_accused:
            score += 40
        if score >= 40:
            similar.append({"fir_no": other["fir_no"], "score": min(score, 99), "status": other["status"],
                             "district": other["district_name"], "date": other["date"], "common_accused": list(common_accused)})
    similar.sort(key=lambda x: -x["score"])

    leads = []
    for acc in fir["accused"]:
        p = ACCUSED_PROFILES.get(acc)
        if p and p["risk_level"] in ("High", "Critical", "Medium-High"):
            leads.append(f"Prioritize surveillance on {acc} (Risk: {p['risk_level']}, Score {p['risk_score']}/100) — {p['notes']}")
        for a2 in (p["associates"] if p else []):
            if a2 not in fir["accused"]:
                leads.append(f"Cross-check known associate {a2} of {acc} for possible involvement or corroborating leads.")
    if not leads:
        leads.append("No prior network intelligence available on named accused — recommend field verification and CCTV canvas.")

    timeline = [
        {"stage": "FIR Registered", "date": fir["date"], "detail": f"{fir['crime_type']} reported at {fir['police_station']}."},
        {"stage": "Investigation Assigned", "date": fir["date"], "detail": "Case allocated to local investigating officer."},
    ]
    if fir["status"] in ("Charge Sheet Filed", "Closed"):
        timeline.append({"stage": "Charge Sheet Filed" if fir["status"] == "Charge Sheet Filed" else "Case Closed",
                          "date": fir["date"], "detail": "Evidence compiled; forwarded for judicial process." if fir["status"] == "Charge Sheet Filed" else "Case resolved/compounded."})
    else:
        timeline.append({"stage": "Under Investigation", "date": "Ongoing", "detail": "Awaiting forensic/CCTV corroboration."})

    return {"fir": fir, "similar_cases": similar[:5], "leads": leads[:6], "timeline": timeline}


def get_all_case_summaries():
    return [get_case_summary(f["fir_no"]) for f in FIR_RECORDS]

# ---------------------------------------------------------------------------
# 6. CRIME FORECASTING & EARLY WARNING
# ---------------------------------------------------------------------------
def get_forecast_data():
    months = ["Oct", "Nov", "Dec", "Jan", "Feb", "Mar"]
    base_trends = {
        "Motor Vehicle Theft": [28, 31, 35, 38, 40, 45],
        "Chain Snatching": [18, 20, 19, 24, 27, 31],
        "Cyber Crime": [12, 15, 21, 26, 33, 41],
        "Burglary": [9, 11, 10, 13, 14, 17],
        "Assault": [14, 13, 15, 14, 16, 15],
    }

    forecast_next = {}
    for crime, series in base_trends.items():
        # simple linear trend projection for next month
        delta = (series[-1] - series[0]) / (len(series) - 1)
        forecast_next[crime] = round(series[-1] + delta)

    alerts = [
        {
            "level": "CRITICAL",
            "title": "Cyber Fraud Ring Escalation — Bangalore Urban",
            "detail": "UPI phishing complaints up 71% quarter-on-quarter; same mule account (ACC-1092) linked to 2 FIRs. Recommend coordinated cyber-cell + financial-crime operation.",
        },
        {
            "level": "HIGH",
            "title": "Cross-District Vehicle Theft Corridor — Dharwad ↔ Mysore",
            "detail": "Shared accused (Suresh Patil) active in both districts within 3 weeks. Recommend inter-district task force and highway checkpoint alerts.",
        },
        {
            "level": "MEDIUM",
            "title": "Repeat Chain-Snatching MO — Belgaum Division",
            "detail": "Identical vehicle description across 2 FIRs in 6 weeks (Iqbal Sheikh). Recommend targeted patrol near temple/market corridors during 07:00-10:00 hrs.",
        },
    ]

    predicted_hotspots = [
        {"district": "Bangalore Urban", "crime_type": "Cyber Crime", "confidence": 88, "trend": "+24%"},
        {"district": "Dharwad (Hubli)", "crime_type": "Motor Vehicle Theft", "confidence": 76, "trend": "+13%"},
        {"district": "Belgaum Division", "crime_type": "Chain Snatching", "confidence": 71, "trend": "+15%"},
    ]

    return {
        "months": months,
        "trends": base_trends,
        "forecast_next_month": forecast_next,
        "alerts": alerts,
        "predicted_hotspots": predicted_hotspots,
    }

# ---------------------------------------------------------------------------
# 7. OFFENDER PROFILING LIST (for the profiling dashboard table)
# ---------------------------------------------------------------------------
def get_offender_profiles():
    profiles = []
    for name, p in ACCUSED_PROFILES.items():
        profiles.append({
            "name": name,
            "aliases": p["aliases"],
            "age": p["age"],
            "gender": p["gender"],
            "district_base": p["district_base"],
            "prior_case_count": len(p["priors"]),
            "priors": p["priors"],
            "associates": p["associates"],
            "behavioral_tags": p["behavioral_tags"],
            "risk_score": p["risk_score"],
            "risk_level": p["risk_level"],
            "notes": p["notes"],
        })
    profiles.sort(key=lambda x: -x["risk_score"])
    return profiles
