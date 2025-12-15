"""
Script principal pour la génération automatique de rapports FileWatcher
Orchestre tous les modules pour générer un rapport PDF complet
"""

import os
import sys
from datetime import datetime
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email.mime.text import MIMEText
from email import encoders

# Import des modules personnalisés
from config import REPORT_FILE, FILEWATCHER_DMP_SSH_CONFIG
from config import REPORT_FILE, FILEWATCHER_DMP_EXT_SSH_CONFIG
from database_handler import DatabaseHandler  
from commercial_handler import CommercialHandler
from informatica_handler import InformaticaHandler
from filewatcher_log_handler import FileWatcherLogHandler
from filewatcher_dmp_log_handler import FileWatcherDMPLogHandler
from filewatcher_dmp_ext_log_handler import FileWatcherDMPExtLogHandler
from pdf_generator import PDFReportGenerator
from utils import generate_summary
import win32com.client as win32

"""
Enhanced HTML email builder that matches the PDF layout exactly.
Replace the build_html_email() function in main.py with this version.
"""

def build_html_email(alerts, summary, db_data, commercial_summary, workflow_status, total_issues):
    """
    Creates a professional HTML email that mirrors the PDF layout exactly.
    Includes all sections in the same order and format as the PDF.
    """
    
    # Determine status colors and icons
    if total_issues == 0:
        status_color = "#10b981"
        status_icon = "✓"
        status_text = "OPÉRATIONNEL"
        severity = "success"
    elif total_issues <= 5:
        status_color = "#f59e0b"
        status_icon = "!"
        status_text = "ATTENTION"
        severity = "warning"
    else:
        status_color = "#ef4444"
        status_icon = "✕"
        status_text = "CRITIQUE"
        severity = "critical"
    
    html = f"""
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{ 
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
                background-color: #f8f9fa;
                color: #333;
                line-height: 1.6;
            }}
            .wrapper {{
                width: 100%;
                background-color: #f8f9fa;
                padding: 20px;
            }}
            .container {{ 
                max-width: 600px;
                margin: 0 auto;
                background-color: #ffffff;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                overflow: hidden;
            }}
            
            /* ===== HEADER ===== */
            .header {{ 
                background: black;
                color: white;
                padding: 50px 10px;
                text-align: center;
                border-bottom: 5px solid #3b82f6;
            }}
            .header h1 {{ 
                font-size: 32px;
                margin-bottom: 8px;
                font-weight: 700;
            }}
            .header p {{ 
                font-size: 14px;
                opacity: 0.9;
            }}
            
            /* ===== STATUS BANNER ===== */
            .status-banner {{ 
                background-color: black;
                color: white;
                padding: 25px;
                text-align: center;
                font-size: 18px;
                font-weight: 700;
                border-bottom: 3px solid {status_color};
            }}
            
            /* ===== MAIN CONTENT ===== */
            .content {{ 
                padding: 35px;
            }}
            
            /* ===== SECTIONS ===== */
            .section {{ 
                margin-bottom: 35px;
            }}
            .section-title {{ 
                font-size: 18px;
                font-weight: 700;
                color: #1f2937;
                padding-bottom: 12px;
                border-bottom: 3px solid #3b82f6;
                margin-bottom: 20px;
                display: flex;
                align-items: center;
                gap: 8px;
            }}

            .section-title2 {{ 
                font-size: 18px;
                font-weight: 700;
                color: red;
                padding-bottom: 12px;
                border-bottom: 3px solid #3b82f6;
                margin-bottom: 20px;
                display: flex;
                align-items: center;
                gap: 8px;
            }}
            
            /* ===== CHARTS & IMAGES ===== */
            .chart-container {{
                margin: 20px 0;
                text-align: center;
            }}
            .chart-container img {{
                max-width: 100%;
                height: auto;
                border-radius: 8px;
                box-shadow: 0 1px 3px rgba(0,0,0,0.1);
            }}
            
            /* ===== TABLES ===== */
            table {{
                width: 80%;  /* Change from 100% to 90% or 80% */
            margin: 15px auto;  /* Centers the table */
    border-collapse: collapse;
    font-size: 13px;
}}
            th {{
                background-color: #1f2937;
                color: white;
                padding: 10px 8px;
                text-align: left;
                font-weight: 600;
                font-size: 12px;
            }}
            td {{
                padding: 10px 8px;
                border-bottom: 1px solid #e5e7eb;
                font-size: 12px;
                word-wrap: break-word;
                max-width: 200px;
            }}
            tr:nth-child(even) {{
                background-color: #f9fafb;
            }}
            tr:hover {{
                background-color: #f3f4f6;
            }}

            /* Commercial Summary Specific Styles */
            .commercial-table th {{
                background-color: #065f46;
                color: white;
                padding: 10px 8px;
            }}
            .commercial-table td {{
                padding: 10px 8px;
            }}
            .commercial-table tr:nth-child(even) {{
                background-color: #ecfdf5;
            }}
            
            /* Make numeric columns narrower */
            td:nth-child(2), td:nth-child(3), td:nth-child(4) {{
                white-space: nowrap;
            }}
            
            .anomalies-header {{
                background-color: #d97706;
                color: white;
                padding: 12px;
                font-weight: 700;
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-top: 20px;
            }}
            
            .anomaly-item {{
                padding: 10px;
                border-bottom: 1px solid #fbbf24;
                background-color: #fffbeb;
            }}
            .anomaly-item:hover {{
                background-color: #fef3c7;
            }}
            
            /* ===== METRIC CARDS ===== */
            .metrics {{ 
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 15px;
                margin-bottom: 20px;
            }}
            .metric-card {{ 
                background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
                padding: 20px;
                border-radius: 8px;
                border-left: 4px solid #3b82f6;
            }}
            .metric-card.critical {{ 
                border-left-color: #ef4444;
                background: linear-gradient(135deg, #fef2f2 0%, #fee2e2 100%);
            }}
            .metric-card.warning {{ 
                border-left-color: #f59e0b;
                background: linear-gradient(135deg, #fffbeb 0%, #fef3c7 100%);
            }}
            .metric-card.success {{ 
                border-left-color: #10b981;
                background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%);
            }}
            .metric-value {{ 
                font-size: 28px;
                font-weight: 700;
                margin: 10px 0;
                color: #1f2937;
            }}
            .metric-label {{ 
                font-size: 12px;
                color: #666;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }}
            
            /* ===== ALERTS & BOXES ===== */
            .alert-box {{ 
                background: #fff3cd;
                border-left: 4px solid #ffc107;
                padding: 15px;
                margin: 15px 0;
                border-radius: 4px;
            }}
            .alert-box.critical {{ 
                background: #f8d7da;
                border-left-color: #dc3545;
            }}
            .alert-box.success {{ 
                background: #d4edda;
                border-left-color: #28a745;
            }}
            .alert-box strong {{
                color: #1f2937;
                font-size: 14px;
            }}
            .alert-box p {{
                margin-top: 8px;
                font-size: 13px;
            }}
            
            /* ===== GAP BOX ===== */
            .gap-box {{
                padding: 15px;
                margin: 15px 0;
                border-radius: 8px;
                border-left: 4px solid;
                font-size: 16px;
                font-weight: 600;
            }}
            
            /* ===== BADGES ===== */
            .badge {{ 
                display: inline-block;
                padding: 6px 12px;
                border-radius: 12px;
                font-size: 12px;
                font-weight: 600;
                margin-right: 5px;
            }}
            .badge-critical {{ 
                background: #fee2e2;
                color: #991b1b;
            }}
            .badge-warning {{ 
                background: #fef3c7;
                color: #92400e;
            }}
            .badge-success {{ 
                background: #dcfce7;
                color: #166534;
            }}
            
            /* ===== FOOTER ===== */
            .footer {{ 
                background-color: #f3f4f6;
                padding: 25px;
                text-align: center;
                border-top: 1px solid #e5e7eb;
                font-size: 12px;
                color: #666;
            }}
            .footer p {{
                margin: 5px 0;
            }}
            .footer a {{ 
                color: #3b82f6;
                text-decoration: none;
            }}
            .footer a:hover {{ 
                text-decoration: underline;
            }}
            
            /* ===== UTILITY CLASSES ===== */
            .text-success {{ color: #059669; }}
            .text-warning {{ color: #d97706; }}
            .text-danger {{ color: #dc2626; }}
            .text-muted {{ color: #6b7280; }}
            
            .list-unstyled {{
                list-style: none;
                padding: 0;
            }}
            .list-unstyled li {{
                padding: 8px 0;
                border-bottom: 1px solid #e5e7eb;
            }}
            .list-unstyled li:last-child {{
                border-bottom: none;
            }}
            
            .divider {{
                height: 1px;
                background: #e5e7eb;
                margin: 20px 0;
            }}
            
            /* ===== RESPONSIVE ===== */
            @media (max-width: 600px) {{
                .container {{ 
                    margin: 0;
                    box-shadow: none;
                }}
                .header {{ 
                    padding: 25px 15px;
                }}
                .header h1 {{
                    font-size: 24px;
                }}
                .content {{ 
                    padding: 15px;
                }}
                .metrics {{ 
                    grid-template-columns: 1fr;
                }}
                
                /* Mobile table styles */
                table {{ 
                    font-size: 11px;
                    display: block;
                    overflow-x: auto;
                    -webkit-overflow-scrolling: touch;
                }}
                th, td {{ 
                    padding: 6px 4px;
                    font-size: 10px;
                }}
                
                /* Stack table layout for very small screens */
                table.mobile-stack, 
                table.mobile-stack thead, 
                table.mobile-stack tbody, 
                table.mobile-stack th, 
                table.mobile-stack td, 
                table.mobile-stack tr {{
                    display: block;
                }}
                
                table.mobile-stack thead tr {{
                    position: absolute;
                    top: -9999px;
                    left: -9999px;
                }}
                
                table.mobile-stack tr {{
                    border: 1px solid #e5e7eb;
                    margin-bottom: 10px;
                    border-radius: 4px;
                    overflow: hidden;
                }}
                
                table.mobile-stack td {{
                    border: none;
                    position: relative;
                    padding-left: 45%;
                    text-align: right;
                    border-bottom: 1px solid #e5e7eb;
                    max-width: none;
                }}
                
                table.mobile-stack td:before {{
                    position: absolute;
                    left: 8px;
                    width: 40%;
                    padding-right: 10px;
                    white-space: nowrap;
                    text-align: left;
                    font-weight: 600;
                    content: attr(data-label);
                }}
                
                table.mobile-stack td:last-child {{
                    border-bottom: 0;
                }}
                
                /* Smaller badges on mobile */
                .badge {{
                    font-size: 10px;
                    padding: 4px 8px;
                }}
                
                /* Adjust metric cards */
                .metric-card {{
                    padding: 15px;
                }}
                .metric-value {{
                    font-size: 22px;
                }}
                .metric-label {{
                    font-size: 10px;
                }}
                
                /* Section titles */
                .section-title, .section-title2 {{
                    font-size: 16px;
                }}
                
                /* Status banner */
                .status-banner {{
                    font-size: 16px;
                    padding: 20px 15px;
                }}
                
                /* Gap box */
                .gap-box {{
                    font-size: 14px;
                    padding: 12px;
                }}
            }}

            /* Tablet-specific adjustments */
            @media (min-width: 601px) and (max-width: 900px) {{
                .container {{
                    max-width: 95%;
                }}
                
                table {{
                    font-size: 12px;
                }}
                
                th, td {{
                    padding: 8px 6px;
                    font-size: 11px;
                }}
            }}
        </style>
    </head>
    <body>
        <div class="wrapper">
            <div class="container">
                
                <!-- HEADER -->
                <div class="header">
                    <h1>Daily Check Automatique</h1>
                   
                    <p style="margin-top: 5px; font-size: 12px;">{datetime.now().strftime('%d/%m/%Y à %H:%M')}</p>
                </div>

                <!-- STATUS BANNER -->
                <div class="status-banner">
                {total_issues} problème(s) détecté(s)
                </div>

                <!-- MAIN CONTENT -->
                <div class="content">
    """
    
    # ===== SECTION 1: DATABASE PERFORMANCE METRICS =====
    if not db_data.get('gap_money', {}).empty or not db_data.get('gap_grossadd', {}).empty:
        html += """
                    <div class="section">
                        <div class="section-title">KPIs</div>
        """
        
        # GAP SOMME_MONEY
        if not db_data.get('gap_money', {}).empty:
            html += """
                        <h3 style="color: #374151; margin-top: 20px; margin-bottom: 10px;">GAP SOMME_MONEY</h3>
                        <table class="mobile-stack">
                            <thead>
                                <tr>
                                    <th>Date</th>
                                    <th>Balance Money</th>
                                    <th>FIG Money</th>
                                    <th>GAP %</th>
                                </tr>
                            </thead>
                            <tbody>
            """
            
            gap_money_df = db_data.get('gap_money', {})
            if not gap_money_df.empty and len(gap_money_df) > 0:
                for _, row in gap_money_df.head(7).iterrows():
                    date_val = str(row.get('DATE_', row.get('date_', 'Unknown')))
                    balance = row.get('SOMME_MONEY_BALANCE', row.get('Balance', 0))
                    fig = row.get('SOMME_MONEY_FIG', row.get('FIG', 0))
                    gap = row.get('GAP_SOMME_MONEY', row.get('GAP', 0))
                    
                    html += f"""
                                <tr>
                                    <td><strong>{date_val}</strong></td>
                                    <td>{balance:,.0f}</td>
                                    <td>{fig:,.0f}</td>
                                    <td>{gap:.2f}%</td>
                                </tr>
                    """
            
            html += """
                            </tbody>
                        </table>
            """
        

        #daily commercial
            html += """
                        <div class="section">
                            <div class="section-title">Daily Commercial</div>
        """
        
        if commercial_summary and "❌ Erreur" not in commercial_summary:
            import re
            
            # Parse the commercial summary to extract KPI data
            lines = [line.strip() for line in commercial_summary.split('\n') if line.strip()]
            kpi_data = []
            anomalies = []
            in_kpi_section = False
            in_anomalies = False
            
            for line in lines:
                # Skip separators
                if line.startswith('-') or line.startswith('='):
                    continue
                
                if 'KPI_NAME' in line:
                    in_kpi_section = True
                    continue
                
                if 'Key Observations' in line or 'Anomalies' in line:
                    in_anomalies = True
                    in_kpi_section = False
                    continue
                
                # Collect KPI lines
                if in_kpi_section and '%' in line and 'Rapport' not in line:
                    kpi_data.append(line)
                
                # Collect anomalies
                elif in_anomalies and line.startswith('-'):
                    anomaly_text = line[1:].strip()
                    if anomaly_text:
                        anomalies.append(anomaly_text)
            
            # Build KPI table if data found
            if kpi_data:
                html += """
                            <table class="commercial-table">
                                <thead>
                                    <tr>
                                        <th>KPI Name</th>
                                        <th>Previous Week (PW)</th>
                                        <th>Actual (ACT)</th>
                                        <th>Change (WOW)</th>
                                    </tr>
                                </thead>
                                <tbody>
                """
                
                for kpi_line in kpi_data:
                    try:
                        # Extract WOW percentage
                        wow_match = re.search(r'([▲▼→]?)([+\-]?)(\d+\.\d+)%', kpi_line)
                        if not wow_match:
                            continue
                        
                        wow_symbol = wow_match.group(1) if wow_match.group(1) else '→'
                        wow_val = f"{wow_match.group(3)}%"
                        
                        # Remove percentage part
                        line_without_wow = kpi_line[:wow_match.start()]
                        
                        # Find all numbers
                        numbers = re.findall(r'[\d,]+', line_without_wow)
                        
                        if len(numbers) >= 2:
                            pw_val = numbers[-2]
                            act_val = numbers[-1]
                        else:
                            pw_val = "N/A"
                            act_val = "N/A"
                        
                        # Extract KPI name
                        first_num_match = re.search(r'\d', kpi_line)
                        if first_num_match:
                            kpi_name = kpi_line[:first_num_match.start()].strip()
                        else:
                            kpi_name = "Unknown"
                        
                        wow_display = f"{wow_symbol} {wow_val}"
                        
                        html += f"""
                                    <tr>
                                        <td><strong>{kpi_name}</strong></td>
                                        <td>{pw_val}</td>
                                        <td>{act_val}</td>
                                        <td>{wow_display}</td>
                                    </tr>
                        """
                    
                    except Exception as e:
                        print(f"Error parsing KPI line: {e}")
                        continue
                
                html += """
                                </tbody>
                            </table>
                """
            
            # Add anomalies section
            if anomalies:
                html += f"""
                            <div class="anomalies-header">
                                <span>Key Observations</span>
                                <span>{len(anomalies)} Item(s)</span>
                            </div>
                """
                
                for i, anomaly in enumerate(anomalies[:15], 1):
                    anomaly_text = anomaly[:100] + "..." if len(anomaly) > 100 else anomaly
                    html += f"""
                            <div class="anomaly-item">
                                <strong>{i}.</strong> {anomaly_text}
                            </div>
                    """
                
                if len(anomalies) > 15:
                    html += f"""
                            <div class="anomaly-item" style="text-align: center; font-style: italic;">
                                + {len(anomalies) - 15} more observations
                            </div>
                    """
            
            if not kpi_data:
                html += """
                            <div class="alert-box" style="background: #f0f9ff; border-left-color: #3b82f6;">
                                <strong>📈 Données commerciales disponibles</strong>
                                <p>Voir le rapport PDF pour l'analyse détaillée.</p>
                            </div>
                """
        else:
            html += """
                            <div class="alert-box warning">
                                <strong>⚠️ Données commerciales indisponibles</strong>
                            </div>
            """
        
        html += """
                        </div>
        """
        

        
        # GAP GROSSADD vs VENTES
        # GAP GROSSADD vs VENTES - WITH YESTERDAY GAP DISPLAYED FIRST
        if not db_data.get('gap_grossadd', {}).empty:
            html += """
                        <h3 style="color: #374151; margin-top: 25px; margin-bottom: 10px;">GROSSADD vs VENTES</h3>
            """
            
            gap_grossadd_df = db_data.get('gap_grossadd', {})
            if not gap_grossadd_df.empty:
                # Find correct columns dynamically
                gap_col = None
                grossadd_col = None
                ventes_col = None
                
                for col in gap_grossadd_df.columns:
                    if 'GAP' in col.upper():
                        gap_col = col
                    if 'GROSSADD' in col.upper():
                        grossadd_col = col
                    if 'VENTES' in col.upper():
                        ventes_col = col
                
                # Display yesterday's GAP before the table
                if gap_col and len(gap_grossadd_df) > 0:
                    yesterday_gap = gap_grossadd_df.iloc[0][gap_col]
                    
                    # Determine color based on gap value
                    if abs(yesterday_gap) < 0.001:
                        gap_box_style = "background: linear-gradient(135deg, #dcfce7 0%, #bbf7d0 100%); border-left-color: #10b981; color: #166534;"
                        gap_icon = "✓"
                    elif abs(yesterday_gap) < 0.01:
                        gap_box_style = "background: linear-gradient(135deg, #fef3c7 0%, #fef08a 100%); border-left-color: #f59e0b; color: #92400e;"
                        gap_icon = "⚠️"
                    else:
                        gap_box_style = "background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%); border-left-color: #ef4444; color: #991b1b;"
                        gap_icon = "🔴"
                    
                    html += f"""
                        <div class="gap-box" style="{gap_box_style}">
                            {gap_icon} GAP: <strong>{yesterday_gap:.6f}</strong>
                        </div>
                    """
                
                # Now display the statistics table
                html += """
                        <table class="mobile-stack">
                            <thead>
                                <tr>
                                    <th>KPI</th>
                                    <th>Valeur</th>
                                </tr>
                            </thead>
                            <tbody>
                """
                
                metrics_list = [
                    ("Average GAP", f"{gap_grossadd_df[gap_col].mean():.4f}" if gap_col else "N/A"),
                    ("Max GAP", f"{gap_grossadd_df[gap_col].max():.4f}" if gap_col else "N/A"),
                    ("Min GAP", f"{gap_grossadd_df[gap_col].min():.4f}" if gap_col else "N/A"),
                    ("Total GROSSADD", f"{gap_grossadd_df[grossadd_col].sum():,.0f}" if grossadd_col else "N/A"),
                    ("Total VENTES", f"{gap_grossadd_df[ventes_col].sum():,.0f}" if ventes_col else "N/A"),
                ]
                
                for metric_name, metric_value in metrics_list:
                    html += f"""
                                <tr>
                                    <td><strong>{metric_name}</strong></td>
                                    <td>{metric_value}</td>
                                </tr>
                    """
                
                html += """
                            </tbody>
                        </table>
                """
        
        html += """
                    </div>
        """
    # ===== SECTION: INFORMATICA WORKFLOW STATUS =====
        html += """
                            <div class="section">
                                <div class="section-title">⚙️ Informatica Workflow Status</div>
        """

        if workflow_status and "Erreur SSH" not in workflow_status and "Erreur lors" not in workflow_status:
            import re
            
            # Parse workflow status to extract structured data
            workflow_lines = [line.strip() for line in workflow_status.split('\n') if line.strip()]
            
            workflow_data = []
            current_workflow = None
            
            for line in workflow_lines:
                # Skip separator lines
                if line.startswith('=') or line.startswith('-'):
                    continue
                
                # Detect workflow headers
                if line.lower().startswith('etat workflow'):
                    # Save previous workflow before starting new one
                    if current_workflow:
                        workflow_data.append(current_workflow)
                    current_workflow = {'title': line, 'details': []}
                
                elif line.startswith('Workflow :') and current_workflow is not None:
                    current_workflow['name'] = line.replace('Workflow :', '').strip()
                
                elif line.startswith('Status :') and current_workflow is not None:
                    status = line.replace('Status :', '').strip()
                    current_workflow['status'] = status
                
                elif line.startswith('Start :') and current_workflow is not None:
                    current_workflow['start'] = line.replace('Start :', '').strip()
                
                elif line.startswith('End :') and current_workflow is not None:
                    current_workflow['end'] = line.replace('End :', '').strip()
                
                elif current_workflow and line:
                    current_workflow['details'].append(line)
            
            # Add last workflow
            if current_workflow:
                workflow_data.append(current_workflow)
            
            # Create table for workflows
            if workflow_data:
                html += """
                                <table class="mobile-stack">
                                    <thead>
                                        <tr>
                                            <th>Workflow Name</th>
                                            <th>Status</th>
                                            <th>Start Time</th>
                                            <th>End Time</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                """
                
                for workflow in workflow_data:
                    wf_name = workflow.get('name', 'N/A')
                    wf_status = workflow.get('status', 'Unknown')
                    wf_start = workflow.get('start', 'N/A')
                    wf_end = workflow.get('end', 'N/A')
                    
                    # Determine status badge
                    if wf_status.lower() == 'succeeded':
                        status_badge = '<span class="badge badge-success">✓ Succeeded</span>'
                    elif 'failed' in wf_status.lower():
                        status_badge = '<span class="badge badge-critical">✕ Failed</span>'
                    elif 'running' in wf_status.lower():
                        status_badge = '<span class="badge badge-warning">⚡ Running</span>'
                    else:
                        status_badge = f'<span class="badge">{wf_status}</span>'
                    
                    html += f"""
                                        <tr>
                                            <td><strong>{wf_name}</strong></td>
                                            <td>{status_badge}</td>
                                            <td>{wf_start}</td>
                                            <td>{wf_end}</td>
                                        </tr>
                    """
                    
                    # Add details if any
                    if workflow.get('details'):
                        details_text = "<br>".join(workflow['details'][:3])  # Limit to 3 details
                        html += f"""
                                        <tr style="background-color: #f8f9fa;">
                                            <td colspan="4" style="font-size: 11px; color: #6c757d; padding-left: 30px;">
                                                <em>Details:</em><br>{details_text}
                                            </td>
                                        </tr>
                        """
                
                html += """
                                    </tbody>
                                </table>
                """
            else:
                # Fallback - show raw output in a more structured way
                html += """
                                <div style="background-color: #f8f9fa; padding: 15px; border-radius: 5px; border-left: 4px solid #3b82f6;">
                                    <pre style="margin: 0; white-space: pre-wrap; word-wrap: break-word; font-family: 'Courier New', monospace; font-size: 12px;">
                """
                
                # Clean and display workflow status
                clean_status = workflow_status.replace('nn ', '').replace('nn\n', '\n').replace('nn', ' ')
                
                # Highlight important lines
                for line in clean_status.split('\n')[:30]:  # Limit to 30 lines
                    line = line.strip()
                    if not line:
                        continue
                    
                    if any(keyword in line.lower() for keyword in ['succeeded', 'completed', 'success']):
                        html += f'<span style="color: #10b981; font-weight: 600;">✓ {line}</span>\n'
                    elif any(keyword in line.lower() for keyword in ['failed', 'error', 'exception']):
                        html += f'<span style="color: #ef4444; font-weight: 600;">✕ {line}</span>\n'
                    elif any(keyword in line.lower() for keyword in ['warning', 'skip']):
                        html += f'<span style="color: #f59e0b; font-weight: 600;">⚠ {line}</span>\n'
                    else:
                        html += f'{line}\n'
                
                html += """
                                    </pre>
                                </div>
                """
        else:
            # Show error message
            error_msg = workflow_status if workflow_status else "No workflow status available"
            html += f"""
                                <div class="alert-box critical">
                                    <strong>❌ Workflow Status Error</strong>
                                    <p>{error_msg}</p>
                                </div>
            """

        html += """
                            </div>
        """
    # ===== SECTION 8: ETL FAILED TASKS =====
    if not db_data.get('etl_failed_tasks', {}).empty:
        etl_tasks = db_data.get('etl_failed_tasks', {})
        html += f"""
                    <div class="section">
                        <div class="section-title2">🔧 ETL Failed Tasks ({len(etl_tasks)})</div>
                        <table class="mobile-stack">
                            <thead>
                                <tr>
                                    <th style="background-color:red%">Tâche/Processus</th>
                                    <th>Heure de Début</th>
                                    <th>Code d'Erreur</th>
                                    <th>Statut</th>
                                </tr>
                            </thead>
                            <tbody>
        """
        
        for _, row in etl_tasks.iterrows():
            task_name = str(row.get('TGT_TBL_DESC', 'Unknown'))[:40]
            start_time = str(row.get('START_DATE', 'Unknown'))[:19]
            error_code = str(row.get('Error_Code', row.get('ERROR_CODE', 'Unknown')))
            
            html += f"""
                                <tr>
                                    <td><strong>{task_name}</strong></td>
                                    <td>{start_time}</td>
                                    <td>{error_code}</td>
                                    <td><span class="badge badge-critical">❌ Failed</span></td>
                                </tr>
            """
        
        html += """
                            </tbody>
                        </table>
                    </div>
        """
    else:
        html += """
                    <div class="section">
                        <div class="section-title">🔧 ETL Failed Tasks</div>
                        <div class="alert-box success">
                            <strong>✓ Aucune tâche ETL échouée détectée</strong>
                            <p>Tous les processus ETL se sont exécutés avec succès.</p>
                        </div>
                    </div>
        """
    
    
    # ===== SECTION 2: DATABASE STORAGE STATUS =====
    if not db_data.get('database_storage', {}).empty:
        html += """
                    <div class="section">
                        <div class="section-title">🗄️ Statut de Stockage Base de Données</div>
                        <table class="mobile-stack">
                            <thead>
                                <tr>
                                    <th>Base de Données</th>
                                    <th>Espace Libre (GB)</th>
                                    <th>Pourcentage</th>
                                    <th>Statut</th>
                                </tr>
                            </thead>
                            <tbody>
        """
        
        for _, row in db_data.get('database_storage', {}).iterrows():
            db_name = row.get('DatabaseName', 'Unknown')
            free_gb = row.get('Free_GB', 0)
            free_pct = row.get('Free_Percentage', '0%')
            
            # Determine status
            try:
                pct_value = float(free_pct.replace('%', ''))
                if pct_value < 10:
                    status_badge = '<span class="badge badge-critical">🚨 Critique</span>'
                elif pct_value < 20:
                    status_badge = '<span class="badge badge-warning">⚠️ Attention</span>'
                else:
                    status_badge = '<span class="badge badge-success">✓ OK</span>'
            except:
                status_badge = '<span class="badge badge-success">✓ OK</span>'
            
            html += f"""
                            <tr>
                                <td><strong>{db_name}</strong></td>
                                <td>{free_gb:.1f}</td>
                                <td>{free_pct}</td>
                                <td>{status_badge}</td>
                            </tr>
            """
        
        html += """
                            </tbody>
                        </table>
                    </div>
        """
    
    # ===== SECTION 3: FILEWATCHERS STATUS =====
    html += """
                    <div class="section">
                        <div class="section-title">Statut des Filewatchers</div>
                        <ul class="list-unstyled">
    """
    
    if summary:
        for folder, issues in summary.items():
            issue_count = len(issues)
            if issue_count == 0:
                icon = "✓"
                badge_class = "badge-success"
                status_label = "OK"
            elif issue_count <= 2:
                icon = "!"
                badge_class = "badge-warning"
                status_label = "Attention"
            else:
                icon = "✕"
                badge_class = "badge-critical"
                status_label = "Critique"
            
            html += f"""
                            <li style="display: flex; justify-content: space-between; align-items: center;">
                                <span><strong>{icon} {folder}</strong></span>
                                <span class="badge {badge_class}">{issue_count} problème(s)</span>
                            </li>
            """
    
    html += """
                        </ul>
                    </div>
    """
    
    # ===== SECTION 5: MISSING FILES DETAILS =====
    if alerts.get('missing_files', {}):
        html += f"""
                    <div class="section">
                        <div class="section-title">Missing files</div>
                        <table class="mobile-stack">
                            <thead>
                                <tr>
                                    <th>Source</th>
                                    <th>Dataset</th>
                                    <th>Détails</th>
                                </tr>
                            </thead>
                            <tbody>
        """
        for key, value in list(alerts['missing_files'].items())[:20]:
            import re
            
            # Extract dataset name from key
            dataset_match = re.search(r'pour\s+(.+?)$', key)
            dataset = dataset_match.group(1) if dataset_match else key[-40:]
            
            # Extract source (FileWatcher, DMP, DMP_EXT)
            source = "FileWatcher" if "[FileWatcher]" in key else "DMP" if "[DMP]" in key else "DMP_EXT"
            
            # Format details to show "received X / Y expected"
            value_str = str(value)
            
            # Try to extract received and expected counts from the value
            received_match = re.search(r'charges est (\d+)', value_str)
            expected_match = re.search(r'charges (\d+)', value_str)
            
            if received_match and expected_match:
                received = received_match.group(1)
                expected = expected_match.group(1)
                details = f"received {received} / {expected} expected"
            else:
                # Fallback - truncate original message
                details = value_str[:100] + "..." if len(value_str) > 100 else value_str
            
            html += f"""
                                <tr>
                                    <td><strong>{source}</strong></td>
                                    <td>{dataset}</td>
                                    <td>{details}</td>
                                </tr>
            """
        
        if len(alerts['missing_files']) > 20:
            html += f"""
                                <tr>
                                    <td colspan="3" style="text-align: center; font-style: italic; color: #666;">
                                        ... et {len(alerts['missing_files']) - 20} autres fichiers manquants
                                    </td>
                                </tr>
            """
        
        html += """
                            </tbody>
                        </table>
                    </div>
        """
    
    
    # ===== SECTION 6: MISSING SEQUENCES DETAILS =====
    if alerts.get('missing_sequences', {}):
        html += f"""
                    <div class="section">
                        <div class="section-title">⛓️ Séquences Manquantes - Détails</div>
                        <table class="mobile-stack">
                            <thead>
                                <tr>
                                    <th>Source</th>
                                    <th>Dataset</th>
                                    <th>Détails</th>
                                </tr>
                            </thead>
                            <tbody>
        """
        for key, value in list(alerts['missing_sequences'].items())[:15]:
            dataset = key.split('pour ')[-1] if 'pour ' in key else key[-40:]
            details = str(value)[:80] + "..." if len(str(value)) > 80 else str(value)
            source = "FileWatcher" if "[FileWatcher]" in key else "DMP" if "[DMP]" in key else "DMP_EXT"
            
            html += f"""
                                <tr>
                                    <td><strong>{source}</strong></td>
                                    <td>{dataset}</td>
                                    <td>{details}</td>
                                </tr>
            """
        
        if len(alerts['missing_sequences']) > 15:
            html += f"""
                                <tr>
                                    <td colspan="3" style="text-align: center; font-style: italic; color: #666;">
                                        ... et {len(alerts['missing_sequences']) - 15} autres séquences manquantes
                                    </td>
                                </tr>
            """
        
        html += """
                            </tbody>
                        </table>
                    </div>
        """
    
    # ===== SECTION 7: LOAD ERRORS DETAILS =====
    if alerts.get('load_errors', {}):
        html += f"""
                    <div class="section">
                        <div class="section-title">⚠️ Erreurs de Chargement - Détails</div>
                        <table class="mobile-stack">
                            <thead>
                                <tr>
                                    <th>Source</th>
                                    <th>Détails de l'Erreur</th>
                                </tr>
                            </thead>
                            <tbody>
        """
        for key, value in list(alerts['load_errors'].items())[:15]:
            import re
            
            # Extract source from key
            source_match = re.search(r'\[([^\]]+)\]', key)
            source = source_match.group(1) if source_match else "Unknown"
            
            # Format details - show all information without truncation
            if isinstance(value, list):
                if len(value) == 1:
                    # Single error
                    details = value[0]
                else:
                    # Multiple errors - show all
                    details_list = value
                    details = "<br>".join([f"• {err}" for err in details_list])
            else:
                details = str(value)
            
            html += f"""
                                <tr>
                                    <td><strong>{source}</strong></td>
                                    <td style="white-space: pre-wrap; word-wrap: break-word;">{details}</td>
                                </tr>
            """
        
        if len(alerts['load_errors']) > 15:
            html += f"""
                                <tr>
                                    <td colspan="2" style="text-align: center; font-style: italic; color: #666;">
                                        ... et {len(alerts['load_errors']) - 15} autres erreurs de chargement
                                    </td>
                                </tr>
            """
        
        html += """
                            </tbody>
                        </table>
                    </div>
        """
    
   
    # ===== SECTION 10: PDF ATTACHMENT INFO =====
    html += """
                    

                <!-- FOOTER -->
                <div class="footer">
                    <p style="margin-bottom: 10px;">
                        <strong>Daily check automatique </strong>
                    </p>
                    <p>Rapport généré le {datetime.now().strftime('%d/%m/%Y à %H:%M:%S')}</p>

                 </div>
    </body>
    </html>
    """
    
    return html


