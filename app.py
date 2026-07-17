from flask import Flask, render_template, request, redirect, url_for, session, flash, make_response, jsonify
from flask_sqlalchemy import SQLAlchemy
from functools import wraps
from datetime import datetime
# Import data modules
from sociological_data import get_sociological_insights
from financial_data import get_financial_link_analysis
from crime_data import (
    FIR_RECORDS, FIR_INDEX, ACCUSED_PROFILES, VICTIM_PROFILES, DISTRICT_GEO,
    build_criminal_network, get_case_summary, get_all_case_summaries,
    get_forecast_data, get_offender_profiles,
)
from nlu_engine import process_query

app = Flask(__name__)
app.secret_key = 'ksp_core_mainframe_crypto_signature_token_2026'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ksp_portal.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

ROLES = ["Investigator", "Analyst", "Supervisor", "Policymaker"]  # self-registerable roles
ALL_ROLES = ROLES + ["Admin"]  # Admin is provisioned only, not self-registered

# Routes each role is permitted to see in the nav / access directly.
# Investigator: operational modules. Analyst: + pattern/forecast/network intelligence.
# Supervisor: + offender profiling & decision support oversight. Policymaker: full suite incl. governance/audit.
# Admin: everything + system administration (officer accounts, provisioning).
ROLE_ACCESS = {
    "Investigator": ["chatbot", "heatmap", "analytics", "network", "decision_support"],
    "Analyst": ["chatbot", "heatmap", "analytics", "graph", "socio", "network", "forecasting", "offender_profiling", "decision_support"],
    "Supervisor": ["chatbot", "heatmap", "analytics", "graph", "socio", "financial", "network", "forecasting", "offender_profiling", "decision_support", "audit"],
    "Policymaker": ["chatbot", "heatmap", "analytics", "graph", "socio", "financial", "network", "forecasting", "offender_profiling", "decision_support", "audit"],
    "Admin": ["chatbot", "heatmap", "analytics", "graph", "socio", "financial", "network", "forecasting", "offender_profiling", "decision_support", "audit", "admin_panel"],
}

