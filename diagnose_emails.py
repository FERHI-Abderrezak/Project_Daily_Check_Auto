#!/usr/bin/env python3
"""
Script de diagnostic pour identifier les emails FileWatcher avec erreurs
"""

import win32com.client
from datetime import datetime
import re

def diagnose_emails():
    """Diagnostic des emails présents aujourd'hui."""
    print("🔍 DIAGNOSTIC DES EMAILS FILEWATCHER")
    print("=" * 60)
    
    try:
        outlook = win32com.client.Dispatch("Outlook.Application").GetNamespace("MAPI")
        inbox = outlook.GetDefaultFolder(6)
        
        print(f"📅 Recherche d'emails pour: {datetime.now().strftime('%d/%m/%Y')}")
        print()
        
        # Parcourir tous les messages de la boîte de réception
        messages = inbox.Items
        messages.Sort("[ReceivedTime]", True)
        
        today = datetime.now().date()
        found_emails = 0
        filewatcher_emails = 0
        error_emails = 0
        
        print("📧 EMAILS TROUVÉS AUJOURD'HUI:")
        print("-" * 60)
        
        for msg in messages:
            try:
                received_time = msg.ReceivedTime
                if received_time.date() != today:
                    continue
                
                found_emails += 1
                subject = msg.Subject
                sender = getattr(msg, 'SenderEmailAddress', 'N/A')
                
                # Vérifier si c'est un email FileWatcher
                is_filewatcher = False
                if any(keyword in subject.lower() for keyword in ['filewatcher', 'erreur']):
                    is_filewatcher = True
                    filewatcher_emails += 1
                    
                    # Vérifier si c'est une erreur
                    if 'erreur' in subject.lower():
                        error_emails += 1
                        
                        print(f"🚨 EMAIL D'ERREUR TROUVÉ:")
                        print(f"   📬 Expéditeur: {sender}")
                        print(f"   📋 Sujet: {subject}")
                        print(f"   ⏰ Heure: {received_time.strftime('%H:%M:%S')}")
                        
                        # Examiner le corps pour les fichiers
                        body = msg.Body
                        lines = body.strip().split('\n')[:20]  # Premières 20 lignes
                        csv_files = 0
                        
                        for line in lines:
                            if '.csv' in line.lower():
                                csv_files += 1
                        
                        print(f"   📂 Fichiers CSV détectés dans le corps: {csv_files}")
                        
                        if csv_files > 0:
                            print(f"   📄 Extrait du corps:")
                            for i, line in enumerate(lines[:5]):
                                if line.strip():
                                    print(f"      {i+1}: {line.strip()[:80]}")
                        
                        print("-" * 40)
                
                # Limiter l'affichage général pour éviter le spam
                if found_emails <= 10 and not is_filewatcher:
                    print(f"📨 {received_time.strftime('%H:%M')} | {sender[:30]} | {subject[:50]}")
                
                if found_emails > 50:  # Limiter le nombre d'emails analysés
                    break
                    
            except Exception as e:
                continue
        
        print("\n" + "=" * 60)
        print("📊 RÉSUMÉ DU DIAGNOSTIC:")
        print(f"   • Total emails aujourd'hui: {found_emails}")
        print(f"   • Emails FileWatcher: {filewatcher_emails}")
        print(f"   • Emails d'erreur: {error_emails}")
        
        # Diagnostic des expéditeurs spécifiques
        print("\n🔍 RECHERCHE D'EXPÉDITEURS SPÉCIFIQUES:")
        target_senders = [
            "FileWatcher@Djezzy.com",
            "FileWatcher_DMP_EXT@Djezzy.com",
            "filewatcher@djezzy.com",
            "FileWatcher <FileWatcher@Djezzy.com>"
        ]
        
        messages = inbox.Items
        for target in target_senders:
            count = 0
            for msg in messages:
                try:
                    if msg.ReceivedTime.date() != today:
                        continue
                    sender = getattr(msg, 'SenderEmailAddress', '')
                    if target.lower() in sender.lower():
                        count += 1
                        if count == 1:  # Première occurrence
                            print(f"   ✅ {target}: {count} email(s)")
                            print(f"      📋 Exemple - Sujet: {msg.Subject}")
                except:
                    continue
            
            if count == 0:
                print(f"   ❌ {target}: 0 email")
        
        # Chercher dans les dossiers aussi
        print("\n📁 RECHERCHE DANS LES DOSSIERS:")
        folder_names = ["FileWatcher", "FileWatcher_DMP", "FileWatcher_ASN1", "Fast"]
        
        for folder_name in folder_names:
            try:
                folder = inbox.Folders(folder_name)
                folder_messages = folder.Items
                
                error_count = 0
                for msg in folder_messages:
                    try:
                        if msg.ReceivedTime.date() != today:
                            continue
                        if 'erreur' in msg.Subject.lower():
                            error_count += 1
                    except:
                        continue
                
                print(f"   📂 {folder_name}: {error_count} erreur(s) aujourd'hui")
                
            except Exception as e:
                print(f"   ❌ {folder_name}: Inaccessible ({e})")
        
    except Exception as e:
        print(f"❌ Erreur lors du diagnostic: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    diagnose_emails()