def send_email_smtp(subject, to_recipients, attachment_path, html_content):
    """
    Envoie un email HTML professionnel avec pièce jointe PDF.
    """
    sender_email = "FileWatcher@Djezzy.com"

    msg = MIMEMultipart("alternative")
    msg["From"] = sender_email
    msg["To"] = ", ".join(to_recipients)
    msg["Subject"] = subject

    # Ajouter le contenu HTML
    msg.attach(MIMEText(html_content, "html", "utf-8"))

    # Attacher le fichier PDF
    if attachment_path and os.path.exists(attachment_path):
        try:
            with open(attachment_path, "rb") as f:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(f.read())
                encoders.encode_base64(part)
                part.add_header("Content-Disposition", f"attachment; filename={os.path.basename(attachment_path)}")
                msg.attach(part)
        except Exception as e:
            print(f"⚠️ Erreur lors de l'ajout de la pièce jointe : {e}")

    try:
        with smtplib.SMTP("mail.djezzy.dz", 25, timeout=30) as server:
            server.sendmail(sender_email, to_recipients, msg.as_string())
        print("✅ Email sent successfully via mail.djezzy.dz:25")
        return True
    except Exception as e:
        print(f"❌ Failed to send email: {e}")
        return False


""""def test_connections():
    
    print("🔍 Test des connexions...")
    
    commercial_handler = CommercialHandler()
    commercial_ok = commercial_handler.test_connection()
    
    db_handler = DatabaseHandler()
    db_ok = db_handler.test_connection()
    
    informatica_handler = InformaticaHandler()
    ssh_ok = informatica_handler.test_connection()
    
    filewatcher_handler = FileWatcherLogHandler()
    fw_ssh_ok = filewatcher_handler.test_connection()
    
    filewatcher_dmp_handler = FileWatcherDMPLogHandler(**FILEWATCHER_DMP_SSH_CONFIG)
    success, msg, details = filewatcher_dmp_handler.test_connection()
    fw_dmp_ssh_ok = success
    print(f"    DMP FileWatcher: {msg} - {details}")
    
    filewatcher_dmp_ext_handler = FileWatcherDMPExtLogHandler(**FILEWATCHER_DMP_EXT_SSH_CONFIG)
    success, msg, details = filewatcher_dmp_ext_handler.test_connection()
    fw_dmp_ext_ssh_ok = success
    print(f"    DMP_EXT FileWatcher: {msg} - {details}")

    total_tests = 7
    passed_tests = sum([commercial_ok, db_ok, ssh_ok, fw_ssh_ok, fw_dmp_ssh_ok, fw_dmp_ext_ssh_ok])
    
    print(f"📊 Tests de connexion : {passed_tests}/{total_tests} réussis")
    
    if passed_tests < total_tests:
        print("⚠️ Certaines connexions ont échoué, le rapport peut être incomplet")
        response = input("Voulez-vous continuer malgré tout ? (y/n): ")
        if response.lower() not in ['y', 'yes', 'o', 'oui']:
            print("❌ Génération de rapport annulée")
            return False
    else:
        print("✅ Toutes les connexions sont opérationnelles")
    
    return True
"""

