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

def send_email_smtp(subject, body, to_recipients, attachment_path):
    import smtplib
    from email.mime.multipart import MIMEMultipart
    from email.mime.base import MIMEBase
    from email.mime.text import MIMEText
    from email import encoders
    import os

    sender_email = "FileWatcher@Djezzy.com"

    # === Compose the message ===
    msg = MIMEMultipart()
    msg["From"] = sender_email
    msg["To"] = ", ".join(to_recipients)
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    if attachment_path and os.path.exists(attachment_path):
        with open(attachment_path, "rb") as f:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header("Content-Disposition", f"attachment; filename={os.path.basename(attachment_path)}")
            msg.attach(part)

    try:
        # ✅ Use internal Exchange relay (no authentication)
        with smtplib.SMTP("mail.djezzy.dz", 25, timeout=30) as server:
            server.sendmail(sender_email, to_recipients, msg.as_string())

        print("✅ Email sent successfully via mail.djezzy.dz:25")
        return True

    except Exception as e:
        print(f"❌ Failed to send email: {e}")
        return False



def test_connections():
    """Test toutes les connexions nécessaires avant de commencer."""
    print("🔍 Test des connexions...")
    
    # Test Outlook (conservé pour les autres données, pas commercial)
   
    
    # Test Commercial Handler (remplace Outlook pour les données commerciales)
    commercial_handler = CommercialHandler()
    commercial_ok = commercial_handler.test_connection()
    
    # Test Teradata
    db_handler = DatabaseHandler()
    db_ok = db_handler.test_connection()
    
    # Test SSH/Informatica
    informatica_handler = InformaticaHandler()
    ssh_ok = informatica_handler.test_connection()
    
    # Test SSH/FileWatcher
    filewatcher_handler = FileWatcherLogHandler()
    fw_ssh_ok = filewatcher_handler.test_connection()
    
    # Test SSH/FileWatcher DMP
    filewatcher_dmp_handler = FileWatcherDMPLogHandler(**FILEWATCHER_DMP_SSH_CONFIG)
    success, msg, details = filewatcher_dmp_handler.test_connection()
    fw_dmp_ssh_ok = success
    print(f"    DMP FileWatcher: {msg} - {details}")
    
    # Test SSH/FileWatcher DMP
    filewatcher_dmp_ext_handler = FileWatcherDMPExtLogHandler(**FILEWATCHER_DMP_EXT_SSH_CONFIG)
    success, msg, details = filewatcher_dmp_handler.test_connection()
    fw_dmp_ext_ssh_ok = success
    print(f"    DMP FileWatcher: {msg} - {details}")

    # Résumé des tests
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


