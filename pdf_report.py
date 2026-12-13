import base64
from datetime import datetime

def generate_report_html(user, scan):
    """
    Generates a premium, styled HTML report template.
    The template includes an embedded @media print CSS block and a JS trigger
    to allow the user to easily save or print the page as a clinical PDF report.
    """
    created_date = datetime.fromisoformat(scan['created_at']).strftime('%B %d, %Y - %I:%M %p')
    
    # Generate list items for skin conditions
    skin_rows_html = ""
    skin_metrics = {
        "Acne": scan['skin_analysis'].get('acne_conf', 0.0),
        "Pimples": scan['skin_analysis'].get('pimples_conf', 0.0),
        "Blackheads": scan['skin_analysis'].get('blackheads_conf', 0.0),
        "Whiteheads": scan['skin_analysis'].get('whiteheads_conf', 0.0),
        "Pigmentation": scan['skin_analysis'].get('pigmentation_conf', 0.0),
        "Dark Spots": scan['skin_analysis'].get('dark_spots_conf', 0.0),
        "Tanning": scan['skin_analysis'].get('tanning_conf', 0.0),
        "Redness": scan['skin_analysis'].get('redness_conf', 0.0),
        "Open Pores": scan['skin_analysis'].get('pores_conf', 0.0),
        "Wrinkles": scan['skin_analysis'].get('wrinkles_conf', 0.0),
        "Uneven Skin Tone": scan['skin_analysis'].get('uneven_conf', 0.0)
    }
    
    for cond, val in skin_metrics.items():
        if val > 0.15:
            severity = "Severe" if val >= 0.75 else ("Moderate" if val >= 0.45 else "Mild")
            skin_rows_html += f"""
            <tr>
                <td><strong>{cond}</strong></td>
                <td><span class="severity-badge severity-{severity.lower()}">{severity}</span></td>
                <td>{int(val*100)}% Confidence</td>
            </tr>
            """
            
    # Generate list items for hair conditions
    hair_rows_html = ""
    hair_metrics = {
        "Dandruff": scan['hair_analysis'].get('dandruff_conf', 0.0) if scan['hair_analysis'] else 0.0,
        "Hair Thinning": scan['hair_analysis'].get('thinning_conf', 0.0) if scan['hair_analysis'] else 0.0,
        "Hair Loss Indicators": scan['hair_analysis'].get('loss_conf', 0.0) if scan['hair_analysis'] else 0.0,
        "Dry Hair": scan['hair_analysis'].get('dryness_conf', 0.0) if scan['hair_analysis'] else 0.0,
        "Oily Scalp": scan['hair_analysis'].get('oily_scalp_conf', 0.0) if scan['hair_analysis'] else 0.0,
        "Split Ends": scan['hair_analysis'].get('split_ends_conf', 0.0) if scan['hair_analysis'] else 0.0,
        "Receding Hairline": scan['hair_analysis'].get('receding_conf', 0.0) if scan['hair_analysis'] else 0.0
    }
    
    for cond, val in hair_metrics.items():
        if val > 0.15:
            severity = "Severe" if val >= 0.75 else ("Moderate" if val >= 0.45 else "Mild")
            hair_rows_html += f"""
            <tr>
                <td><strong>{cond}</strong></td>
                <td><span class="severity-badge severity-{severity.lower()}">{severity}</span></td>
                <td>{int(val*100)}% Confidence</td>
            </tr>
            """
            
    # Generate recommendation cards
    recs_html = ""
    for r in scan.get('recommendations', []):
        causes_list = "".join([f"<li>{item}</li>" for item in r['causes']])
        avoid_list = "".join([f"<li>{item}</li>" for item in r['to_avoid']])
        remedies_list = "".join([f"<li>{item}</li>" for item in r['home_remedies']])
        ingredients_list = ", ".join(r['ingredients'])
        
        # Check if products is a dictionary of lists/dicts
        products_data = r['products']
        if not isinstance(products_data, dict) or not products_data.get('affordable'):
            if r['problem'] == 'General Skin Maintenance':
                products_data = {
                    "premium": [
                        {"name": "CeraVe Hydrating Facial Cleanser", "price": "$15 - $25"},
                        {"name": "La Roche-Posay Toleriane Double Repair Face Moisturizer", "price": "$20 - $35"},
                        {"name": "EltaMD UV Daily Broad-Spectrum SPF 40", "price": "$35 - $48"}
                    ],
                    "affordable": [
                        {"name": "Cetaphil Gentle Skin Cleanser", "price": "$8 - $14"},
                        {"name": "Neutrogena Hydro Boost Water Gel", "price": "$12 - $20"},
                        {"name": "Biore UV Aqua Rich SPF 50+", "price": "$10 - $16"}
                    ]
                }
            else:
                from recommendations import get_personalized_recommendation
                dyn_rec = get_personalized_recommendation(
                    r['problem'], r['category'], r.get('severity', 'Mild'),
                    user.get('age', 25), user.get('skin_type', 'Normal'), user.get('hair_type', 'Straight')
                )
                products_data = dyn_rec['products']

        # Format products depending on structure
        if isinstance(products_data, dict):
            prem_list = products_data.get('premium', [])
            aff_list = products_data.get('affordable', [])
            
            prem_strs = []
            for p in prem_list:
                if isinstance(p, dict):
                    prem_strs.append(f"{p['name']} ({p.get('price', '')})")
                else:
                    prem_strs.append(p)
                    
            aff_strs = []
            for p in aff_list:
                if isinstance(p, dict):
                    aff_strs.append(f"{p['name']} ({p.get('price', '')})")
                else:
                    aff_strs.append(p)
            
            products_html = f"""
            <p style="margin: 4px 0;"><strong>Premium / Professional Care:</strong> {', '.join(prem_strs) if prem_strs else 'N/A'}</p>
            <p style="margin: 4px 0;"><strong>Affordable / Daily Care:</strong> {', '.join(aff_strs) if aff_strs else 'N/A'}</p>
            """
        else:
            old_strs = [p['name'] if isinstance(p, dict) else p for p in products_data]
            products_html = f'<p style="margin: 4px 0;"><strong>Recommended Products:</strong> {", ".join(old_strs) if old_strs else "N/A"}</p>'
            
        recs_html += f"""
        <div class="rec-section-card">
            <h4>{r['problem']} Recommendation ({r['category'].capitalize()})</h4>
            <div class="rec-grid">
                <div>
                    <strong>Potential Causes:</strong>
                    <ul>{causes_list}</ul>
                </div>
                <div>
                    <strong>Things to Avoid:</strong>
                    <ul>{avoid_list}</ul>
                </div>
            </div>
            <div style="margin-top: 10px;">
                <strong>Home Remedies:</strong>
                <ul>{remedies_list}</ul>
            </div>
            <div style="margin-top: 10px; padding-top: 10px; border-top: 1px dashed #e2e8f0;">
                <p style="margin: 4px 0;"><strong>Dermatologist Recommended Ingredients:</strong> {ingredients_list}</p>
                {products_html}
            </div>
        </div>
        """
        
    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>DermaVision AI Clinical Report</title>
        <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap" rel="stylesheet">
        <style>
            body {{
                font-family: 'Outfit', sans-serif;
                background-color: #f8fafc;
                color: #0f172a;
                margin: 0;
                padding: 40px;
                line-height: 1.5;
            }}
            .report-container {{
                max-width: 900px;
                margin: 0 auto;
                background-color: #ffffff;
                padding: 45px;
                border-radius: 20px;
                box-shadow: 0 10px 25px rgba(0,0,0,0.02);
                border: 1px solid #e2e8f0;
            }}
            .header-table {{
                width: 100%;
                border-collapse: collapse;
                margin-bottom: 30px;
            }}
            .header-logo {{
                font-size: 24px;
                font-weight: 700;
                color: #0294a5;
            }}
            .header-logo span {{
                color: #7d7bf2;
            }}
            .header-title {{
                text-align: right;
                font-size: 14px;
                color: #64748b;
                text-transform: uppercase;
                letter-spacing: 1px;
            }}
            .meta-grid {{
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 20px;
                background: #f1f5f9;
                padding: 20px;
                border-radius: 12px;
                margin-bottom: 30px;
            }}
            .meta-item {{
                font-size: 14px;
            }}
            .meta-item strong {{
                color: #334155;
            }}
            .scores-flex {{
                display: flex;
                gap: 20px;
                margin-bottom: 40px;
            }}
            .score-box {{
                flex: 1;
                padding: 25px;
                border-radius: 16px;
                text-align: center;
                color: white;
            }}
            .skin-score-box {{
                background: linear-gradient(135deg, #0294a5, #0ea5e9);
            }}
            .hair-score-box {{
                background: linear-gradient(135deg, #7d7bf2, #a5a4ff);
            }}
            .score-val {{
                font-size: 42px;
                font-weight: 700;
                margin: 5px 0;
            }}
            .section-title {{
                border-bottom: 2px solid #e2e8f0;
                padding-bottom: 8px;
                margin-top: 30px;
                margin-bottom: 15px;
                font-size: 18px;
                font-weight: 600;
                color: #0f172a;
            }}
            .results-table {{
                width: 100%;
                border-collapse: collapse;
                margin-bottom: 25px;
            }}
            .results-table th, .results-table td {{
                border-bottom: 1px solid #f1f5f9;
                padding: 10px 12px;
                text-align: left;
                font-size: 14px;
            }}
            .results-table th {{
                background-color: #f8fafc;
                color: #475569;
                font-weight: 600;
            }}
            .severity-badge {{
                display: inline-block;
                padding: 4px 8px;
                border-radius: 12px;
                font-size: 11px;
                font-weight: 600;
                text-transform: uppercase;
            }}
            .severity-severe {{ background-color: #fef2f2; color: #dc2626; }}
            .severity-moderate {{ background-color: #fffbeb; color: #d97706; }}
            .severity-mild {{ background-color: #f0fdf4; color: #16a34a; }}
            
            .rec-section-card {{
                border: 1px solid #e2e8f0;
                border-radius: 14px;
                padding: 20px;
                margin-bottom: 20px;
                background-color: #fff;
            }}
            .rec-section-card h4 {{
                margin-top: 0;
                margin-bottom: 12px;
                color: #0294a5;
                font-size: 15px;
            }}
            .rec-grid {{
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 15px;
            }}
            .rec-section-card ul {{
                margin: 5px 0;
                padding-left: 20px;
                font-size: 13px;
                color: #475569;
            }}
            .rec-section-card p {{
                margin: 5px 0;
                font-size: 13px;
                color: #334155;
            }}
            
            .print-btn {{
                background: linear-gradient(135deg, #0294a5, #7d7bf2);
                color: white;
                border: none;
                padding: 12px 24px;
                border-radius: 10px;
                font-weight: 600;
                font-size: 15px;
                cursor: pointer;
                box-shadow: 0 4px 15px rgba(2, 148, 165, 0.2);
                margin-bottom: 20px;
                display: inline-flex;
                align-items: center;
                gap: 8px;
            }}
            .print-btn:hover {{
                transform: translateY(-1px);
            }}
            
            @media print {{
                body {{
                    background-color: white;
                    padding: 0;
                }}
                .report-container {{
                    border: none;
                    box-shadow: none;
                    padding: 0;
                }}
                .print-btn {{
                    display: none;
                }}
                .rec-section-card {{
                    page-break-inside: avoid;
                }}
            }}
        </style>
    </head>
    <body>
        <div style="text-align: center;">
            <button class="print-btn" onclick="window.print()">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9V2h12v7"></path><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"></path><rect x="6" y="14" width="12" height="8"></rect></svg>
                Print & Download PDF Report
            </button>
        </div>
        
        <div class="report-container">
            <table class="header-table">
                <tr>
                    <td class="header-logo">DermaVision<span>AI</span></td>
                    <td class="header-title">Clinical Health Report</td>
                </tr>
            </table>
            
            <div class="meta-grid">
                <div class="meta-item"><strong>Patient ID:</strong> {user['patient_id']}</div>
                <div class="meta-item"><strong>Scan Date:</strong> {created_date}</div>
                <div class="meta-item"><strong>Name / Username:</strong> {user['username']}</div>
                <div class="meta-item"><strong>Age / Skin / Hair:</strong> {user['age']} yrs | {user['skin_type']} | {user['hair_type']}</div>
            </div>
            
            <div class="scores-flex">
                <div class="score-box skin-score-box">
                    <div>Skin Health Score</div>
                    <div class="score-val">{scan['skin_health_score']}/100</div>
                    <div style="font-size: 12px; opacity: 0.9;">Based on 11 localized indicators</div>
                </div>
                <div class="score-box hair-score-box">
                    <div>Hair & Scalp Score</div>
                    <div class="score-val">{scan['hair_health_score']}/100</div>
                    <div style="font-size: 12px; opacity: 0.9;">Based on 7 severity indicators</div>
                </div>
            </div>
            
            <div class="section-title">Skin Analysis Results</div>
            <table class="results-table">
                <thead>
                    <tr>
                        <th>Indicator</th>
                        <th>Severity Level</th>
                        <th>Analysis Confidence</th>
                    </tr>
                </thead>
                <tbody>
                    {skin_rows_html if skin_rows_html else "<tr><td colspan='3' style='text-align: center; color: #64748b;'>No significant skin conditions detected. Good skin health!</td></tr>"}
                </tbody>
            </table>
            
            <div class="section-title">Hair & Scalp Analysis Results</div>
            <table class="results-table">
                <thead>
                    <tr>
                        <th>Indicator</th>
                        <th>Severity Level</th>
                        <th>Analysis Confidence</th>
                    </tr>
                </thead>
                <tbody>
                    {hair_rows_html if hair_rows_html else "<tr><td colspan='3' style='text-align: center; color: #64748b;'>No significant hair conditions detected. Good scalp health!</td></tr>"}
                </tbody>
            </table>
            
            <div class="section-title">Personalized Treatment & Care Plans</div>
            {recs_html}
            
            <div style="margin-top: 50px; text-align: center; font-size: 11px; color: #94a3b8; border-top: 1px solid #e2e8f0; padding-top: 20px;">
                Disclaimer: This automated report is generated using advanced Computer Vision models for skin and scalp analysis. It does not constitute formal medical advice. Please consult a board-certified dermatologist for specialized diagnosis and care plans.
            </div>
        </div>
    </body>
    </html>
    """
    return html