def main():
    """Fonction principale qui coordonne la génération du rapport."""
    print("🚀 Démarrage de la génération de rapport FileWatcher...")
    print(f"📅 Date du rapport : {datetime.now().strftime('%d/%m/%Y')}")
    print("=" * 60)
    
    """if not test_connections():
        return
    """
    print("\n📧 Étape 1/5 : Récupération des données commerciales et analyse des logs FileWatcher...")
    commercial_handler = CommercialHandler()
    
    try:
        commercial_summary = commercial_handler.format_commercial_summary()
        print("✅ Données commerciales récupérées avec succès")
    except Exception as e:
        print(f"❌ Erreur lors de la récupération des données commerciales : {e}")
        commercial_summary = "❌ Erreur lors de la récupération des données commerciales"
    
    filewatcher_handler = FileWatcherLogHandler()
    
    try:
        alerts = filewatcher_handler.get_formatted_summary()
        print("✅ Logs FileWatcher analysés avec succès")
    except Exception as e:
        print(f"❌ Erreur lors de l'analyse des logs FileWatcher : {e}")
        alerts = {'missing_files': {}, 'missing_sequences': {}, 'load_errors': {}, 'other_alerts': {}}
    
    filewatcher_dmp_handler = FileWatcherDMPLogHandler(**FILEWATCHER_DMP_SSH_CONFIG)
    
    try:
        dmp_alerts = filewatcher_dmp_handler.get_formatted_summary()
        print("✅ Logs DMP FileWatcher analysés avec succès")
        
        for category in ['missing_files', 'missing_sequences', 'load_errors', 'other_alerts']:
            alerts[category].update(dmp_alerts[category])
    except Exception as e:
        print(f"❌ Erreur lors de l'analyse des logs DMP FileWatcher : {e}")
    
    filewatcher_dmp_ext_handler = FileWatcherDMPExtLogHandler(**FILEWATCHER_DMP_EXT_SSH_CONFIG)
    
    try:
        dmp_ext_alerts = filewatcher_dmp_ext_handler.get_formatted_summary()
        print("✅ Logs DMP_EXT FileWatcher analysés avec succès")
        
        for category in ['missing_files', 'missing_sequences', 'load_errors', 'other_alerts']:
            alerts[category].update(dmp_ext_alerts[category])
    except Exception as e:
        print(f"❌ Erreur lors de l'analyse des logs DMP_EXT FileWatcher : {e}")
    
    try:
        summary = generate_summary(
            alerts['missing_files'],
            alerts['missing_sequences'], 
            alerts['load_errors'],
            alerts['other_alerts']
        )
        print("✅ Résumé global généré avec succès")
    except Exception as e:
        print(f"❌ Erreur lors de la génération du résumé : {e}")
        summary = {}
    
    print("\n🗄️ Étape 2/5 : Récupération des données Teradata...")
    db_handler = DatabaseHandler()
    
    try:
        db_data = db_handler.get_all_data()
        print("✅ Données Teradata récupérées avec succès")
    except Exception as e:
        print(f"❌ Erreur lors de la récupération des données DB : {e}")
        import pandas as pd
        db_data = {
            'gap_money': pd.DataFrame(),
            'gap_grossadd': pd.DataFrame(), 
            'database_storage': pd.DataFrame(),
            'etl_failed_tasks': pd.DataFrame()
        }
    
    print("\n⚙️ Étape 3/5 : Récupération du statut des workflows...")
    informatica_handler = InformaticaHandler()
    
    try:
        workflow_status = informatica_handler.get_formatted_workflow_status()
        print("✅ Statut des workflows récupéré avec succès")
    except Exception as e:
        print(f"❌ Erreur lors de la récupération des workflows : {e}")
        workflow_status = f"❌ Erreur lors de la récupération : {str(e)}"
    
    print("\n📄 Étape 4/5 : Génération du rapport PDF...")
    try:
        pdf_gen = PDFReportGenerator(REPORT_FILE)
        
        pdf_gen.add_header()
        pdf_gen.add_summary_section(summary)
        pdf_gen.add_database_metrics(
            db_data['gap_money'],
            db_data['gap_grossadd'], 
            db_data['database_storage']
        )
        pdf_gen.add_commercial_summary(commercial_summary)
        pdf_gen.add_workflow_status(workflow_status)
        pdf_gen.add_etl_failed_tasks(db_data['etl_failed_tasks'])
        pdf_gen.add_filewatcher_issues(
            alerts['missing_files'],
            alerts['missing_sequences'],
            alerts['load_errors'], 
            alerts['other_alerts']
        )
        pdf_gen.add_footer_info()
        pdf_gen.build_pdf()
        
        print("✅ Rapport PDF généré avec succès")
    except Exception as e:
        print(f"❌ Erreur lors de la génération du PDF : {e}")
        return
    
    print("\n📊 Étape 5/5 : Résumé final...")
    
    total_issues = len(alerts['missing_files']) + len(alerts['missing_sequences']) + len(alerts['load_errors'])
    
    print("=" * 60)
    print("📋 RÉSUMÉ DU RAPPORT")
    print("=" * 60)
    print(f"📁 Fichier généré : {os.path.abspath(REPORT_FILE)}")
    print(f"📏 Taille du fichier : {os.path.getsize(REPORT_FILE) / 1024:.1f} KB")
    print()
    print("🔢 STATISTIQUES:")
    
    fw_issues = {category: {key: value for key, value in alerts[category].items() if '[FileWatcher]' in key} for category in alerts}
    dmp_issues = {category: {key: value for key, value in alerts[category].items() if '[DMP]' in key} for category in alerts}
    dmp_ext_issues = {category: {key: value for key, value in alerts[category].items() if '[DMP_EXT]' in key} for category in alerts}
    
    fw_total = sum(len(fw_issues[cat]) for cat in fw_issues)
    dmp_total = sum(len(dmp_issues[cat]) for cat in dmp_issues)
    dmp_ext_total = sum(len(dmp_ext_issues[cat]) for cat in dmp_ext_issues)
    
    print(f"   📡 FILEWATCHER PRINCIPAL:")
    print(f"      • {len(fw_issues['missing_files'])} fichiers manquants")
    print(f"      • {len(fw_issues['missing_sequences'])} problèmes de séquences")
    print(f"      • {len(fw_issues['load_errors'])} erreurs de chargement")
    print(f"      • {fw_total} problèmes au total")
    
    print(f"   🗂️ FILEWATCHER DMP:")
    print(f"      • {len(dmp_issues['missing_files'])} fichiers manquants")
    print(f"      • {len(dmp_issues['missing_sequences'])} problèmes de séquences")
    print(f"      • {len(dmp_issues['load_errors'])} erreurs de chargement")
    print(f"      • {dmp_total} problèmes au total")

    print(f"   🗂️ FILEWATCHER DMP_EXT:")
    print(f"      • {len(dmp_ext_issues['missing_files'])} fichiers manquants")
    print(f"      • {len(dmp_ext_issues['missing_sequences'])} problèmes de séquences")
    print(f"      • {len(dmp_ext_issues['load_errors'])} erreurs de chargement")
    print(f"      • {dmp_ext_total} problèmes au total")
    
    print(f"   🔄 TOTAL COMBINÉ: {total_issues} problèmes")
    print()
    
    if total_issues == 0:
        print("🎉 Aucun problème détecté aujourd'hui - Tous les systèmes sont opérationnels !")
    elif total_issues <= 5:
        print("⚠️ Quelques problèmes mineurs détectés - Surveillance recommandée")
    else:
        print("🚨 Plusieurs problèmes détectés - Intervention recommandée")
    
    print()
    print(f"✅ Génération de rapport terminée à {datetime.now().strftime('%H:%M:%S')}")
    
    # === ÉTAPE 6 : Envoi du rapport par email ===
    print("\n📨 Étape 6/6 : Envoi du rapport par email...")

    subject = f"Daily Check automatique - {datetime.now().strftime('%d/%m/%Y')}"
    recipients = ["Abderrezak.FERHI@djezzy.dz"]
    
    # Générer le contenu HTML
    html_content = build_html_email(alerts, summary, db_data, commercial_summary, workflow_status, total_issues)

    # Envoyer l'email
    success = send_email_smtp(subject, recipients, REPORT_FILE, html_content)
    if success:
        print("✅ Rapport envoyé par email avec succès.")
    else:
        print("❌ Échec de l'envoi du rapport par email.")

    print(f"✅ Génération de rapport terminée à {datetime.now().strftime('%H:%M:%S')}")


