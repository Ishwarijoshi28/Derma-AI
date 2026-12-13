import csv
import html as html_lib
import io
from datetime import datetime
from typing import Dict, Any, List
from app.ml.labels import SKIN_CLASSES, HAIR_CLASSES, SKIN_TO_DB_MAP, HAIR_TO_DB_MAP, calculate_severity

def _severity_badge(conf: float) -> tuple[str, str]:
    sev = calculate_severity(conf)
    if sev == "Severe":
        return sev, "#ef4444"
    if sev == "Moderate":
        return sev, "#f59e0b"
    if sev == "Mild":
        return sev, "#10b981"
    return "Clear", "#64748b"

def generate_clinical_report_html(user: Dict[str, Any], scan: Dict[str, Any]) -> str:
    """Compiles a clinical diagnostic HTML report with all 11 skin and 7 hair biomarkers."""
    created_at_dt = scan.get("created_at")
    if isinstance(created_at_dt, str):
        try:
            created_str = datetime.fromisoformat(created_at_dt).strftime('%B %d, %Y - %I:%M %p')
        except Exception:
            created_str = created_at_dt
    elif isinstance(created_at_dt, datetime):
        created_str = created_at_dt.strftime('%B %d, %Y - %I:%M %p')
    else:
        created_str = datetime.utcnow().strftime('%B %d, %Y - %I:%M %p')

    skin_analysis = scan.get("skin_analysis") or {}
    hair_analysis = scan.get("hair_analysis") or {}
    is_trained_ml = bool(scan.get("is_trained_ml", False))
    engine_label = (
        f"Trained ML Model ({html_lib.escape(str(scan.get('skin_model_backend', 'ml')))})"
        if is_trained_ml
        else "Heuristic OpenCV Baseline (No Trained ML Weights Loaded)"
    )

    score_col_label = "ML Model Confidence" if is_trained_ml else "Baseline Estimate"

    multi_angle = scan.get("multi_angle_analysis") or {}
    skin_support_map = {
        item.get("condition"): item
        for item in (multi_angle.get("combined_skin_findings") or [])
        if item.get("condition")
    }
    hair_support_map = {
        item.get("condition"): item
        for item in (multi_angle.get("combined_hair_findings") or [])
        if item.get("condition")
    }

    # All 11 Skin Biomarkers using canonical DB column mapping
    skin_rows = ""
    for cond in SKIN_CLASSES:
        db_key = SKIN_TO_DB_MAP[cond]
        conf = float(skin_analysis.get(db_key, skin_analysis.get(cond, 0.0)) or 0.0)
        sev, badge_color = _severity_badge(conf)
        support_info = skin_support_map.get(cond)
        if support_info and support_info.get("supporting_angles"):
            angles_cell = ", ".join(html_lib.escape(str(a)) for a in support_info["supporting_angles"])
            scope_cell = html_lib.escape(str(support_info.get("finding_scope", "Detected")))
        elif sev == "Clear":
            angles_cell = "Not detected in clear views"
            scope_cell = "Clear"
        else:
            angles_cell = "Recorded scan summary"
            scope_cell = "Aggregate"
        skin_rows += f"""
            <tr>
                <td style="padding: 10px; border-bottom: 1px solid #e2e8f0;"><strong>{html_lib.escape(cond)}</strong></td>
                <td style="padding: 10px; border-bottom: 1px solid #e2e8f0;"><span style="background:{badge_color}20; color:{badge_color}; padding:4px 8px; border-radius:12px; font-weight:600; font-size:12px;">{sev}</span></td>
                <td style="padding: 10px; border-bottom: 1px solid #e2e8f0;">{int(round(conf * 100))}%</td>
                <td style="padding: 10px; border-bottom: 1px solid #e2e8f0; font-size:12px;">{angles_cell}</td>
                <td style="padding: 10px; border-bottom: 1px solid #e2e8f0; font-size:12px; color:#475569;">{scope_cell}</td>
            </tr>
            """

    # All 7 Hair & Scalp Biomarkers using canonical DB column mapping
    hair_rows = ""
    for cond in HAIR_CLASSES:
        db_key = HAIR_TO_DB_MAP[cond]["conf"]
        raw_val = hair_analysis.get(db_key)
        if raw_val is None and isinstance(hair_analysis.get(cond), dict):
            raw_val = hair_analysis[cond].get("confidence", 0.0)
        conf = float(raw_val or 0.0)
        sev, badge_color = _severity_badge(conf)
        support_info = hair_support_map.get(cond)
        if support_info and support_info.get("supporting_angles"):
            angles_cell = ", ".join(html_lib.escape(str(a)) for a in support_info["supporting_angles"])
            scope_cell = html_lib.escape(str(support_info.get("finding_scope", "Detected")))
        elif sev == "Clear":
            angles_cell = "Not detected in clear views"
            scope_cell = "Clear"
        else:
            angles_cell = "Recorded scan summary"
            scope_cell = "Aggregate"
        hair_rows += f"""
            <tr>
                <td style="padding: 10px; border-bottom: 1px solid #e2e8f0;"><strong>{html_lib.escape(cond)}</strong></td>
                <td style="padding: 10px; border-bottom: 1px solid #e2e8f0;"><span style="background:{badge_color}20; color:{badge_color}; padding:4px 8px; border-radius:12px; font-weight:600; font-size:12px;">{sev}</span></td>
                <td style="padding: 10px; border-bottom: 1px solid #e2e8f0;">{int(round(conf * 100))}%</td>
                <td style="padding: 10px; border-bottom: 1px solid #e2e8f0; font-size:12px;">{angles_cell}</td>
                <td style="padding: 10px; border-bottom: 1px solid #e2e8f0; font-size:12px; color:#475569;">{scope_cell}</td>
            </tr>
            """

    # Multi-Angle Assessment & Per-Angle Breakdown
    overall_hair_text = html_lib.escape(
        str(multi_angle.get("overall_scalp_hair_assessment") or "Standard scalp/hair assessment recorded.")
    )
    overall_skin_text = html_lib.escape(
        str(multi_angle.get("overall_skin_assessment") or "Standard skin assessment recorded.")
    )
    angles_dict = multi_angle.get("angles") or {}
    angle_order = [
        ("front", "Front View"),
        ("left", "Left Profile"),
        ("right", "Right Profile"),
        ("hairline", "Hairline View"),
        ("top_scalp", "Top Scalp View"),
    ]
    angle_rows_html = ""
    for a_key, default_label in angle_order:
        a_info = angles_dict.get(a_key) or {
            "label": default_label,
            "status": "missing",
            "clarity_reason": "No image uploaded for this angle.",
            "skin_findings": [],
            "hair_findings": [],
        }
        a_label = html_lib.escape(str(a_info.get("label") or default_label))
        a_status = str(a_info.get("status") or "missing")
        if a_status == "analyzed":
            status_badge = '<span style="background:#10b98120; color:#047857; padding:3px 8px; border-radius:10px; font-weight:600; font-size:12px;">Analyzed</span>'
        elif a_status == "unclear":
            status_badge = '<span style="background:#f59e0b20; color:#b45309; padding:3px 8px; border-radius:10px; font-weight:600; font-size:12px;">Unclear / Excluded</span>'
        elif a_status == "legacy_recorded":
            status_badge = '<span style="background:#64748b20; color:#475569; padding:3px 8px; border-radius:10px; font-weight:600; font-size:12px;">Legacy Scan</span>'
        else:
            status_badge = '<span style="background:#ef444420; color:#b91c1c; padding:3px 8px; border-radius:10px; font-weight:600; font-size:12px;">Missing</span>'

        clarity_note = html_lib.escape(str(a_info.get("clarity_reason") or ""))
        clarity_score = a_info.get("clarity_score")
        clarity_str = f"{clarity_note} (Clarity: {clarity_score}/100)" if clarity_score is not None else clarity_note

        if a_status == "analyzed":
            s_items = [
                f"Skin: {html_lib.escape(f['condition'])} ({html_lib.escape(f['severity'])}, {int(round(float(f['confidence']) * 100))}%)"
                for f in (a_info.get("skin_findings") or [])
            ]
            h_items = [
                f"Scalp/Hair: {html_lib.escape(f['condition'])} ({html_lib.escape(f['severity'])}, {int(round(float(f['confidence']) * 100))}%)"
                for f in (a_info.get("hair_findings") or [])
            ]
            combined_items = s_items + h_items
            findings_summary = "; ".join(combined_items) if combined_items else "No biomarkers exceeded detection threshold in this view."
        elif a_status == "unclear":
            findings_summary = "Excluded due to low image clarity (no findings inferred)."
        elif a_status == "legacy_recorded":
            findings_summary = "Recorded before per-angle breakdown storage."
        else:
            findings_summary = "Angle not uploaded (not evaluated)."

        angle_rows_html += f"""
            <tr>
                <td style="padding: 10px; border-bottom: 1px solid #e2e8f0;"><strong>{a_label}</strong></td>
                <td style="padding: 10px; border-bottom: 1px solid #e2e8f0;">{status_badge}</td>
                <td style="padding: 10px; border-bottom: 1px solid #e2e8f0; font-size:12px; color:#475569;">{clarity_str}</td>
                <td style="padding: 10px; border-bottom: 1px solid #e2e8f0; font-size:12px;">{findings_summary}</td>
            </tr>
        """

    # Recommendations
    recs_html = ""
    for r in scan.get("recommendations", []):
        causes_li = "".join(f"<li>{html_lib.escape(str(item))}</li>" for item in r.get("causes", []))
        avoid_li = "".join(f"<li>{html_lib.escape(str(item))}</li>" for item in r.get("to_avoid", []))
        remedies_li = "".join(f"<li>{html_lib.escape(str(item))}</li>" for item in r.get("home_remedies", []))
        ingredients_str = ", ".join(html_lib.escape(str(item)) for item in r.get("ingredients", []))
        recs_html += f"""
        <div style="background:#ffffff; border:1px solid #e2e8f0; border-radius:10px; padding:15px; margin-bottom:15px;">
            <h4 style="margin:0 0 10px 0; color:#0294a5;">{r.get('problem', '')} Recommendation ({r.get('category', '').capitalize()})</h4>
            <div style="display:grid; grid-template-columns:1fr 1fr; gap:15px;">
                <div><strong style="font-size:13px; color:#475569;">Causes:</strong><ul style="margin:5px 0; padding-left:20px; font-size:13px;">{causes_li}</ul></div>
                <div><strong style="font-size:13px; color:#475569;">To Avoid:</strong><ul style="margin:5px 0; padding-left:20px; font-size:13px;">{avoid_li}</ul></div>
            </div>
            <div style="margin-top:10px;"><strong style="font-size:13px; color:#475569;">Home Remedies:</strong><ul style="margin:5px 0; padding-left:20px; font-size:13px;">{remedies_li}</ul></div>
            <div style="margin-top:10px; padding-top:10px; border-top:1px dashed #e2e8f0; font-size:13px;"><strong>Recommended Ingredients:</strong> {ingredients_str}</div>
        </div>
        """

    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>Dr.Derma Clinical Report - {user.get('patient_id', 'Patient')}</title>
        <style>
            body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f8fafc; color: #1e293b; margin: 0; padding: 25px; }}
            .container {{ max-width: 800px; margin: 0 auto; background: white; padding: 35px; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.05); }}
            .header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #0294a5; padding-bottom: 15px; margin-bottom: 25px; }}
            .brand {{ font-size: 26px; font-weight: 800; background: linear-gradient(135deg, #0294a5, #7d7bf2); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }}
            .score-card {{ background: linear-gradient(135deg, #f0fdf4, #e0f2fe); border-radius: 10px; padding: 15px; text-align: center; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 14px; }}
            th {{ background: #f1f5f9; padding: 10px; text-align: left; font-weight: 700; color: #334155; }}
            @media print {{
                body {{ background: white; padding: 0; }}
                .container {{ box-shadow: none; padding: 10px; width: 100%; }}
                .no-print {{ display: none !important; }}
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="no-print" style="margin-bottom: 20px; text-align: right;">
                <button onclick="window.print()" style="background: linear-gradient(135deg, #0294a5, #7d7bf2); color:white; border:none; padding:10px 20px; border-radius:8px; font-weight:700; cursor:pointer;">
                    🖨️ Print / Save as PDF
                </button>
            </div>
            <div class="header">
                <div>
                    <div class="brand">Dr.Derma</div>
                    <div style="font-size: 13px; color: #64748b;">Intelligent AI Skin &amp; Hair Analysis &mdash; Clinical Biomarker Report</div>
                </div>
                <div style="text-align: right; font-size: 13px; color: #64748b;">
                    <div><strong>Patient ID:</strong> {html_lib.escape(str(user.get('patient_id', 'N/A')))}</div>
                    <div><strong>Date:</strong> {html_lib.escape(str(created_str))}</div>
                    <div><strong>Engine:</strong> {engine_label}</div>
                </div>
            </div>

            <div style="display:grid; grid-template-columns: 1fr 1fr; gap:15px; margin-bottom: 25px;">
                <div class="score-card">
                    <div style="font-size: 13px; font-weight:600; color:#0f766e;">SKIN HEALTH SCORE</div>
                    <div style="font-size: 38px; font-weight:800; color:#0294a5;">{scan.get('skin_health_score', 0)}/100</div>
                </div>
                <div class="score-card">
                    <div style="font-size: 13px; font-weight:600; color:#4338ca;">HAIR HEALTH SCORE</div>
                    <div style="font-size: 38px; font-weight:800; color:#7d7bf2;">{scan.get('hair_health_score', 0)}/100</div>
                </div>
            </div>

            <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:10px; padding:15px; margin-bottom:22px;">
                <h3 style="margin:0 0 8px 0; color:#1e293b; font-size:15px;">Overall Multi-Angle Scalp, Hair &amp; Skin Assessment</h3>
                <p style="margin:0 0 6px 0; font-size:13px; color:#334155;"><strong>Scalp &amp; Hair Assessment:</strong> {overall_hair_text}</p>
                <p style="margin:0; font-size:13px; color:#334155;"><strong>Facial Skin Assessment:</strong> {overall_skin_text}</p>
            </div>

            <h3 style="color:#1e293b; border-bottom:1px solid #e2e8f0; padding-bottom:6px;">Five-Angle Coverage &amp; Angle-Specific Findings</h3>
            <table>
                <thead><tr><th>Angle View</th><th>Status</th><th>Clarity Check</th><th>Angle-Specific Findings</th></tr></thead>
                <tbody>{angle_rows_html}</tbody>
            </table>

            <h3 style="color:#1e293b; border-bottom:1px solid #e2e8f0; padding-bottom:6px; margin-top:25px;">Detected Skin Biomarkers</h3>
            <table>
                <thead><tr><th>Condition</th><th>Severity</th><th>{score_col_label}</th><th>Supporting Angles</th><th>Scope</th></tr></thead>
                <tbody>{skin_rows or "<tr><td colspan='5' style='text-align:center; padding:15px; color:#64748b;'>No critical skin conditions identified.</td></tr>"}</tbody>
            </table>

            <h3 style="color:#1e293b; border-bottom:1px solid #e2e8f0; padding-bottom:6px; margin-top:25px;">Detected Hair &amp; Scalp Biomarkers</h3>
            <table>
                <thead><tr><th>Condition</th><th>Severity</th><th>{score_col_label}</th><th>Supporting Angles</th><th>Scope</th></tr></thead>
                <tbody>{hair_rows or "<tr><td colspan='5' style='text-align:center; padding:15px; color:#64748b;'>No critical scalp conditions identified.</td></tr>"}</tbody>
            </table>

            <h3 style="color:#1e293b; border-bottom:1px solid #e2e8f0; padding-bottom:6px; margin-top:25px;">Clinical Recommendations</h3>
            {recs_html}

            <div style="margin-top: 35px; padding-top: 15px; border-top: 1px solid #cbd5e1; font-size: 11px; color: #94a3b8; text-align: center;">
                Disclaimer: Dr.Derma is an assistive decision-support application. Results are informational and should be confirmed by a licensed medical practitioner.
            </div>
        </div>
    </body>
    </html>
    """
    return html


def generate_scans_csv(scans: List[Dict[str, Any]]) -> str:
    """Exports list of scans into CSV formatted string."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Scan ID", "Date", "Skin Health Score", "Hair Health Score", "Front Image", "Scalp Image"])
    for s in scans:
        writer.writerow([
            s.get("id"),
            s.get("created_at"),
            s.get("skin_health_score"),
            s.get("hair_health_score"),
            s.get("image_front"),
            s.get("image_top_scalp")
        ])
    return output.getvalue()
