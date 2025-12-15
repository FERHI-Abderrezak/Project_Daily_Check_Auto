"""
Générateur de rapports PDF pour l'application FileWatcher
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime
from io import BytesIO
import re
import html

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.platypus import Image
from reportlab.platypus import Paragraph, Spacer, Preformatted
from config import TODAY, THRESHOLDS
from utils import find_column_by_names


class PDFReportGenerator:
    """Classe pour générer des rapports PDF professionnels."""
    
    def __init__(self, filename):
        self.filename = filename
        self.doc = SimpleDocTemplate(
            filename,
            pagesize=A4,
            rightMargin=20*mm,
            leftMargin=20*mm,
            topMargin=25*mm,
            bottomMargin=25*mm
        )
        self.story = []
        self.setup_styles()
    
    def setup_styles(self):
        """Configure les styles personnalisés pour le PDF."""
        self.styles = getSampleStyleSheet()
        
        # Style de titre
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Title'],
            fontSize=24,
            spaceAfter=30,
            textColor=colors.HexColor('#1f2937'),
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Style d'en-tête de section
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading1'],
            fontSize=16,
            spaceBefore=20,
            spaceAfter=12,
            textColor=colors.HexColor('#374151'),
            borderWidth=0,
            borderColor=colors.HexColor('#e5e7eb'),
            borderPadding=8,
            backColor=colors.HexColor('#f9fafb'),
            fontName='Helvetica-Bold'
        ))
        
        # Style de sous-section
        self.styles.add(ParagraphStyle(
            name='SubSection',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceBefore=15,
            spaceAfter=8,
            textColor=colors.HexColor('#4b5563'),
            fontName='Helvetica-Bold'
        ))
        
        # Styles de statut
        self.styles.add(ParagraphStyle(
            name='SuccessText',
            parent=self.styles['Normal'],
            fontSize=11,
            textColor=colors.HexColor('#059669'),
            fontName='Helvetica'
        ))
        
        self.styles.add(ParagraphStyle(
            name='ErrorText',
            parent=self.styles['Normal'],
            fontSize=11,
            textColor=colors.HexColor('#dc2626'),
            fontName='Helvetica'
        ))
        
        self.styles.add(ParagraphStyle(
            name='WarningText',
            parent=self.styles['Normal'],
            fontSize=11,
            textColor=colors.HexColor('#d97706'),
            fontName='Helvetica'
        ))
        
        # Style de puces personnalisé
        self.styles.add(ParagraphStyle(
            name='BulletPoint',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceBefore=3,
            spaceAfter=3,
            leftIndent=15,
            bulletIndent=5,
            textColor=colors.HexColor('#374151'),
            fontName='Helvetica'
        ))
        
        # Style de texte informatif
        self.styles.add(ParagraphStyle(
            name='InfoText',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceBefore=2,
            spaceAfter=2,
            textColor=colors.HexColor('#6b7280'),
            fontName='Helvetica'
        ))
    
    def add_header(self):
        """Ajoute l'en-tête principal du rapport."""
        # En-tête d'entreprise avec arrière-plan stylé
        header_table = Table(
            [['Daily Check Report', f"Date: {TODAY.strftime('%d/%m/%Y')}"]],
            colWidths=[4*inch, 2*inch]
        )
        header_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#1f2937')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
            ('ALIGN', (0, 0), (0, 0), 'LEFT'),
            ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (0, 0), 18),
            ('FONTSIZE', (1, 0), (1, 0), 12),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 15),
            ('TOPPADDING', (0, 0), (-1, -1), 15),
        ]))
        
        self.story.append(header_table)
        self.story.append(Spacer(1, 20))
    
    def add_summary_section(self, summary):
        """Ajoute la section de résumé exécutif avec indicateurs de statut."""
        self.story.append(Paragraph("Executive Summary", self.styles['SectionHeader']))
        
        if summary:
            # Créer le tableau de résumé
            summary_data = [['Folder', 'Issues Detected', 'Status']]
            
            for folder, issues in summary.items():
                issue_count = len(issues)
                if issue_count == 0:
                    status = "OK"
                    status_color = colors.HexColor('#059669')
                elif issue_count <= 2:
                    status = "Minor"
                    status_color = colors.HexColor('#d97706')
                else:
                    status = "Critical"
                    status_color = colors.HexColor('#dc2626')
                
                issues_text = f"{issue_count} issue(s)"
                summary_data.append([folder, issues_text, status])
            
            summary_table = Table(summary_data, colWidths=[2*inch, 2.5*inch, 1.5*inch])
            summary_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#374151')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9fafb')]),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e5e7eb')),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
            ]))
            
            self.story.append(summary_table)
        else:
            self.story.append(Paragraph("No issues detected today - All systems operational", self.styles['SuccessText']))
        
        self.story.append(Spacer(1, 20))
    
    def create_grossadd_chart(self, df_gap_grossadd):
        """Crée un graphique linéaire pour l'analyse GAP GROSSADD vs VENTES."""
        if df_gap_grossadd.empty:
            return None
    
        try:
            # Trouver les noms corrects des colonnes
            date_col = find_column_by_names(df_gap_grossadd, ['date_', 'DATE_', 'date', 'Date'])
            gap_col = find_column_by_names(df_gap_grossadd, ['GAP', 'gap', 'Gap'])
        
            if not date_col or not gap_col:
                print(f"Could not find required columns. Available: {list(df_gap_grossadd.columns)}")
                return None
        
            # Créer la figure matplotlib
            plt.style.use('default')
            fig, ax = plt.subplots(figsize=(8, 4))
        
            # Préparer les données - Convertir GAP en format pourcentage
            dates = pd.to_datetime(df_gap_grossadd[date_col])
            gaps = df_gap_grossadd[gap_col]  # Afficher valeur brute (sans conversion en pourcentage)
        
            # Créer le graphique
            ax.plot(dates, gaps, marker='o', linewidth=2, markersize=6,
                    color='#059669', markerfacecolor='#10b981', markeredgecolor='white', markeredgewidth=2)
        
            # Style
            ax.set_title('GROSSADD vs VENTES - GAP Trend (Last 15 Days)', fontsize=14, fontweight='bold', pad=20)
            ax.set_ylabel('GAP (decimal)', fontsize=12)
            ax.set_xlabel('Date', fontsize=12)
            ax.grid(True, alpha=0.3)
            ax.axhline(y=0, color='red', linestyle='--', alpha=0.7)
        
            # Définir les limites raisonnables de l'axe y basées sur la gamme de données
            gap_range = gaps.max() - gaps.min()
            margin = gap_range * 0.1  # Marge de 10%
            ax.set_ylim(gaps.min() - margin, gaps.max() + margin)
        
            # Formater les dates sur l'axe x
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))
            ax.xaxis.set_major_locator(mdates.DayLocator(interval=2))
            plt.xticks(rotation=45)
        
            # Ajouter une couleur d'arrière-plan
            ax.set_facecolor('#f8fafc')
            fig.patch.set_facecolor('white')
        
            # Mise en page serrée
            plt.tight_layout()
        
            # Sauvegarder dans BytesIO
            img_buffer = BytesIO()
            plt.savefig(img_buffer, format='PNG', dpi=150, bbox_inches='tight')
            img_buffer.seek(0)
            plt.close()
        
            return img_buffer
        
        except Exception as e:
            print(f"Error creating chart: {e}")
            plt.close()  # S'assurer de fermer la figure même en cas d'erreur
            return None
    

    def create_money_gap_chart(self, df_gap_money):
        """Crée un graphique linéaire pour l'analyse GAP SOMME_MONEY."""
        if df_gap_money.empty:
            return None
    
        try:
            # Find correct column names
            date_col = find_column_by_names(df_gap_money, ['DATE_', 'date_', 'date', 'Date'])
            gap_col = find_column_by_names(df_gap_money, ['GAP_SOMME_MONEY', 'gap_somme_money', 'GAP'])
            balance_col = find_column_by_names(df_gap_money, ['SOMME_MONEY_BALANCE', 'somme_money_balance'])
            fig_col = find_column_by_names(df_gap_money, ['SOMME_MONEY_FIG', 'somme_money_fig'])
        
            if not date_col or not gap_col:
                print(f"Could not find required columns. Available: {list(df_gap_money.columns)}")
                return None
        
            # Create figure with matplotlib
            plt.style.use('default')
            fig, ax = plt.subplots(figsize=(8, 4))
        
            # Prepare data
            dates = pd.to_datetime(df_gap_money[date_col])
            gaps = pd.to_numeric(df_gap_money[gap_col], errors='coerce')
            
            # Create the chart
            ax.plot(dates, gaps, marker='o', linewidth=2.5, markersize=7,
                    color='#dc2626', markerfacecolor='#ef4444', markeredgecolor='white', markeredgewidth=2)
        
            # Style
            ax.set_title('SOMME_MONEY GAP Trend (Last 14 Days)', fontsize=14, fontweight='bold', pad=20)
            ax.set_ylabel('GAP (%)', fontsize=12)
            ax.set_xlabel('Date', fontsize=12)
            ax.grid(True, alpha=0.3, linestyle='--')
            
            # Add zero line reference
            ax.axhline(y=0, color='green', linestyle='-', alpha=0.5, linewidth=1.5, label='Zero Line')
            
            # Determine axis limits based on data
            gap_range = gaps.max() - gaps.min()
            margin = gap_range * 0.15 if gap_range > 0 else 1
            ax.set_ylim(gaps.min() - margin, gaps.max() + margin)
        
            # Format dates on x-axis
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))
            ax.xaxis.set_major_locator(mdates.DayLocator(interval=2))
            plt.xticks(rotation=45)
            
            # Add legend
            ax.legend(loc='upper left', fontsize=10)
            
            # Background color
            ax.set_facecolor('#f8fafc')
            fig.patch.set_facecolor('white')
        
            # Tight layout
            plt.tight_layout()
        
            # Save to BytesIO
            img_buffer = BytesIO()
            plt.savefig(img_buffer, format='PNG', dpi=150, bbox_inches='tight')
            img_buffer.seek(0)
            plt.close()
        
            return img_buffer
        
        except Exception as e:
            print(f"Error creating money gap chart: {e}")
            plt.close()
            return None
    def add_database_metrics(self, df_gap_money, df_gap_grossadd, df_etat_bdd):
        """Ajoute les métriques de performance de la base de données avec graphiques."""
        if not df_gap_money.empty:
            self.story.append(Paragraph("GAP SOMME_MONEY Analysis", self.styles['SubSection']))
            
            # Add the chart first
            try:
                chart_buffer = self.create_money_gap_chart(df_gap_money)
                if chart_buffer:
                    chart_img = Image(chart_buffer, width=6*inch, height=3*inch)
                    self.story.append(chart_img)
                    self.story.append(Spacer(1, 15))
            except Exception as e:
                print(f"Error creating money gap chart: {e}")
                self.story.append(Paragraph(f"Could not generate chart: {str(e)}", self.styles['WarningText']))
                self.story.append(Spacer(1, 15))
            
            # Display the data table below the chart
            try:
                # Convert the dataframe to a table
                money_data = [['Date', 'Balance Money', 'FIG Money', 'GAP %']]
                
                # Find correct column names
                date_col = find_column_by_names(df_gap_money, ['DATE_', 'date_', 'Date', 'date'])
                balance_col = find_column_by_names(df_gap_money, ['SOMME_MONEY_BALANCE', 'somme_money_balance', 'Balance'])
                fig_col = find_column_by_names(df_gap_money, ['SOMME_MONEY_FIG', 'somme_money_fig', 'FIG'])
                gap_col = find_column_by_names(df_gap_money, ['GAP_SOMME_MONEY', 'gap_somme_money', 'GAP'])
                
                for _, row in df_gap_money.head(7).iterrows():  # Show last 7 days
                    if date_col and balance_col and fig_col and gap_col:
                        gap = f"{row[gap_col]:.2f}%" if pd.notnull(row[gap_col]) else "N/A"
                        money_data.append([
                            str(row[date_col]),
                            f"{row[balance_col]:,.0f}",
                            f"{row[fig_col]:,.0f}",
                            gap
                        ])
                    else:
                        # Fallback: use first 4 columns
                        cols = list(df_gap_money.columns)[:4]
                        money_data.append([str(row[col]) for col in cols])
                
                money_table = Table(money_data, colWidths=[1.5*inch, 1.5*inch, 1.5*inch, 1*inch])
                money_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f2937')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 0), (-1, -1), 9),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                    ('TOPPADDING', (0, 0), (-1, -1), 6),
                ]))
                
                self.story.append(money_table)
                self.story.append(Spacer(1, 15))

            except Exception as e:
                print(f"Error creating money table: {e}")
                self.story.append(Paragraph(f"Error displaying GAP Money data: {str(e)}", self.styles['WarningText']))
                self.story.append(Spacer(1, 15))
        # Section GROSSADD vs VENTES avec graphique et GAP d'hier
        if not df_gap_grossadd.empty:
            self.story.append(Paragraph("GROSSADD vs VENTES Analysis", self.styles['SubSection']))
            
            # GAP d'hier en évidence
            try:
                if len(df_gap_grossadd) > 0:
                    # Trouver les noms corrects des colonnes
                    date_col = find_column_by_names(df_gap_grossadd, ['date_', 'DATE_', 'date', 'Date'])
                    gap_col = find_column_by_names(df_gap_grossadd, ['GAP', 'gap', 'Gap'])
                    
                    if date_col and gap_col:
                        yesterday_gap = df_gap_grossadd.iloc[0][gap_col]  # Première ligne est la plus récente (valeur brute)
                        yesterday_date = df_gap_grossadd.iloc[0][date_col]
                        
                        gap_threshold = THRESHOLDS['gap_percentage']
                        if abs(yesterday_gap) < gap_threshold['ok']:
                            gap_color = 'SuccessText'
                            gap_icon = "✅"
                        elif abs(yesterday_gap) < gap_threshold['warning']:
                            gap_color = 'WarningText' 
                            gap_icon = "⚠️"
                        else:
                            gap_color = 'ErrorText'
                            gap_icon = "❌"
                        
                        self.story.append(Paragraph(
                            f"{gap_icon} GAP ({yesterday_date}): {yesterday_gap:.4f}", 
                            self.styles[gap_color]
                        ))
                        self.story.append(Spacer(1, 10))
                    else:
                        self.story.append(Paragraph("Unable to find expected columns for GAP analysis", self.styles['WarningText']))
                        self.story.append(Spacer(1, 10))
            except Exception as e:
                print(f"Error processing GAP data: {e}")
                self.story.append(Paragraph(f"Error processing yesterday's GAP data: {str(e)}", self.styles['WarningText']))
                self.story.append(Spacer(1, 10))
            
            # Ajouter le graphique
            try:
                chart_buffer = self.create_grossadd_chart(df_gap_grossadd)
                if chart_buffer:
                    chart_img = Image(chart_buffer, width=6*inch, height=3*inch)
                    self.story.append(chart_img)
                    self.story.append(Spacer(1, 15))
            except Exception as e:
                print(f"Error creating chart: {e}")
                self.story.append(Paragraph(f"Could not generate chart: {str(e)}", self.styles['WarningText']))
                self.story.append(Spacer(1, 15))
            
            # Tableau de statistiques
            try:
                gap_col = find_column_by_names(df_gap_grossadd, ['GAP', 'gap', 'Gap'])
                grossadd_col = find_column_by_names(df_gap_grossadd, ['TOTAL_GROSSADD', 'total_grossadd', 'Total_Grossadd'])
                ventes_col = find_column_by_names(df_gap_grossadd, ['TOTAL_VENTES', 'total_ventes', 'Total_Ventes'])
                
                if gap_col and grossadd_col and ventes_col:
                    stats_data = [
                        ['Metric', 'Value'],
                        ['Average GAP', f"{df_gap_grossadd[gap_col].mean():.4f}"],
                        ['Max GAP', f"{df_gap_grossadd[gap_col].max():.4f}"],
                        ['Min GAP', f"{df_gap_grossadd[gap_col].min():.4f}"],
                        ['Total GROSSADD', f"{df_gap_grossadd[grossadd_col].sum():,}"],
                        ['Total VENTES', f"{df_gap_grossadd[ventes_col].sum():,}"]
                    ]
                else:
                    # Fallback : montrer les colonnes disponibles
                    stats_data = [['Available Columns', 'Sample Data']]
                    for col in df_gap_grossadd.columns:
                        sample_val = str(df_gap_grossadd[col].iloc[0]) if len(df_gap_grossadd) > 0 else "N/A"
                        stats_data.append([col, sample_val[:30]])  # Tronquer les valeurs longues
                
                stats_table = Table(stats_data, colWidths=[2*inch, 2*inch])
                stats_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#065f46')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                    ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 0), (-1, -1), 10),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ecfdf5')]),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#d1fae5')),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                    ('TOPPADDING', (0, 0), (-1, -1), 6),
                ]))
                
                self.story.append(stats_table)
                self.story.append(Spacer(1, 20))
                
            except Exception as e:
                print(f"Error creating statistics table: {e}")
                self.story.append(Paragraph(f"Error creating statistics: {str(e)}", self.styles['WarningText']))
                self.story.append(Spacer(1, 20))
        
        
        
                
            
                
            except Exception as e:
                print(f"Error creating money table: {e}")
                self.story.append(Paragraph(f"Error displaying GAP Money data: {str(e)}", self.styles['WarningText']))
                self.story.append(Spacer(1, 15))
        
        # Statut de stockage de la base de données
        if not df_etat_bdd.empty:
            self.story.append(Paragraph("Database Storage Status", self.styles['SubSection']))
            
            # Convertir en tableau avec codage couleur
            storage_data = [['Database', 'Free Space (GB)', 'Free Percentage', 'Status']]
            
            for _, row in df_etat_bdd.iterrows():
                free_pct = float(row['Free_Percentage'].replace('%', ''))
                storage_thresholds = THRESHOLDS['storage_percentage']
                
                if free_pct < storage_thresholds['critical']:
                    status = "Critical"
                elif free_pct < storage_thresholds['warning']:
                    status = "Warning"
                else:
                    status = "OK"
                
                storage_data.append([
                    row['DatabaseName'],
                    f"{row['Free_GB']:.1f}",
                    row['Free_Percentage'],
                    status
                ])
            
            storage_table = Table(storage_data, colWidths=[2.2*inch, 1*inch, 1*inch, 1*inch])
            storage_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e40af')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#eff6ff')]),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bfdbfe')),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('PADDING', (0, 0), (-1, -1), 6),
            ]))
            
            self.story.append(storage_table)
            self.story.append(Spacer(1, 20))
    
    def add_filewatcher_issues(self, missing_files, missing_sequences, load_errors, other_alerts):
        """Ajoute les problèmes FileWatcher avec indicateurs visuels et wrapping correct du texte."""
        self.story.append(Paragraph("FileWatcher Issues Detail", self.styles['SectionHeader']))
        
        # Fichiers manquants - AVEC CORRECTION DU WRAPPING DU TEXTE
        if missing_files:
            self.story.append(Paragraph("Missing Files", self.styles['SubSection']))
            
            files_data = [['Time/Folder', 'Dataset', 'Details']]
            for key, value in missing_files.items():
                # Parser la clé pour extraire les informations
                folder_matches = re.findall(r'\[([^\]]+)\]', key)
                dataset_match = re.search(r'Manque fichiers pour (.+)$', key)
                
                # Extraire folder et time depuis les matches
                if len(folder_matches) >= 2:
                    folder = folder_matches[0]  # FileWatcher
                    time_str = folder_matches[1]  # Current
                elif len(folder_matches) >= 1:
                    folder = folder_matches[0]
                    time_str = "Current"
                else:
                    folder = "FileWatcher"
                    time_str = "Current"
                
                # Extraire le dataset
                if dataset_match:
                    dataset = dataset_match.group(1).strip()
                else:
                    parts = key.split(' ')
                    dataset = parts[-1] if parts else "Unknown"
                
                # Process the value to extract received and expected counts
                details_formatted = str(value)
                
                # Try to parse the message to extract numbers
                # Pattern: "Le nombre de fichiers charges est X qui ne correspond pas au nombre de fichiers a charges Y pour DATASET"
                received_match = re.search(r'charges est (\d+)', details_formatted)
                expected_match = re.search(r'charges (\d+)', details_formatted)
                
                if received_match and expected_match:
                    received = received_match.group(1)
                    expected = expected_match.group(1)
                    details_clean = f"received {received} / {expected} expected"
                else:
                    # Fallback to original message if pattern doesn't match
                    details_clean = details_formatted
                
                time_folder_cell = Paragraph(f"{folder}", self.styles['InfoText'])
                dataset_cell = Paragraph(dataset[:30] + "..." if len(dataset) > 30 else dataset, self.styles['InfoText'])
                details_cell = Paragraph(details_clean, self.styles['InfoText'])
                
                files_data.append([time_folder_cell, dataset_cell, details_cell])
            
            files_table = Table(files_data, colWidths=[1.5*inch, 2*inch, 2.5*inch])
            files_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dc2626')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#fef2f2')]),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#fecaca')),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
            ]))
            
            self.story.append(files_table)
            self.story.append(Spacer(1, 15))
        
        # Séquences manquantes - AVEC CORRECTION DU WRAPPING DU TEXTE
        if missing_sequences:
            self.story.append(Paragraph("Missing Sequences", self.styles['SubSection']))
            
            seq_data = [['Time/Folder', 'Dataset', 'Missing Sequences Details']]
            for key, value in missing_sequences.items():
                # Parser la clé avec le nouveau format [FileWatcher] [Current] Séquences manquantes pour DATASET
                folder_matches = re.findall(r'\[([^\]]+)\]', key)
                dataset_match = re.search(r'Séquences manquantes pour (.+)$', key)
                
                # Extraire folder et time depuis les matches
                if len(folder_matches) >= 2:
                    folder = folder_matches[0]  # FileWatcher
                    time_str = folder_matches[1]  # Current
                elif len(folder_matches) >= 1:
                    folder = folder_matches[0]
                    time_str = "Current"
                else:
                    folder = "FileWatcher"
                    time_str = "Current"
                
                # Extraire le dataset
                if dataset_match:
                    dataset = dataset_match.group(1).strip()
                else:
                    # Fallback: extraire depuis la clé
                    parts = key.split(' ')
                    dataset = parts[-1] if parts else "Unknown"
                
                # Formater correctement les informations de séquence et WRAPER DANS DES PARAGRAPHS
                # Gérer value comme string ou liste - SANS TRONCATURE
                if isinstance(value, list):
                    seq_info = "; ".join(value) if value else "Sequence info not available"
                else:
                    seq_info = str(value) if value else "Sequence info not available"
                
                time_folder_cell = Paragraph(f"{folder}", self.styles['InfoText'])
                dataset_cell = Paragraph(dataset[:25] + "..." if len(dataset) > 25 else dataset, self.styles['InfoText'])
                # NE PAS tronquer les informations de séquences
                seq_info_cell = Paragraph(seq_info, self.styles['InfoText'])
                
                seq_data.append([time_folder_cell, dataset_cell, seq_info_cell])
            
            seq_table = Table(seq_data, colWidths=[1.5*inch, 2*inch, 2.5*inch])
            seq_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#d97706')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#fffbeb')]),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#fed7aa')),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),  # IMPORTANT: Alignement TOP
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
            ]))
            
            self.story.append(seq_table)
            self.story.append(Spacer(1, 15))
            
        # Erreurs de chargement - UPDATED FOR NEW FILEWATCHER FORMAT
        if load_errors:
            self.story.append(Paragraph("Load Errors", self.styles['SubSection']))
            
            error_data = [['Source', 'Details']]
            
            for key, entries in load_errors.items():
                # Parse the key to get folder and dataset info
                folder_match = re.search(r'\[([^\]]+)\]', key)
                folder = folder_match.group(1) if folder_match else ""
                
                # Gérer les nouveaux formats de données FileWatcher
                if isinstance(entries, list) and entries:
                    # Nouveau format: liste de chaînes de caractères directement
                    if len(entries) == 1:
                        details = f"➤ {entries[0]}"
                    else:
                        # Créer un résumé avec comptage
                        details = f"🔄 {len(entries)} errors detected:\n"
                        
                        # Limiter l'affichage pour la lisibilité
                        displayed_entries = entries[:5] if len(entries) > 5 else entries
                        
                        for i, msg in enumerate(displayed_entries, 1):
                            # Limiter la longueur de chaque message
                            short_msg = msg[:100] + "..." if len(msg) > 100 else msg
                            details += f"\n{i}. {short_msg}"
                        
                        if len(entries) > 5:
                            details += f"\n... et {len(entries) - 5} autres erreurs"
                        
                        # Limiter la longueur totale
                        if len(details) > 600:
                            details = details[:600] + "\n... (truncated)"
                
                elif isinstance(entries, list) and len(entries) == 0:
                    details = "Aucun détail disponible"
                    
                else:
                    # Format legacy (tuples) - pour compatibilité
                    try:
                        if len(entries) == 1:
                            h, msg = entries[0]
                            details = f"1x at {h}\n{msg}"
                        else:
                            # Legacy processing for tuples
                            all_hours = [h for h, _ in entries]
                            hours_display = ", ".join(all_hours[:10])
                            if len(all_hours) > 10:
                                hours_display += f"... ({len(all_hours)} total)"
                            
                            messages = [msg for _, msg in entries]
                            first_msg = messages[0]
                            
                            if all(msg == first_msg for msg in messages):
                                details = f"⚠️ Repeated {len(entries)} times at: {hours_display}\n➤ {first_msg}"
                            else:
                                details = f"🔄 {len(entries)} occurrences\n"
                                for i, (h, msg) in enumerate(entries[:3], 1):
                                    details += f"\n{i}. [{h}] {msg[:80]}..."
                                if len(entries) > 3:
                                    details += f"\n... et {len(entries) - 3} autres"
                    except (ValueError, TypeError):
                        # En cas d'erreur, traiter comme string
                        details = str(entries)[:200] + "..." if len(str(entries)) > 200 else str(entries)
                
                # Use Paragraph objects for proper text wrapping
                source_cell = Paragraph(key, self.styles['InfoText'])
                details_cell = Paragraph(details, self.styles['InfoText'])
                
                error_data.append([source_cell, details_cell])
            
            # Adjust column widths: less for source, more for details
            error_table = Table(error_data, colWidths=[2*inch, 4*inch])
            error_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#7c2d12')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),  # Important for multi-line cells
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#fef7f0')]),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#fed7aa')),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
                ('TOPPADDING', (0, 0), (-1, -1), 10),
            ]))
            
            self.story.append(error_table)
            self.story.append(Spacer(1, 15))
    
    def add_commercial_summary(self, summary_text):
        """Ajoute le résumé commercial quotidien avec un style moderne et cohérent."""
        self.story.append(Paragraph("Daily Commercial Summary", self.styles['SectionHeader']))
        
        print("\n" + "="*80)
        print("DEBUG add_commercial_summary START")
        print("="*80)
        
        if not summary_text or not summary_text.strip():
            print("ERROR: summary_text is empty")
            self.story.append(Paragraph("No KPI values detected in the summary", self.styles['WarningText']))
            self.story.append(Spacer(1, 20))
            return
        
        try:
            print(f"Summary text length: {len(summary_text)}")
            print(f"First 300 chars:\n{summary_text[:300]}\n")
            
            lines = [line.strip() for line in summary_text.split('\n') if line.strip()]
            print(f"Total lines after split: {len(lines)}")
            
            if not lines:
                print("ERROR: No lines found")
                self.story.append(Paragraph("No data available", self.styles['WarningText']))
                self.story.append(Spacer(1, 20))
                return
            
            # Extract report date
            report_date = None
            first_line = lines[0] if lines else ""
            date_match = re.search(r'(\d{2}/\d{2}/\d{4})', first_line)
            if date_match:
                report_date = date_match.group(1)
                print(f"Found report date: {report_date}")
            
           
            
            # === PARSE KPI DATA ===
            kpi_data = []
            anomalies = []
            in_kpi_section = False
            in_anomalies = False
            
            for i, line in enumerate(lines):
                print(f"Line {i}: {line[:70]}")
                
                # Skip separators and headers
                if line.startswith('-') or line.startswith('='):
                    print(f"  -> Skipping separator")
                    continue
                
                if 'KPI_NAME' in line:
                    print(f"  -> Found KPI header, entering KPI section")
                    in_kpi_section = True
                    continue
                
                # Detect anomalies section
                if 'Key Observations' in line or 'Anomalies' in line:
                    print(f"  -> Found anomalies section")
                    in_anomalies = True
                    in_kpi_section = False
                    continue
                
                # Collect KPI data lines
                if in_kpi_section and '%' in line and not 'Rapport' in line:
                    print(f"  -> Adding to kpi_data")
                    kpi_data.append(line)
                
                # Collect anomaly lines
                elif in_anomalies and line.startswith('-'):
                    print(f"  -> Adding to anomalies")
                    anomaly_text = line[1:].strip()
                    if anomaly_text:
                        anomalies.append(anomaly_text)
            
            print(f"\nTotal KPI lines collected: {len(kpi_data)}")
            print(f"Total anomalies collected: {len(anomalies)}")
            
            # === BUILD KPI TABLE ===
            if kpi_data:
                kpi_table_data = [['KPI Name', 'Previous Week (PW)', 'Actual (ACT)', 'Change (WOW)']]
                
                for idx, kpi_line in enumerate(kpi_data):
                    print(f"\n--- Processing KPI line {idx}: ---")
                    print(f"Full line: {kpi_line}")
                    
                    try:
                        # Extract WOW percentage
                        wow_match = re.search(r'([▲▼→]?)([+\-]?)(\d+\.\d+)%', kpi_line)
                        if not wow_match:
                            print(f"ERROR: No WOW match found")
                            continue
                        
                        print(f"WOW match groups: {wow_match.groups()}")
                        
                        wow_symbol = wow_match.group(1) if wow_match.group(1) else '→'
                        wow_val = f"{wow_match.group(3)}%"
                        print(f"WOW symbol: '{wow_symbol}', WOW value: {wow_val}")
                        
                        # Remove the percentage part to work with remaining data
                        line_without_wow = kpi_line[:wow_match.start()]
                        print(f"Line without WOW: '{line_without_wow}'")
                        
                        # Find all numbers in the line
                        numbers = re.findall(r'[\d,]+', line_without_wow)
                        print(f"Numbers found: {numbers}")
                        
                        if len(numbers) >= 2:
                            pw_val = numbers[-2]
                            act_val = numbers[-1]
                            print(f"PW: {pw_val}, ACT: {act_val}")
                        else:
                            print(f"ERROR: Only {len(numbers)} numbers found, need at least 2")
                            pw_val = "N/A"
                            act_val = "N/A"
                        
                        # Extract KPI name
                        first_num_match = re.search(r'\d', kpi_line)
                        if first_num_match:
                            kpi_name = kpi_line[:first_num_match.start()].strip()
                            print(f"KPI name: '{kpi_name}'")
                        else:
                            print(f"ERROR: No number found in line")
                            kpi_name = "Unknown"
                        
                        # Add row to table
                        wow_display = f"{wow_symbol} {wow_val}"
                        print(f"Adding row: {kpi_name} | {pw_val} | {act_val} | {wow_display}")
                        
                        kpi_table_data.append([
                            Paragraph(kpi_name, self.styles['InfoText']),
                            Paragraph(str(pw_val), self.styles['InfoText']),
                            Paragraph(str(act_val), self.styles['InfoText']),
                            Paragraph(wow_display, self.styles['InfoText'])
                        ])
                    
                    except Exception as e:
                        print(f"ERROR parsing KPI line: {e}")
                        import traceback
                        traceback.print_exc()
                        continue
                
                print(f"\nTotal rows in table: {len(kpi_table_data)}")
                
                # Create table
                if len(kpi_table_data) > 1:
                    print(f"Creating table with {len(kpi_table_data)} rows")
                    kpi_table = Table(kpi_table_data, colWidths=[2.3*inch, 1.5*inch, 1.5*inch, 1.0*inch])
                    kpi_table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#065f46')),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                        ('FONTSIZE', (0, 0), (-1, -1), 9),
                        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ecfdf5')]),
                        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#d1fae5')),
                        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                        ('TOPPADDING', (0, 0), (-1, -1), 6),
                        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                    ]))
                    
                    self.story.append(kpi_table)
                    self.story.append(Spacer(1, 15))
                    print("Table added to story")
                else:
                    print("ERROR: Table has no data rows")
            else:
                print("ERROR: No KPI data collected")
            
            # === ANOMALIES SECTION ===
            if anomalies:
                print(f"\nAdding {len(anomalies)} anomalies")
                anomaly_header = [["Key Observations", f"{len(anomalies)} Item(s)"]]
                anomaly_header_table = Table(anomaly_header, colWidths=[4.5*inch, 1.5*inch])
                anomaly_header_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#d97706')),
                    ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
                    ('ALIGN', (0, 0), (0, 0), 'LEFT'),
                    ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
                    ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 11),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ('TOPPADDING', (0, 0), (-1, -1), 8),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                    ('LEFTPADDING', (0, 0), (-1, -1), 10),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 10),
                ]))
                self.story.append(anomaly_header_table)
                self.story.append(Spacer(1, 8))
                
                anomaly_data = []
                for i, anomaly in enumerate(anomalies[:15], 1):
                    anomaly_text = anomaly[:75] + "..." if len(anomaly) > 75 else anomaly
                    anomaly_data.append([f"{i}.", Paragraph(anomaly_text, self.styles['InfoText'])])
                
                if len(anomalies) > 15:
                    anomaly_data.append(["...", Paragraph(f"+ {len(anomalies) - 15} more observations", 
                                                        self.styles['WarningText'])])
                
                anomaly_table = Table(anomaly_data, colWidths=[0.4*inch, 5.6*inch])
                anomaly_table.setStyle(TableStyle([
                    ('ALIGN', (0, 0), (0, -1), 'CENTER'),
                    ('ALIGN', (1, 0), (1, -1), 'LEFT'),
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                    ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 9),
                    ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#fffbeb')]),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#fbbf24')),
                    ('TOPPADDING', (0, 0), (-1, -1), 6),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                    ('LEFTPADDING', (0, 0), (-1, -1), 6),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                ]))
                self.story.append(anomaly_table)
            
            self.story.append(Spacer(1, 20))
            print("="*80)
            print("DEBUG add_commercial_summary END - SUCCESS")
            print("="*80 + "\n")
        
        except Exception as e:
            print("="*80)
            print(f"ERROR in commercial summary: {e}")
            import traceback
            traceback.print_exc()
            print("="*80 + "\n")
            self.story.append(Paragraph("Unable to process commercial data", self.styles['WarningText']))
            self.story.append(Spacer(1, 20))

    
    def add_workflow_status(self, workflow_status):
        """Ajoute le statut des workflows Informatica avec formatage amélioré."""
        self.story.append(Paragraph("⚙️ Informatica Workflow Status", self.styles['SectionHeader']))
        
        if "Erreur SSH" in workflow_status or "Erreur lors" in workflow_status:
            self.story.append(Paragraph(workflow_status, self.styles['ErrorText']))
        else:
            # Parser la sortie du workflow et formater comme données structurées
            workflow_lines = [line.strip() for line in workflow_status.split('\n') if line.strip()]
            
            if workflow_lines:
                # Chercher les blocs de workflow
                workflow_data = []
                current_workflow = None

                for line in workflow_lines:
                    # Ignorer les lignes de séparation
                    if line.startswith('=') or line.startswith('-'):
                        continue

                    # Détecter les en-têtes de workflow
                    if line.lower().startswith('etat workflow'):
                        # Sauvegarder le workflow précédent avant de commencer un nouveau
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
                                
                # Ajouter le dernier workflow
                if current_workflow:
                    workflow_data.append(current_workflow)
                
                # Créer un tableau pour chaque workflow
                for workflow in workflow_data:
                    # En-tête de workflow
                    workflow_title = workflow.get('title', 'Workflow Status')
                    self.story.append(Paragraph(workflow_title, self.styles['SubSection']))
                    
                    # Créer un tableau d'informations du workflow
                    wf_info = [['Property', 'Value']]
                    
                    if 'name' in workflow:
                        wf_info.append(['Workflow Name', workflow['name']])
                    
                    if 'status' in workflow:
                        status = workflow['status']
                        status_icon = "✅" if status.lower() == 'succeeded' else "❌" if 'failed' in status.lower() else "⚠️"
                        wf_info.append(['Status', f"{status_icon} {status}"])
                    
                    if 'start' in workflow:
                        wf_info.append(['Start Time', workflow['start']])
                    
                    if 'end' in workflow:
                        wf_info.append(['End Time', workflow['end']])
                    
                    # Ajouter tout détail supplémentaire
                    for detail in workflow.get('details', []):
                        if detail and not detail.startswith('='):
                            wf_info.append(['Info', detail])
                    
                    wf_table = Table(wf_info, colWidths=[2*inch, 4*inch])
                    wf_table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e40af')),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                        ('FONTSIZE', (0, 0), (-1, -1), 9),
                        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#eff6ff')]),
                        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bfdbfe')),
                        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                        ('TOPPADDING', (0, 0), (-1, -1), 6),
                    ]))
                    
                    self.story.append(wf_table)
                    self.story.append(Spacer(1, 15))
                
                # Si aucun workflow structuré n'est trouvé, montrer la sortie brute de manière plus propre
                if not workflow_data:
                    self.story.append(Paragraph("Workflow Output:", self.styles['SubSection']))
                    
                    for line in workflow_lines[:15]:  # Limiter aux 15 premières lignes
                        if any(keyword in line.lower() for keyword in ['succeeded', 'completed', 'success']):
                            self.story.append(Paragraph(f"✅ {line}", self.styles['SuccessText']))
                        elif any(keyword in line.lower() for keyword in ['failed', 'error', 'exception']):
                            self.story.append(Paragraph(f"❌ {line}", self.styles['ErrorText']))
                        elif any(keyword in line.lower() for keyword in ['warning', 'skip']):
                            self.story.append(Paragraph(f"⚠️ {line}", self.styles['WarningText']))
                        else:
                            # Nettoyer le formatage de ligne
                            clean_line = line.replace('nn ', '').strip()
                            if clean_line:
                                self.story.append(Paragraph(f"• {clean_line}", self.styles['InfoText']))
        
        self.story.append(Spacer(1, 20))
    
    def add_etl_failed_tasks(self, etl_failed_tasks):
        """Ajoute la section des tâches ETL échouées avec un design Tableau-inspiré."""
        self.story.append(Paragraph("🔧 ETL Failed Tasks", self.styles['SectionHeader']))
        
        if etl_failed_tasks.empty:
            self.story.append(Paragraph("✅ No ETL failed tasks detected for today.", self.styles['SuccessText']))
        else:
            # Résumé avec style amélioré
            failed_count = len(etl_failed_tasks)
            summary_text = f"❌ <b>{failed_count}</b> ETL task(s) failed today"
            self.story.append(Paragraph(summary_text, self.styles['ErrorText']))
            self.story.append(Spacer(1, 12))
            
            # Préparer les données du tableau
            table_data = [['Task/Process', 'Start Time', 'Error Code', 'Status']]
            
            for index, row in etl_failed_tasks.iterrows():
                task_name = str(row.get('TGT_TBL_DESC', 'Unknown'))
                start_time = str(row.get('START_DATE', 'Unknown'))
                error_code = str(row.get('Error_Code', row.get('ERROR_CODE', 'Unknown')))
                
                # Limiter la longueur du nom de la tâche
                if len(task_name) > 35:
                    task_name = task_name[:32] + "..."
                
                # Formater la date
                try:
                    if start_time != 'Unknown' and len(start_time) > 19:
                        start_time = start_time[:19]
                except:
                    pass
                
                status = "Failed" if error_code not in ['0', 'Unknown'] else "Error"
                table_data.append([task_name, start_time, error_code, status])
            
            # Créer le tableau avec design Tableau
            etl_table = Table(table_data, colWidths=[2.5*inch, 1.8*inch, 1*inch, 0.7*inch])
            etl_table.setStyle(TableStyle([
                # En-tête : dégradé rouge foncé
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#8b0000')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                
                # Corps du tableau
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                
                # Alternance de couleurs avec nuances plus élégantes
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [
                    colors.white,
                    colors.HexColor('#fff5f5')
                ]),
                
                # Grille raffinée
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e5e7eb')),
                ('LINEABOVE', (0, 0), (-1, 0), 2, colors.HexColor('#8b0000')),
                ('LINEBELOW', (0, -1), (-1, -1), 2, colors.HexColor('#8b0000')),
                
                # Alignement et padding
                ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('LEFTPADDING', (0, 0), (-1, -1), 8),
                ('RIGHTPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 7),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
                
                # Surlignade douce pour la colonne Status
                ('BACKGROUND', (3, 1), (3, -1), colors.HexColor('#fef2f2')),
            ]))
            
            self.story.append(etl_table)
            self.story.append(Spacer(1, 12))
            
           
    
    def add_footer_info(self):
        """Ajoute le pied de page avec les informations de génération."""
        footer_table = Table([
            [f"Report generated on {datetime.now().strftime('%d/%m/%Y at %H:%M')}", 
             "Automated Daily Check "]
        ], colWidths=[3*inch, 3*inch])
        
        footer_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f3f4f6')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#6b7280')),
            ('ALIGN', (0, 0), (0, 0), 'LEFT'),
            ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('PADDING', (0, 0), (-1, -1), 6),
            ('LINEBELOW', (0, 0), (-1, -1), 1, colors.HexColor('#d1d5db')),
        ]))
        
        self.story.append(footer_table)
    
    def _clean_pdf_text(self, text):
        """Nettoie le texte pour l'affichage PDF (version standard avec limitation)."""
        if not text:
            return text
        
        # Supprimer les caractères parasites
        cleaned = text.replace('nn ', ' ').replace('nn\n', '\n').replace('nn', ' ')
        
        # Supprimer les caractères de contrôle
        cleaned = re.sub(r'[\x00-\x1f\x7f-\x9f]', ' ', cleaned)
        
        # Normaliser les espacements
        cleaned = re.sub(r'\s+', ' ', cleaned)
        cleaned = re.sub(r'\n\s+', '\n', cleaned)
        
        # Remplacer les caractères spéciaux problématiques
        cleaned = cleaned.replace('ä', 'a').replace('Ä', 'A')
        
        # Limiter la longueur pour éviter les débordements (sauf pour les détails complets)
        if len(cleaned) > 500:
            cleaned = cleaned[:497] + "..."
        
        return cleaned.strip()
    
    def _clean_pdf_text_full(self, text):
        """Nettoie le texte pour l'affichage PDF sans limitation de longueur."""
        if not text:
            return text
        
        # Supprimer les caractères parasites
        cleaned = text.replace('nn ', ' ').replace('nn\n', '\n').replace('nn', ' ')
        
        # Supprimer les caractères de contrôle
        cleaned = re.sub(r'[\x00-\x1f\x7f-\x9f]', ' ', cleaned)
        
        # Normaliser les espacements
        cleaned = re.sub(r'\s+', ' ', cleaned)
        cleaned = re.sub(r'\n\s+', '\n', cleaned)
        
        # Remplacer les caractères spéciaux problématiques
        cleaned = cleaned.replace('ä', 'a').replace('Ä', 'A')
        
        return cleaned.strip()
    
    def _add_file_error_details(self, message):
        """Ajoute les détails spécifiques aux erreurs de fichiers."""
        # Extraire le nombre de fichiers
        file_count_match = re.search(r'(\d+)\s+fichier\(s\)\s+en\s+erreur', message)
        if file_count_match:
            file_count = file_count_match.group(1)
            count_para = Paragraph(f"Files in Error: {file_count} fichier(s)", self.styles['ErrorText'])
            self.story.append(count_para)
            self.story.append(Spacer(1, 5))
        
        # Extraire et afficher tous les fichiers
        file_patterns = [
            r'([A-Z_]+\d{8}_\d{4,6}\.\w+)',  # Pattern principal
            r'- ([^\n]+\.txt)',  # Fichiers avec tiret
            r'• ([^\n]+\.\w+)'  # Fichiers avec puces
        ]
        
        all_files = []
        for pattern in file_patterns:
            files = re.findall(pattern, message)
            all_files.extend(files)
        
        # Supprimer les doublons tout en préservant l'ordre
        unique_files = []
        seen = set()
        for f in all_files:
            if f not in seen:
                unique_files.append(f)
                seen.add(f)
        
        if unique_files:
            self.story.append(Paragraph("File List (Complete):", self.styles['WarningText']))
            
            # Créer un tableau avec tous les fichiers
            files_data = []
            for i, filename in enumerate(unique_files, 1):
                files_data.append([f"{i}.", filename])
            
            files_table = Table(files_data, colWidths=[0.5*inch, 5.5*inch])
            files_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
                ('ALIGN', (1, 0), (1, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('LEFTPADDING', (0, 0), (-1, -1), 5),
                ('RIGHTPADDING', (0, 0), (-1, -1), 5),
                ('TOPPADDING', (0, 0), (-1, -1), 2),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
                ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#fef2f2')]),
            ]))
            
            self.story.append(files_table)
            self.story.append(Spacer(1, 10))
        
        # Extraire le chemin du log
        log_patterns = [
            r'Log[:\s]+([^\n]+\.log)',
            r'📁\s*Log[:\s]*([^\n]+\.log)'
        ]
        
        log_path = None
        for pattern in log_patterns:
            log_match = re.search(pattern, message)
            if log_match:
                log_path = log_match.group(1).strip()
                break
        
        if log_path:
            log_para = Paragraph(f"Log File: {log_path}", self.styles['InfoText'])
            self.story.append(log_para)
            self.story.append(Spacer(1, 5))
    
    def _split_long_message(self, message):
        """Divise un long message en sections plus gérables."""
        sections = []
        
        # Diviser par lignes et regrouper par sections logiques
        lines = message.split('\n')
        current_section = []
        current_title = "Error Details"
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Détecter les nouvelles sections potentielles
            if any(keyword in line.lower() for keyword in ['log:', 'file:', 'error:', 'warning:']):
                if current_section:
                    sections.append((current_title, '\n'.join(current_section)))
                    current_section = []
                    current_title = "Additional Information"
            
            current_section.append(line)
            
            # Si la section devient trop longue, la fermer
            if len('\n'.join(current_section)) > 800:
                sections.append((current_title, '\n'.join(current_section)))
                current_section = []
                current_title = "Continued..."
        
        # Ajouter la dernière section
        if current_section:
            sections.append((current_title, '\n'.join(current_section)))
        
        return sections
    
    def _add_error_card(self, error_number, error_key, folder, entries):
        """Ajoute une card moderne pour chaque type d'erreur."""
        # === CARD HEADER ===
        severity_icon = "🔴" if len(entries) > 2 else "🟠" if len(entries) > 1 else "🟡"
        severity_text = "CRITICAL" if len(entries) > 2 else "WARNING" if len(entries) > 1 else "INFO"
        severity_color = colors.HexColor('#dc2626') if len(entries) > 2 else colors.HexColor('#ea580c') if len(entries) > 1 else colors.HexColor('#16a34a')
        
        # Header avec badge de sévérité
        header_data = [[
            f"{severity_icon} ERROR #{error_number:02d}",
            severity_text,
            f"{len(entries)} occurrence(s)"
        ]]
        
        header_table = Table(header_data, colWidths=[2.5*inch, 1.5*inch, 2*inch])
        header_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), severity_color),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
            ('ALIGN', (0, 0), (0, 0), 'LEFT'),
            ('ALIGN', (1, 0), (1, 0), 'CENTER'),
            ('ALIGN', (2, 0), (2, 0), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (0, 0), 12),
            ('FONTSIZE', (1, 0), (-1, -1), 10),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 12),
            ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ]))
        
        self.story.append(header_table)
        
        # === ERROR INFO PANEL ===
        clean_key = self._clean_pdf_text_full(error_key)
        info_data = [
            ["📁 Source", folder],
            ["🔍 Error Type", clean_key.replace(f"[{folder}]", "").strip()],
            ["🕰️ First Seen", entries[0][0] if entries else "N/A"],
            ["🕰️ Last Seen", entries[-1][0] if entries else "N/A"]
        ]
        
        info_table = Table(info_data, colWidths=[1.2*inch, 4.8*inch])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f1f5f9')),
            ('BACKGROUND', (1, 0), (1, -1), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        self.story.append(info_table)
        self.story.append(Spacer(1, 10))
        
        # === OCCURRENCES TIMELINE ===
        self._add_occurrences_timeline(entries)
        
        # === LATEST OCCURRENCE DETAILS ===
        if entries:
            latest_hour, latest_message = entries[-1]
            self._add_latest_occurrence_details(latest_hour, latest_message)
        
        # === CARD FOOTER/SEPARATOR ===
        if error_number > 1:  # Pas de séparateur pour la première erreur
            footer_table = Table([[""]], colWidths=[6*inch])
            footer_table.setStyle(TableStyle([
                ('LINEBELOW', (0, 0), (-1, -1), 2, colors.HexColor('#e2e8f0')),
            ]))
            self.story.append(Spacer(1, 15))
            self.story.append(footer_table)
        
        self.story.append(Spacer(1, 20))
    
    def _add_occurrences_timeline(self, entries):
        """Affiche une timeline compacte de toutes les occurrences."""
        if not entries:
            return
        
        # === TIMELINE HEADER ===
        timeline_header = [[f"⏱️ OCCURRENCES TIMELINE ({len(entries)} total)", "All Times"]]
        timeline_header_table = Table(timeline_header, colWidths=[4*inch, 2*inch])
        timeline_header_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#6366f1')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
            ('ALIGN', (0, 0), (0, 0), 'LEFT'),
            ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ]))
        
        self.story.append(timeline_header_table)
        
        # === TIMELINE CONTENT ===
        # Grouper les heures par périodes si beaucoup d'occurrences
        hours = [entry[0] for entry in entries]
        
        if len(hours) <= 10:
            # Afficher toutes les heures si peu d'occurrences
            hours_display = " | ".join(hours)
        else:
            # Afficher un résumé si trop d'occurrences
            hours_display = f"{hours[0]} → {hours[-1]} (every occurrence listed in logs)"
        
        timeline_data = [[
            "🕐 Times:",
            hours_display
        ]]
        
        timeline_table = Table(timeline_data, colWidths=[1*inch, 5*inch])
        timeline_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e0e7ff')),
            ('BACKGROUND', (1, 0), (1, -1), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#c7d2fe')),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ]))
        
        self.story.append(timeline_table)
        self.story.append(Spacer(1, 10))
    
    def _add_latest_occurrence_details(self, hour, message):
        """Affiche les détails de la dernière occurrence uniquement."""
        # === LATEST OCCURRENCE HEADER ===
        latest_header = [[f"🔍 LATEST OCCURRENCE DETAILS", f"⏰ {hour}"]]
        latest_header_table = Table(latest_header, colWidths=[4*inch, 2*inch])
        latest_header_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#dc2626')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
            ('ALIGN', (0, 0), (0, 0), 'LEFT'),
            ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ]))
        
        self.story.append(latest_header_table)
        
        # === MESSAGE CONTENT ===
        clean_message = self._clean_pdf_text_full(message)
        
        if "fichier(s) en erreur" in clean_message.lower():
            self._add_modern_file_error_details(clean_message)
        else:
            # Autres types d'erreurs avec design amélioré
            self._add_modern_generic_error(clean_message)
        
        self.story.append(Spacer(1, 12))
    
    def _add_modern_file_error_details(self, message):
        """Version moderne de l'affichage des erreurs de fichiers."""
        # === FILE COUNT BADGE ===
        file_count_match = re.search(r'(\d+)\s+fichier\(s\)\s+en\s+erreur', message)
        if file_count_match:
            file_count = int(file_count_match.group(1))
            
            # Badge colorisé basé sur le nombre
            badge_color = colors.HexColor('#dc2626') if file_count > 10 else colors.HexColor('#ea580c') if file_count > 5 else colors.HexColor('#eab308')
            badge_icon = "🚨" if file_count > 10 else "⚠️" if file_count > 5 else "🟡"
            
            count_data = [[f"{badge_icon} {file_count} FILES IN ERROR"]]
            count_table = Table(count_data, colWidths=[6*inch])
            count_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), badge_color),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 11),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
            ]))
            
            self.story.append(count_table)
            self.story.append(Spacer(1, 8))
        
        # === FILES LIST WITH MODERN STYLING ===
        # Extraction améliorée pour les emails FileWatcher
        all_files = []
        
        # Pattern 1: Fichiers listés ligne par ligne (comme dans l'exemple)
        lines = message.split('\n')
        for line in lines:
            line = line.strip()
            # Chercher les fichiers .txt directement
            if line.endswith('.txt') and not line.startswith('Log'):
                # Nettoyer la ligne (supprimer les préfixes comme '- ' ou '• ')
                clean_filename = re.sub(r'^[\-•\s]+', '', line)
                if clean_filename and clean_filename.endswith('.txt'):
                    all_files.append(clean_filename)
        
        # Pattern 2: Fallback pour autres formats
        if not all_files:
            file_patterns = [
                r'([A-Z_]+\d{8}_\d{4,6}\.\w+)',
                r'- ([^\n]+\.txt)',
                r'• ([^\n]+\.\w+)'
            ]
            
            for pattern in file_patterns:
                files = re.findall(pattern, message)
                all_files.extend(files)
        
        # Supprimer les doublons en préservant l'ordre
        unique_files = []
        seen = set()
        for f in all_files:
            if f not in seen:
                unique_files.append(f)
                seen.add(f)
        
        if unique_files:
            # Header de la liste des fichiers
            files_header = [["📄 AFFECTED FILES", f"Total: {len(unique_files)} files"]]
            files_header_table = Table(files_header, colWidths=[4*inch, 2*inch])
            files_header_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#1e40af')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
                ('ALIGN', (0, 0), (0, 0), 'LEFT'),
                ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('LEFTPADDING', (0, 0), (-1, -1), 10),
                ('RIGHTPADDING', (0, 0), (-1, -1), 10),
            ]))
            
            self.story.append(files_header_table)
            
            # Traitement intelligent des listes longues
            display_files = unique_files[:50]  # Limiter à 50 fichiers pour éviter le débordement
            has_more = len(unique_files) > 50
            
            # Liste des fichiers avec grid moderne
            files_data = []
            for i, filename in enumerate(display_files, 1):
                status_icon = "📄" if ".txt" in filename else "📁" if ".log" in filename else "📄"
                # Tronquer le nom si trop long
                display_name = filename if len(filename) <= 45 else filename[:42] + "..."
                files_data.append([f"{i:02d}.", status_icon, display_name])
            
            # Ajouter une ligne "..." si plus de fichiers
            if has_more:
                files_data.append(["...", "📜", f"+ {len(unique_files) - 50} more files (see log for complete list)"])
            
            files_table = Table(files_data, colWidths=[0.4*inch, 0.3*inch, 5.3*inch])
            files_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
                ('ALIGN', (1, 0), (1, -1), 'CENTER'),
                ('ALIGN', (2, 0), (2, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (1, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (0, -1), 8),
                ('FONTSIZE', (1, 0), (-1, -1), 9),
                ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#6b7280')),
                ('LEFTPADDING', (0, 0), (-1, -1), 5),
                ('RIGHTPADDING', (0, 0), (-1, -1), 5),
                ('TOPPADDING', (0, 0), (-1, -1), 3),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
                ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
            ]))
            
            self.story.append(files_table)
        
        # === LOG FILE INFO SECTION ===
        # Améliorer la détection du fichier log
        log_patterns = [
            r'Log\s*file[:\s]+([^\n]+\.log)',
            r'Log[:\s]+([^\n]+\.log)',
            r'📁\s*Log[:\s]*([^\n]+\.log)',
            r'/[^\s]+\.log'  # Chemins absolus vers fichiers log
        ]
        
        log_path = None
        for pattern in log_patterns:
            log_match = re.search(pattern, message, re.IGNORECASE)
            if log_match:
                if pattern == r'/[^\s]+\.log':  # Pour les chemins absolus
                    log_path = log_match.group(0).strip()
                else:
                    log_path = log_match.group(1).strip()
                break
        
        if log_path:
            self.story.append(Spacer(1, 15))
            
            # Header spécial pour le log file
            log_header = [["📁 INVESTIGATION LOG FILE", "Click to investigate »"]]
            log_header_table = Table(log_header, colWidths=[4*inch, 2*inch])
            log_header_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#dc2626')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
                ('ALIGN', (0, 0), (0, 0), 'LEFT'),
                ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 11),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('LEFTPADDING', (0, 0), (-1, -1), 12),
                ('RIGHTPADDING', (0, 0), (-1, -1), 12),
            ]))
            
            self.story.append(log_header_table)
            
            # Contenu du log avec style spécial
            log_data = [["🔍 Full Path:", log_path]]
            log_table = Table(log_data, colWidths=[1.5*inch, 4.5*inch])
            log_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#1f2937')),
                ('BACKGROUND', (1, 0), (1, -1), colors.HexColor('#111827')),
                ('TEXTCOLOR', (0, 0), (0, -1), colors.white),
                ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#fbbf24')),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (1, 0), (1, -1), 'Courier-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#374151')),
                ('LEFTPADDING', (0, 0), (-1, -1), 10),
                ('RIGHTPADDING', (0, 0), (-1, -1), 10),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ]))
            
            self.story.append(log_table)
            
            # Note d'investigation
            note_data = [["🔍 Investigation Note: Check this log file for detailed error analysis and troubleshooting information."]]
            note_table = Table(note_data, colWidths=[6*inch])
            note_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f3f4f6')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#374151')),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('LEFTPADDING', (0, 0), (-1, -1), 10),
                ('RIGHTPADDING', (0, 0), (-1, -1), 10),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            
            self.story.append(note_table)
    
    def _add_modern_generic_error(self, message):
        """Affichage moderne pour les erreurs génériques."""
        # === MESSAGE PANEL ===
        if len(message) > 1000:
            sections = self._split_long_message(message)
            for section_title, section_content in sections:
                section_data = [[f"📝 {section_title}", section_content]]
                section_table = Table(section_data, colWidths=[1.5*inch, 4.5*inch])
                section_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#374151')),
                    ('BACKGROUND', (1, 0), (1, -1), colors.HexColor('#f9fafb')),
                    ('TEXTCOLOR', (0, 0), (0, -1), colors.white),
                    ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#374151')),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                    ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                    ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 0), (-1, -1), 9),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#d1d5db')),
                    ('LEFTPADDING', (0, 0), (-1, -1), 10),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 10),
                    ('TOPPADDING', (0, 0), (-1, -1), 8),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ]))
                
                self.story.append(section_table)
                self.story.append(Spacer(1, 5))
        else:
            message_data = [["📝 ERROR MESSAGE", message]]
            message_table = Table(message_data, colWidths=[1.5*inch, 4.5*inch])
            message_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#374151')),
                ('BACKGROUND', (1, 0), (1, -1), colors.HexColor('#f9fafb')),
                ('TEXTCOLOR', (0, 0), (0, -1), colors.white),
                ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#374151')),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#d1d5db')),
                ('LEFTPADDING', (0, 0), (-1, -1), 10),
                ('RIGHTPADDING', (0, 0), (-1, -1), 10),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ]))
            
            self.story.append(message_table)
    
    def _split_long_message(self, message, max_section_length=800):
        """Divise un long message en sections logiques pour un meilleur affichage."""
        if len(message) <= max_section_length:
            return [("FULL MESSAGE", message)]
        
        sections = []
        
        # Tentative de division par lignes logiques
        lines = message.split('\n')
        current_section = ""
        section_count = 1
        
        for line in lines:
            if len(current_section + line + '\n') > max_section_length and current_section:
                # Sauvegarder la section actuelle
                sections.append((f"SECTION {section_count}", current_section.strip()))
                current_section = line + '\n'
                section_count += 1
            else:
                current_section += line + '\n'
        
        # Ajouter la dernière section
        if current_section.strip():
            sections.append((f"SECTION {section_count}", current_section.strip()))
        
        return sections
    
    def build_pdf(self):
        """Génère le PDF final."""
        self.doc.build(self.story)