def show_help():
    """Affiche l'aide du script."""
    print("""
🔧 GÉNÉRATEUR DE RAPPORTS FILEWATCHER - AIDE

Usage: python main.py [options]

Options:
    --help, -h    : Affiche cette aide
    --test-only   : Effectue uniquement les tests de connexion
    --no-test     : Ignore les tests de connexion
    --version, -v : Affiche la version

Description:
    Ce script génère automatiquement un rapport PDF comprenant :
    • Analyse des logs FileWatcher via SSH (fichiers/séquences manquants, erreurs)
    • Métriques de performance de la base de données Teradata
    • Tâches ETL échouées
    • Données commerciales quotidiennes
    • Statut des workflows Informatica
    
Fichiers générés:
    • fw_alertes_YYYYMMDD.pdf : Rapport principal
    
Configuration:
    • Modifiez config.py pour ajuster les paramètres
    • Vérifiez les connexions Outlook, Teradata, SSH Informatica et SSH FileWatcher
    """)


if __name__ == "__main__":
    # Gestion des arguments en ligne de commande
    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        
        if arg in ['--help', '-h']:
            show_help()
            sys.exit(0)
            
        # Mode test uniquement (désactivé)
        # elif arg == '--test-only':
        #     print("🔍 Mode test uniquement")
        #     test_connections()
        #     sys.exit(0)
            
        elif arg in ['--version', '-v']:
            print("📋 Générateur de Rapports FileWatcher v1.0")
            print("🏢 Développé pour le suivi quotidien des systèmes")
            sys.exit(0)
            
        elif arg == '--no-test':
            print("⚡ Mode rapide - tests de connexion ignorés")
            # Continue avec main() sans test

        else:
            print(f"❌ Argument inconnu : {arg}")
            print("Utilisez --help pour voir l'aide")
            sys.exit(1)
    
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️ Génération interrompue par l'utilisateur")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Erreur inattendue : {e}")
        print("Vérifiez votre configuration et les connexions réseau")
        sys.exit(1)