# NATIVE TRANSLATION DICTIONARY FOR PORTAL UI
TRANSLATIONS = {
    'en': {
        'title': 'KARNATAKA STATE POLICE',
        'subtitle': 'CRIME ANALYTICS & INTELLIGENCE PORTAL',
        'nav_overview': '0. Command Overview',
        'nav_chat': '1. AI Chatbot Node',
        'nav_heat': '2. Spatial Heatmap',
        'nav_analytics': '3. Analytics Board',
        'nav_graph': '4. Graphical Analysis',
        'nav_socio': '5. Sociological Insights',
        'nav_network': '6. Criminal Network Analysis',
        'nav_financial': '7. Financial Link Analysis',
        'nav_forecast': '8. Crime Forecasting & Alerts',
        'nav_offender': '9. Offender Profiling',
        'nav_decision': '10. Investigator Decision Support',
        'nav_audit': '11. Governance & Audit Log',
        'nav_admin': '12. System Administration',
        'status': 'TERMINAL ACTIVE',
        'clearance': 'CLEARANCE: LEVEL-3 CONFIDENTIAL',
        'inspector': 'Inspector',
        'back_btn': 'RETURN TO CHATBOT INTERSECTION NODE'
    },
    'hi': {
        'title': 'कर्नाटक राज्य पुलिस',
        'subtitle': 'अपराध विश्लेषण और खुफिया पोर्टल',
        'nav_overview': '0. कमांड ओवरव्यू',
        'nav_chat': '1. एआई चैटबॉट नोड',
        'nav_heat': '2. स्थानिक हीटमैप',
        'nav_analytics': '3. एनालिटिक्स बोर्ड',
        'nav_graph': '4. ग्राफिक विश्लेषण',
        'nav_socio': '5. समाजशास्त्रीय अंतर्दृष्टि',
        'nav_network': '6. आपराधिक नेटवर्क विश्लेषण',
        'nav_financial': '7. वित्तीय लेनदेन विश्लेषण',
        'nav_forecast': '8. अपराध पूर्वानुमान और अलर्ट',
        'nav_offender': '9. अपराधी प्रोफाइलिंग',
        'nav_decision': '10. निर्णय सहायता',
        'nav_audit': '11. गवर्नेंस और ऑडिट लॉग',
        'nav_admin': '12. सिस्टम प्रशासन',
        'status': 'टर्मिनल सक्रिय',
        'clearance': 'अनुमति: स्तर-3 गोपनीय',
        'inspector': 'निरीक्षक',
        'back_btn': 'चैटबॉट नोड पर वापस जाएं'
    },
    'mr': {
        'title': 'कर्नाटक राज्य पोलीस',
        'subtitle': 'गुन्हे विश्लेषण आणि बुद्धिमत्ता पोर्टल',
        'nav_overview': '0. कमांड ओव्हरव्ह्यू',
        'nav_chat': '1. एआय चॅटबॉट नोड',
        'nav_heat': '2. अवकाशीय हीटमॅप',
        'nav_analytics': '3. अॅनालिटिक्स बोर्ड',
        'nav_graph': '4. आलेखी विश्लेषण',
        'nav_socio': '5. समाजशास्त्रविषयक माहिती',
        'nav_network': '6. गुन्हेगारी नेटवर्क विश्लेषण',
        'nav_financial': '7. आर्थिक व्यवहार विश्लेषण',
        'nav_forecast': '8. गुन्हे अंदाज व सतर्कता',
        'nav_offender': '9. गुन्हेगार प्रोफाइलिंग',
        'nav_decision': '10. निर्णय सहाय्य',
        'nav_audit': '11. प्रशासन व ऑडिट नोंद',
        'nav_admin': '12. प्रणाली प्रशासन',
        'status': 'टर्मिनल सक्रिय',
        'clearance': 'परवानगी: स्तर-३ गोपनीय',
        'inspector': 'निरीक्षक',
        'back_btn': 'चॅटबॉट नोडवर परत जा'
    },
    'kn': {
        'title': 'ಕರ್ನಾಟಕ ರಾಜ್ಯ ಪೊಲೀಸ್',
        'subtitle': 'ಅಪರಾಧ ವಿಶ್ಲೇಷಣೆ ಮತ್ತು ಗುಪ್ತಚರ ಪೋರ್ಟಲ್',
        'nav_overview': '0. ಕಮಾಂಡ್ ಓವರ್‌ವ್ಯೂ',
        'nav_chat': '1. ಎಐ ಚಾಟ್‌ಬಾಟ್ ನೋಡ್',
        'nav_heat': '2. ಪ್ರಾದೇಶಿಕ ಹೀಟ್‌ಮ್ಯಾಪ್',
        'nav_analytics': '3. ವಿಶ್ಲೇಷಣೆ ಬೋರ್ಡ್',
        'nav_graph': '4. ಗ್ರಾಫಿಕಲ್ ವಿಶ್ಲೇಷಣೆ',
        'nav_socio': '5. ಸಮಾಜಶಾಸ್ತ್ರೀಯ ಒಳನೋಟಗಳು',
        'nav_network': '6. ಅಪರಾಧ ಜಾಲ ವಿಶ್ಲೇಷಣೆ',
        'nav_financial': '7. ಹಣಕಾಸು ಅಪರಾಧ ವಿಶ್ಲೇಷಣೆ',
        'nav_forecast': '8. ಅಪರಾಧ ಮುನ್ಸೂಚನೆ ಮತ್ತು ಎಚ್ಚರಿಕೆ',
        'nav_offender': '9. ಅಪರಾಧಿ ಪ್ರೊಫೈಲಿಂಗ್',
        'nav_decision': '10. ನಿರ್ಧಾರ ಬೆಂಬಲ',
        'nav_audit': '11. ಆಡಳಿತ ಮತ್ತು ಆಡಿಟ್ ಲಾಗ್',
        'nav_admin': '12. ಸಿಸ್ಟಂ ನಿರ್ವಹಣೆ',
        'status': 'ಟರ್ಮಿನಲ್ ಸಕ್ರಿಯವಾಗಿದೆ',
        'clearance': 'ಅನುಮತಿ: ಹಂತ-3 ರಹಸ್ಯ',
        'inspector': 'ಇನ್‌ಸ್ಪೆಕ್ಟರ್',
        'back_btn': 'ಚಾಟ್‌ಬಾಟ್ ನೋಡ್‌ಗೆ ಹಿಂತಿರುಗಿ'
    }
}