def main():
    """Fonction principale qui coordonne la génération du rapport."""
    print("🚀 Démarrage de la génération de rapport FileWatcher...")
    print(f"📅 Date du rapport : {datetime.now().strftime('%d/%m/%Y')}")
    print("=" * 60)
    
    # Test des connexions
    if not test_connections():
        return
    
    print("\n📧 Étape 1/5 : Récupération des données commerciales et analyse des logs FileWatcher...")
    # === ÉTAPE 1A: Récupération des données commerciales via Teradata ===
    commercial_handler = CommercialHandler()
    
    try:
        # Récupération des données commerciales depuis Teradata
        commercial_summary = commercial_handler.format_commercial_summary()
        print("✅ Données commerciales récupérées avec succès")
        print("🧾 DEBUG - Résumé commercial obtenu :\n", commercial_summary)

        
    except Exception as e:
        print(f"❌ Erreur lors de la récupération des données commerciales : {e}")
        commercial_summary = "❌ Erreur lors de la récupération des données commerciales"
    
    # === ÉTAPE 1B: Analyse des logs FileWatcher via SSH ===
    filewatcher_handler = FileWatcherLogHandler()
    
    try:
        # Analyse des logs FileWatcher
        alerts = filewatcher_handler.get_formatted_summary()
        print("✅ Logs FileWatcher analysés avec succès")
        
    except Exception as e:
        print(f"❌ Erreur lors de l'analyse des logs FileWatcher : {e}")
        alerts = {'missing_files': {}, 'missing_sequences': {}, 'load_errors': {}, 'other_alerts': {}}
    
    # === ÉTAPE 1C: Analyse des logs DMP FileWatcher via SSH ===
    filewatcher_dmp_handler = FileWatcherDMPLogHandler(**FILEWATCHER_DMP_SSH_CONFIG)
    
    try:
        # Analyse des logs DMP FileWatcher
        dmp_alerts = filewatcher_dmp_handler.get_formatted_summary()
        print("✅ Logs DMP FileWatcher analysés avec succès")
        
        # Fusionner les alertes DMP avec les alertes FileWatcher principales
        for category in ['missing_files', 'missing_sequences', 'load_errors', 'other_alerts']:
            alerts[category].update(dmp_alerts[category])
        
    except Exception as e:
        print(f"❌ Erreur lors de l'analyse des logs DMP FileWatcher : {e}")
    
    # === GÉNÉRATION DU RÉSUMÉ COMBINÉ ===
    try:
        
        print("✅ log dmp global généré avec succès")
        
    except Exception as e:
        print(f"❌ Erreur lors de la génération du résumé : {e}")

        # === ÉTAPE 1D: Analyse des logs DMP FileWatcher via SSH ===
    filewatcher_dmp_ext_handler = FileWatcherDMPExtLogHandler(**FILEWATCHER_DMP_EXT_SSH_CONFIG)
    
    try:
        # Analyse des logs DMP FileWatcher
        dmp_ext_alerts = filewatcher_dmp_ext_handler.get_formatted_summary()
        print("✅ Logs DMP FileWatcher analysés avec succès")
        
        # Fusionner les alertes DMP avec les alertes FileWatcher principales
        for category in ['missing_files', 'missing_sequences', 'load_errors', 'other_alerts']:
            alerts[category].update(dmp_ext_alerts[category])
        
    except Exception as e:
        print(f"❌ Erreur lors de l'analyse des logs DMP_EXT FileWatcher : {e}")
    
    # === GÉNÉRATION DU RÉSUMÉ COMBINÉ ===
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
    # === ÉTAPE 2: Récupération des données de base de données ===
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
    # === ÉTAPE 3: Récupération du statut des workflows Informatica ===
    informatica_handler = InformaticaHandler()
    
    try:
        workflow_status = informatica_handler.get_formatted_workflow_status()
        print("✅ Statut des workflows récupéré avec succès")
        
    except Exception as e:
        print(f"❌ Erreur lors de la récupération des workflows : {e}")
        workflow_status = f"❌ Erreur lors de la récupération : {str(e)}"
    
    print("\n📄 Étape 4/5 : Génération du rapport PDF...")
    # === ÉTAPE 4: Génération du rapport PDF ===
    try:
        pdf_gen = PDFReportGenerator(REPORT_FILE)
        
        # Construction du rapport
        pdf_gen.add_header()
        pdf_gen.add_summary_section(summary)
        
        # Métriques de base de données
        pdf_gen.add_database_metrics(
            db_data['gap_money'],
            db_data['gap_grossadd'], 
            db_data['database_storage']
        )
        
        # Résumé commercial
        pdf_gen.add_commercial_summary(commercial_summary)
        
        # Statut des workflows
        pdf_gen.add_workflow_status(workflow_status)
        
        # Tâches ETL échouées
        pdf_gen.add_etl_failed_tasks(db_data['etl_failed_tasks'])
        
        # Issues FileWatcher
        pdf_gen.add_filewatcher_issues(
            alerts['missing_files'],
            alerts['missing_sequences'],
            alerts['load_errors'], 
            alerts['other_alerts']
        )
        
        # Pied de page
        pdf_gen.add_footer_info()
        
        # Génération finale
        pdf_gen.build_pdf()
        
        print("✅ Rapport PDF généré avec succès")
        
    except Exception as e:
        print(f"❌ Erreur lors de la génération du PDF : {e}")
        return
    
    print("\n📊 Étape 5/5 : Résumé final...")
    # === ÉTAPE 5: Résumé final ===
    
    # Statistiques du rapport
    total_issues = len(alerts['missing_files']) + len(alerts['missing_sequences']) + len(alerts['load_errors'])
    
    print("=" * 60)
    print("📋 RÉSUMÉ DU RAPPORT")
    print("=" * 60)
    print(f"📁 Fichier généré : {os.path.abspath(REPORT_FILE)}")
    print(f"📏 Taille du fichier : {os.path.getsize(REPORT_FILE) / 1024:.1f} KB")
    print()
    print("🔢 STATISTIQUES:")
    
    # Séparer les statistiques par système FileWatcher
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
    
        # === ÉTAPE 6 : Envoi du rapport par email ===
    print("\n📨 Étape 6/6 : Envoi du rapport par email...")

    subject = f"Daily Check automatique - "
    body = (
    f"Bonjour,\n\n"
    f"Veuillez trouver ci-joint le daily check automatique du {datetime.now().strftime('%d/%m/%Y')}.\n"
    "Cordialement,\n"
)


    recipients = ["Abdelfettah.bentaleb@djezzy.dz"]

    success = send_email_smtp(subject, body, recipients, REPORT_FILE)
    if success:
        print("✅ Rapport envoyé par email avec succès.")
    else:
        print("❌ Échec de l’envoi du rapport par email.")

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
            
        elif arg == '--test-only':
            print("🔍 Mode test uniquement")
            test_connections()
            sys.exit(0)
            
        elif arg == '--version' or arg == '-v':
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