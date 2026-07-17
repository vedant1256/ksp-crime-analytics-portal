# financial_data.py
import pandas as pd
import numpy as np

def get_financial_link_analysis():
    # Synthetic suspicious entities/accounts
    entities = [
        {"id": "ACC-8821", "name": "Hawala Node Alpha", "risk_score": 94, "flag": "Structuring / Smurfing"},
        {"id": "ACC-4029", "name": "Shell Entity Pvt Ltd", "risk_score": 88, "flag": "Rapid Layering"},
        {"id": "ACC-1092", "name": "Mule Account Hub-1", "risk_score": 79, "flag": "High Frequency Micro-Transfers"},
        {"id": "ACC-3310", "name": "Front Business Corp", "risk_score": 85, "flag": "Unexplained Wealth Transfer"},
        {"id": "ACC-7741", "name": "Offshore Conduit X", "risk_score": 91, "flag": "Cross-Border Anomalous Flow"}
    ]

    # Node-to-node transaction links (Money Trails)
    transaction_links = [
        {"source": "ACC-8821", "target": "ACC-4029", "amount": "₹45,00,000", "status": "FLAGGED", "pattern": "Layering"},
        {"source": "ACC-4029", "target": "ACC-1092", "amount": "₹12,50,000", "status": "SUSPICIOUS", "pattern": "Smurfing"},
        {"source": "ACC-1092", "target": "ACC-3310", "amount": "₹11,80,000", "status": "SUSPICIOUS", "pattern": "Rapid Cash-out"},
        {"source": "ACC-3310", "target": "ACC-7741", "amount": "₹38,00,000", "status": "CRITICAL", "pattern": "Hawala Routing"},
        {"source": "ACC-8821", "target": "ACC-3310", "amount": "₹22,00,000", "status": "FLAGGED", "pattern": "Direct Feed"}
    ]

    # Metrics summary
    summary = {
        "total_flagged_volume": "₹1,29,30,000",
        "active_mule_networks": 12,
        "high_risk_entities": len(entities),
        "primary_typology": "Multi-tier Layering & Hawala Routing"
    }

    return {
        "entities": entities,
        "links": transaction_links,
        "summary": summary
    }