# Legacy district-level dataset retained for heatmap / analytics / graphical-analysis pages
KSP_TRAINING_DATASET = [
    {"map_indicator": {"district_id": k, **v}} for k, v in DISTRICT_GEO.items()
]


class Investigator(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    badge_number = db.Column(db.String(50), unique=True, nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    rank = db.Column(db.String(50), nullable=False)
    role = db.Column(db.String(30), nullable=False, default='Investigator')
    clearance = db.Column(db.String(50), nullable=False, default='LEVEL-2 OPERATIONAL')
    password = db.Column(db.String(100), nullable=False)


class AuditLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.String(40), nullable=False)
    badge_number = db.Column(db.String(50), nullable=False)
    user_name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(30), nullable=False)
    action = db.Column(db.String(255), nullable=False)
    detail = db.Column(db.String(500), nullable=True)


class PriorityCase(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fir_no = db.Column(db.String(30), unique=True, nullable=False)
    flagged_by = db.Column(db.String(100), nullable=False)
    flagged_at = db.Column(db.String(40), nullable=False)


chat_store = []
chat_context = {}  # session-scoped conversational memory (last_fir / last_district)


def log_action(action, detail=""):
    try:
        entry = AuditLog(
            timestamp=datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"),
            badge_number=session.get('badge_number', 'UNKNOWN'),
            user_name=session.get('user_name', 'Unknown'),
            role=session.get('role', 'Investigator'),
            action=action,
            detail=detail[:490],
        )
        db.session.add(entry)
        db.session.commit()
    except Exception:
        db.session.rollback()


def strict_clearance_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'badge_number' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def role_required(*allowed_keys):
    """Restrict a route to roles whose ROLE_ACCESS list contains any of allowed_keys."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'badge_number' not in session:
                return redirect(url_for('login'))
            role = session.get('role', 'Investigator')
            granted = ROLE_ACCESS.get(role, [])
            if not any(k in granted for k in allowed_keys):
                flash("ACCESS DENIED: Your clearance role does not permit this module.", "error")
                return redirect(url_for('chatbot_dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator


@app.context_processor
def inject_nav_globals():
    if 'badge_number' not in session:
        return {}
    try:
        forecast = get_forecast_data()
        return {
            "nav_alerts": forecast["alerts"],
            "nav_alert_count": len(forecast["alerts"]),
        }
    except Exception:
        return {"nav_alerts": [], "nav_alert_count": 0}


@app.route('/set_language/<lang>')
def set_language(lang):
    if lang in ['en', 'hi', 'mr', 'kn']:
        session['lang'] = lang
    return redirect(request.referrer or url_for('chatbot_dashboard'))


@app.route('/')
def index():
    if 'badge_number' in session:
        return redirect(url_for('command_overview'))
    return render_template('home.html')


@app.route('/logout')
def logout():
    if 'badge_number' in session:
        log_action("LOGOUT", f"Officer {session.get('user_name')} ended session.")
    session.clear()
    flash("You have been securely logged out.", "info")
    return redirect(url_for('index'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        badge_number = request.form.get('badge_number', '').strip().upper()
        password = request.form.get('password', '').strip()

        agent = Investigator.query.filter_by(badge_number=badge_number).first()
        if agent and agent.password == password:
            session['badge_number'] = agent.badge_number
            session['user_name'] = agent.full_name
            session['rank'] = agent.rank
            session['role'] = agent.role
            session['role_access'] = ROLE_ACCESS.get(agent.role, [])
            session['clearance'] = agent.clearance
            session['lang'] = session.get('lang', 'en')
            chat_context[agent.badge_number] = {}
            log_action("LOGIN", f"Officer {agent.full_name} ({agent.role}) authenticated successfully.")
            flash(f"Welcome back, {agent.full_name}. Clearance verified: {agent.role}.", "success")
            return redirect(url_for('command_overview'))
        else:
            flash("Invalid Badge Number or Password!", "error")

    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        badge_number = request.form.get('badge_number', '').strip().upper()
        full_name = request.form.get('full_name', '').strip()
        rank = request.form.get('rank', 'Inspector').strip()
        role = request.form.get('role', 'Investigator').strip()
        password = request.form.get('password', '').strip()

        if role not in ROLES:
            role = 'Investigator'

        existing_agent = Investigator.query.filter_by(badge_number=badge_number).first()
        if existing_agent:
            flash("Officer Badge Number is already registered!", "error")
            return redirect(url_for('register'))

        clearance_map = {
            "Investigator": "LEVEL-2 OPERATIONAL",
            "Analyst": "LEVEL-3 CONFIDENTIAL",
            "Supervisor": "LEVEL-4 RESTRICTED",
            "Policymaker": "LEVEL-5 STRATEGIC",
        }

        new_agent = Investigator(
            badge_number=badge_number,
            full_name=full_name,
            rank=rank,
            role=role,
            clearance=clearance_map.get(role, 'LEVEL-2 OPERATIONAL'),
            password=password
        )

        db.session.add(new_agent)
        db.session.commit()

        flash("Registration successful! Please login.", "success")
        return redirect(url_for('login'))

    return render_template('register.html', roles=ROLES)


@app.route('/dashboard/heatmap')
@strict_clearance_required
def spatial_heatmap():
    lang = session.get('lang', 'en')
    heatmap_data = [item["map_indicator"] for item in KSP_TRAINING_DATASET]
    log_action("VIEW", "Opened Spatial Heatmap module")
    return render_template('heatmap.html', heatmap_raw=heatmap_data, t=TRANSLATIONS[lang])


@app.route('/dashboard/analytics')
@strict_clearance_required
def analytics_board():
    lang = session.get('lang', 'en')
    analytics_data = [{
        "district": item["map_indicator"]["district_name"],
        "cases": item["map_indicator"]["active_cases"],
        "lat": item["map_indicator"]["latitude"],
        "lng": item["map_indicator"]["longitude"]
    } for item in KSP_TRAINING_DATASET]
    log_action("VIEW", "Opened Analytics Board module")
    return render_template('analytics.html', analytics_raw=analytics_data, t=TRANSLATIONS[lang])


@app.route('/dashboard/graphical-analysis')
@role_required("graph")
def graphical_analysis():
    lang = session.get('lang', 'en')
    labels = [item["map_indicator"]["district_name"] for item in KSP_TRAINING_DATASET]
    values = [item["map_indicator"]["active_cases"] for item in KSP_TRAINING_DATASET]
    log_action("VIEW", "Opened Graphical Analysis module")
    return render_template('graphical_analysis.html', labels_raw=labels, values_raw=values, t=TRANSLATIONS[lang])


@app.route('/dashboard/chatbot')
@strict_clearance_required
def chatbot_dashboard():
    lang = session.get('lang', 'en')
    active_cases_heatmap = [{
        "name": item["map_indicator"]["district_name"],
        "id": item["map_indicator"]["district_id"],
        "count": item["map_indicator"]["active_cases"]
    } for item in KSP_TRAINING_DATASET]

    return render_template('chatbot.html', chat_history=chat_store, active_district_id="mysore",
                            heatmap_data=active_cases_heatmap, t=TRANSLATIONS[lang])


# 5. Sociological Insights Route
@app.route('/dashboard/sociological-insights')
@role_required("socio")
def sociological_insights():
    lang = session.get('lang', 'en')
    insights_data = get_sociological_insights()
    log_action("VIEW", "Opened Sociological Insights module")
    return render_template('sociological_insights.html', data=insights_data, t=TRANSLATIONS[lang])


# 6. Criminal Network & Relationship Analysis Route
@app.route('/dashboard/network')
@role_required("network")
def network_analysis():
    lang = session.get('lang', 'en')
    graph = build_criminal_network()
    log_action("VIEW", "Opened Criminal Network Analysis module")
    return render_template('network.html', graph=graph, t=TRANSLATIONS[lang])


# 7. Financial Crime & Transaction Link Analysis Route
@app.route('/dashboard/financial-analysis')
@role_required("financial")
def financial_analysis():
    lang = session.get('lang', 'en')
    financial_data = get_financial_link_analysis()
    log_action("VIEW", "Opened Financial Link Analysis module")
    return render_template('financial_analysis.html', data=financial_data, t=TRANSLATIONS[lang])


# 8. Crime Forecasting & Early Warning Route
@app.route('/dashboard/forecasting')
@role_required("forecasting")
def crime_forecasting():
    lang = session.get('lang', 'en')
    forecast = get_forecast_data()
    log_action("VIEW", "Opened Crime Forecasting & Early Warning module")
    return render_template('forecasting.html', data=forecast, t=TRANSLATIONS[lang])


# 9. Criminology-Based Offender Profiling Route
@app.route('/dashboard/offender-profiling')
@role_required("offender_profiling")
def offender_profiling():
    lang = session.get('lang', 'en')
    profiles = get_offender_profiles()
    log_action("VIEW", "Opened Offender Profiling module")
    return render_template('offender_profiling.html', profiles=profiles, t=TRANSLATIONS[lang])


# 10. Investigator Decision Support Route
@app.route('/dashboard/decision-support')
@role_required("decision_support")
def decision_support():
    lang = session.get('lang', 'en')
    fir_no = request.args.get('fir')
    all_summaries = get_all_case_summaries()
    active_summary = get_case_summary(fir_no) if fir_no else None
    if not active_summary:
        active_summary = all_summaries[0]
    priority_firs = {p.fir_no for p in PriorityCase.query.all()}
    log_action("VIEW", f"Opened Decision Support for FIR {active_summary['fir']['fir_no'] if active_summary else 'N/A'}")
    return render_template('decision_support.html', summaries=all_summaries, active=active_summary,
                            priority_firs=priority_firs, t=TRANSLATIONS[lang])


@app.route('/toggle_priority/<fir_no>', methods=['POST'])
@role_required("decision_support")
def toggle_priority(fir_no):
    existing = PriorityCase.query.filter_by(fir_no=fir_no).first()
    if existing:
        db.session.delete(existing)
        log_action("PRIORITY_UNFLAG", f"Removed priority flag from {fir_no}")
        flash(f"{fir_no} removed from priority cases.", "success")
    else:
        db.session.add(PriorityCase(
            fir_no=fir_no,
            flagged_by=session.get('user_name', 'Unknown'),
            flagged_at=datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"),
        ))
        log_action("PRIORITY_FLAG", f"Flagged {fir_no} as priority case")
        flash(f"{fir_no} flagged as a priority case.", "success")
    db.session.commit()
    return redirect(request.referrer or url_for('decision_support'))


# Command Overview — mission-control dashboard summarizing every module at a glance
@app.route('/dashboard/overview')
@strict_clearance_required
def command_overview():
    lang = session.get('lang', 'en')
    forecast = get_forecast_data()
    profiles = get_offender_profiles()
    priority_cases = PriorityCase.query.all()
    priority_fir_details = [FIR_INDEX[p.fir_no] for p in priority_cases if p.fir_no in FIR_INDEX]
    recent_logs = AuditLog.query.order_by(AuditLog.id.desc()).limit(8).all()
    access = session.get('role_access', [])

    kpis = {
        "total_firs": len(FIR_RECORDS),
        "open_cases": len([f for f in FIR_RECORDS if f["status"] == "Under Investigation"]),
        "high_risk_offenders": len([p for p in profiles if p["risk_level"] in ("Critical", "High")]),
        "active_alerts": len(forecast["alerts"]),
        "priority_cases": len(priority_cases),
        "districts_tracked": len(DISTRICT_GEO),
    }
    log_action("VIEW", "Opened Command Overview")
    return render_template('overview.html', kpis=kpis, alerts=forecast["alerts"][:3],
                            hotspots=forecast["predicted_hotspots"], top_offenders=profiles[:4],
                            priority_cases=priority_fir_details, recent_logs=recent_logs,
                            access=access, t=TRANSLATIONS[lang])


# Global Spotlight Search API — searches FIRs, accused, victims, districts in one shot
@app.route('/api/search')
@strict_clearance_required
def api_search():
    q = request.args.get('q', '').strip().lower()
    results = []
    if len(q) >= 2:
        for f in FIR_RECORDS:
            haystack = f["fir_no"] + " " + f["crime_type"] + " " + f["district_name"] + " " + " ".join(f["accused"]) + " " + " ".join(f["victims"])
            if q in haystack.lower():
                results.append({"type": "FIR", "label": f"{f['fir_no']} — {f['crime_type']}", "sub": f["district_name"],
                                 "url": url_for('decision_support') + f"?fir={f['fir_no']}"})
        for name, p in ACCUSED_PROFILES.items():
            if q in name.lower():
                results.append({"type": "Accused", "label": name, "sub": f"Risk {p['risk_score']}/100 ({p['risk_level']})",
                                 "url": url_for('offender_profiling') + f"#{name.replace(' ', '-')}"})
        for name in VICTIM_PROFILES:
            if q in name.lower():
                results.append({"type": "Victim", "label": name, "sub": "Victim record",
                                 "url": url_for('chatbot_dashboard')})
        for key, geo in DISTRICT_GEO.items():
            if q in geo["district_name"].lower() or q in key:
                results.append({"type": "District", "label": geo["district_name"], "sub": f"{geo['active_cases']} active cases",
                                 "url": url_for('spatial_heatmap')})
    return jsonify(results[:12])


# 11. Secure Role-Based Access & Governance Route (Audit Log)
@app.route('/dashboard/audit-log')
@role_required("audit")
def audit_log():
    lang = session.get('lang', 'en')
    logs = AuditLog.query.order_by(AuditLog.id.desc()).limit(200).all()
    officers = Investigator.query.all()
    return render_template('audit_log.html', logs=logs, officers=officers, role_access=ROLE_ACCESS, t=TRANSLATIONS[lang])


# --- SYSTEM ADMINISTRATION CONSOLE (Admin role only) ---
@app.route('/admin')
@role_required("admin_panel")
def admin_panel():
    lang = session.get('lang', 'en')
    officers = Investigator.query.order_by(Investigator.id.desc()).all()
    stats = {
        "total_officers": Investigator.query.count(),
        "total_logs": AuditLog.query.count(),
        "total_priority_cases": PriorityCase.query.count(),
        "role_breakdown": {r: Investigator.query.filter_by(role=r).count() for r in ALL_ROLES},
    }
    recent_logs = AuditLog.query.order_by(AuditLog.id.desc()).limit(15).all()
    log_action("VIEW", "Opened System Administration Console")
    return render_template('admin_panel.html', officers=officers, stats=stats, roles=ALL_ROLES,
                            recent_logs=recent_logs, t=TRANSLATIONS[lang])


@app.route('/admin/officer/<int:officer_id>/update', methods=['POST'])
@role_required("admin_panel")
def admin_update_officer(officer_id):
    officer = Investigator.query.get_or_404(officer_id)
    new_role = request.form.get('role')
    new_rank = request.form.get('rank', officer.rank).strip()
    if new_role in ALL_ROLES:
        clearance_map = {
            "Investigator": "LEVEL-2 OPERATIONAL", "Analyst": "LEVEL-3 CONFIDENTIAL",
            "Supervisor": "LEVEL-4 RESTRICTED", "Policymaker": "LEVEL-5 STRATEGIC",
            "Admin": "LEVEL-6 SYSTEM ADMINISTRATOR",
        }
        officer.role = new_role
        officer.clearance = clearance_map.get(new_role, officer.clearance)
    officer.rank = new_rank
    db.session.commit()
    log_action("ADMIN_UPDATE", f"Updated officer {officer.badge_number} -> role {officer.role}, rank {officer.rank}")
    flash(f"Officer {officer.badge_number} updated.", "success")
    return redirect(url_for('admin_panel'))


@app.route('/admin/officer/<int:officer_id>/reset_password', methods=['POST'])
@role_required("admin_panel")
def admin_reset_password(officer_id):
    officer = Investigator.query.get_or_404(officer_id)
    new_password = request.form.get('new_password', '').strip()
    if new_password:
        officer.password = new_password
        db.session.commit()
        log_action("ADMIN_RESET_PW", f"Reset password for officer {officer.badge_number}")
        flash(f"Password reset for {officer.badge_number}.", "success")
    return redirect(url_for('admin_panel'))


@app.route('/admin/officer/<int:officer_id>/delete', methods=['POST'])
@role_required("admin_panel")
def admin_delete_officer(officer_id):
    officer = Investigator.query.get_or_404(officer_id)
    if officer.badge_number == session.get('badge_number'):
        flash("You cannot deactivate your own active session account.", "error")
        return redirect(url_for('admin_panel'))
    badge = officer.badge_number
    db.session.delete(officer)
    db.session.commit()
    log_action("ADMIN_DELETE", f"Deactivated officer account {badge}")
    flash(f"Officer {badge} deactivated and removed.", "success")
    return redirect(url_for('admin_panel'))


@app.route('/admin/officer/create', methods=['POST'])
@role_required("admin_panel")
def admin_create_officer():
    badge_number = request.form.get('badge_number', '').strip().upper()
    full_name = request.form.get('full_name', '').strip()
    rank = request.form.get('rank', 'Inspector').strip()
    role = request.form.get('role', 'Investigator').strip()
    password = request.form.get('password', '').strip()

    if not (badge_number and full_name and password):
        flash("Badge number, name, and password are required.", "error")
        return redirect(url_for('admin_panel'))
    if Investigator.query.filter_by(badge_number=badge_number).first():
        flash("Badge number already exists.", "error")
        return redirect(url_for('admin_panel'))
    if role not in ALL_ROLES:
        role = 'Investigator'

    clearance_map = {
        "Investigator": "LEVEL-2 OPERATIONAL", "Analyst": "LEVEL-3 CONFIDENTIAL",
        "Supervisor": "LEVEL-4 RESTRICTED", "Policymaker": "LEVEL-5 STRATEGIC",
        "Admin": "LEVEL-6 SYSTEM ADMINISTRATOR",
    }
    db.session.add(Investigator(
        badge_number=badge_number, full_name=full_name, rank=rank,
        role=role, clearance=clearance_map.get(role, 'LEVEL-2 OPERATIONAL'), password=password,
    ))
    db.session.commit()
    log_action("ADMIN_CREATE", f"Provisioned new officer account {badge_number} ({role})")
    flash(f"Officer {badge_number} provisioned successfully.", "success")
    return redirect(url_for('admin_panel'))


@app.route('/send_message', methods=['POST'])
@strict_clearance_required
def send_message():
    user_query = request.form.get('user_query', '').strip()
    lang = session.get('lang', 'en')
    badge = session.get('badge_number')
    ctx = chat_context.setdefault(badge, {})

    if user_query:
        result = process_query(user_query, lang, ctx)
        ctx.update(result.get('new_context', {}))

        chat_store.append({
            "user": user_query,
            "ai": result["text"],
            "district_id": result.get("district_id"),
            "district_name": result.get("district_name"),
            "lat": result.get("lat"),
            "lng": result.get("lng"),
            "active_cases": result.get("active_cases"),
            "evidence": result.get("evidence", []),
            "confidence": result.get("confidence", 0),
            "fir_no": result.get("fir_no"),
        })
        log_action("CHAT_QUERY", f"Query: '{user_query[:120]}' -> confidence {result.get('confidence', 0)}%")
    return redirect(url_for('chatbot_dashboard'))


@app.route('/clear_chat', methods=['POST'])
@strict_clearance_required
def clear_chat():
    chat_store.clear()
    badge = session.get('badge_number')
    if badge in chat_context:
        chat_context[badge] = {}
    log_action("CHAT_CLEAR", "Officer cleared conversation history")
    return redirect(url_for('chatbot_dashboard'))


# Auto create database and default officer accounts if empty
with app.app_context():
    db.create_all()
    seed_officers = [
        ("KSP101", "Samarth", "Inspector", "Investigator", "LEVEL-2 OPERATIONAL", "admin123"),
        ("KSP202", "Anita Rao", "Sub-Inspector (SI)", "Analyst", "LEVEL-3 CONFIDENTIAL", "analyst123"),
        ("KSP303", "Dinesh Kumar", "Deputy Superintendent (DSP)", "Supervisor", "LEVEL-4 RESTRICTED", "super123"),
        ("KSP404", "Meera Joshi", "IGP", "Policymaker", "LEVEL-5 STRATEGIC", "policy123"),
        ("KSPADMIN", "System Administrator", "Systems Administrator", "Admin", "LEVEL-6 SYSTEM ADMINISTRATOR", "sysadmin123"),
    ]
    for badge_number, full_name, rank, role, clearance, password in seed_officers:
        if not Investigator.query.filter_by(badge_number=badge_number).first():
            db.session.add(Investigator(
                badge_number=badge_number, full_name=full_name, rank=rank,
                role=role, clearance=clearance, password=password,
            ))
    db.session.commit()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
