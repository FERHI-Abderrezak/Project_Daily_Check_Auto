"""
Gestionnaire Outlook pour l'application de génération de rapports FileWatcher
"""

import win32com.client
import re
from collections import defaultdict, Counter
from datetime import datetime

from config import OUTLOOK_FOLDERS, TODAY, COMMERCIAL_FOLDER, COMMERCIAL_SENDER, FILEWATCHER_SENDERS
from utils import extract_sequences, format_sequence_info, parse_table_block, detect_anomalies


class OutlookHandler:
    """Classe pour gérer les connexions Outlook et l'analyse des emails."""
    
    def __init__(self):
        self.outlook = win32com.client.Dispatch("Outlook.Application").GetNamespace("MAPI")
        self.inbox = self.outlook.GetDefaultFolder(6)
        
        # Structures de données pour stocker les alertes
        self.missing_files = {}
        self.missing_sequences = {}
        self.load_errors = defaultdict(list)
        self.other_alerts = Counter()
    
    def _clean_text(self, text):
        """Nettoie le texte des caractères parasites."""
        if not text:
            return text
        
        # Supprimer les caractères parasites courants
        cleaned = text.replace('nn ', ' ').replace('nn\n', '\n').replace('nn', ' ')
        
        # Supprimer les caractères de contrôle et espacements excessifs
        cleaned = re.sub(r'[\x00-\x1f\x7f-\x9f]', ' ', cleaned)
        cleaned = re.sub(r'\s+', ' ', cleaned)
        cleaned = re.sub(r'\n\s+', '\n', cleaned)
        
        # Supprimer les caractères spéciaux problématiques
        cleaned = cleaned.replace('ä', 'a').replace('Ä', 'A')
        
        return cleaned.strip()
    
    def _is_file_list_error(self, body):
        """Détermine si le corps contient une liste de fichiers en erreur."""
        # Vérifier si le corps contient plusieurs lignes avec des noms de fichiers
        lines = body.strip().split('\n')
        file_lines = 0
        
        for line in lines:
            line = line.strip()
            # Vérifier si la ligne ressemble à un nom de fichier (contient des extensions courantes)
            if re.search(r'\w+.*\.(csv|txt|dat|log)$', line, re.IGNORECASE):
                file_lines += 1
        
        # Si plus de 3 lignes ressemblent à des fichiers, c'est probablement une liste d'erreurs
        return file_lines >= 3
    
    def _extract_all_files_from_body(self, body):
        """Extrait tous les noms de fichiers du corps de l'email."""
        files = []
        lines = body.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            # Ignorer les lignes vides ou trop courtes
            if len(line) < 5:
                continue
                
            # Vérifier si la ligne est un nom de fichier
            if re.search(r'\w+.*\.(csv|txt|dat|log)$', line, re.IGNORECASE):
                # Nettoyer le nom du fichier (supprimer les espaces en trop, etc.)
                clean_filename = re.sub(r'^[\s\-\*•]+', '', line).strip()
                if clean_filename:
                    files.append(clean_filename)
        
        return files
    
    def _extract_error_pattern(self, filename):
        """Extrait un pattern d'erreur à partir d'un nom de fichier pour regrouper les erreurs similaires."""
        if not filename:
            return "Unknown"
        
        # Extraire le préfixe du fichier (avant la date/heure)
        # Exemple: INTERFACE_TRAFFIC_20250924_202634.csv -> INTERFACE_TRAFFIC
        pattern_match = re.match(r'^([A-Z_]+)', filename.upper())
        if pattern_match:
            base_pattern = pattern_match.group(1)
            
            # Si c'est un fichier INTERFACE_TRAFFIC, c'est un type spécifique
            if 'INTERFACE' in base_pattern:
                return "INTERFACE_TRAFFIC"
            elif 'CDR' in base_pattern:
                return "CDR_FILES"
            elif 'BILLING' in base_pattern:
                return "BILLING_FILES"
            else:
                return base_pattern
        
        # Fallback: utiliser l'extension
        if '.' in filename:
            extension = filename.split('.')[-1].upper()
            return f"FILES_{extension}"
        
        return "UNKNOWN_TYPE"
    
    def analyze_email(self, subject, body, source, received_time):
        """Analyse un email pour extraire les alertes FileWatcher."""
        key_prefix = f"[{source}]"
        heure_str = received_time.strftime("%H:%M")

        # --- Cas 1 : "Manque fichiers"
        if "manque fichiers" in subject.lower():
            dataset = re.search(r"Manque fichiers\s+(\w+)", subject, re.IGNORECASE)
            dataset_name = dataset.group(1) if dataset else "inconnu"

            match = re.search(r"Le nombre de fichiers.*?est\s+(\d+).*?(\d+)\s+pour\s+(.+)", body, re.DOTALL)
            if match:
                found, expected, dataset_body = int(match[1]), int(match[2]), match[3].strip()
                if expected > found:
                    key = f"{key_prefix} [{heure_str}] Manque fichiers pour {dataset_body}"
                    self.missing_files[key] = f"Trouvés : {found} / Attendus : {expected} ➤ Manquants : {expected - found}"

            # Séquences dans le même mail
            if "sequences suivantes" in body.lower():
                sequences = extract_sequences(body)
                if sequences:
                    key = f"{key_prefix} [{heure_str}] Séquences manquantes pour {dataset_name}"
                    self.missing_sequences[key] = format_sequence_info(sequences)
            return

        # --- Cas 2 : Séquences manquantes seules
        if "sequences suivantes" in body.lower():
            dataset_match = re.search(r"pour\s+(\w+)[\s:]", body)
            dataset = dataset_match.group(1) if dataset_match else "inconnu"
            sequences = extract_sequences(body)
            if sequences:
                key = f"{key_prefix} [{heure_str}] Séquences manquantes pour {dataset}"
                self.missing_sequences[key] = format_sequence_info(sequences)
            return

        # --- Cas 3 : Aucun fichier chargé
        if re.search(r"aucun fichier .* n'a ete charge", body, re.IGNORECASE):
            match = re.search(r"aucun fichier\s+(.*?)\s+n'a ete charge", body, re.IGNORECASE)
            dataset = match.group(1).strip() if match else "inconnu"
            key = f"{key_prefix} Aucun fichier chargé pour {dataset}"
            self.load_errors[key].append((heure_str, "⚠️ Aucun fichier détecté aujourd'hui"))
            return

        # --- Cas 4 : Fichiers échoués (format standard)
        if "Erreur lors de chargement du fichier" in body:
            fichiers = re.findall(r"(\w+_\d{8}_\d{4,6}\.\w+)", body)
            log_path = re.search(r"Log file:\s+([^\s]+\.log)", body)
            
            # Créer une clé spécifique basée sur le premier fichier ou le log pour identifier l'erreur unique
            error_identifier = ""
            if fichiers:
                # Utiliser le pattern du premier fichier pour identifier le type d'erreur
                first_file = fichiers[0]
                error_identifier = self._extract_error_pattern(first_file)
            elif log_path:
                error_identifier = log_path.group(1).split('/')[-1]  # Nom du fichier log
            else:
                error_identifier = "Générique"
            
            message = ""
            if fichiers:
                message += f"{len(fichiers)} fichier(s) en erreur:\n"
                for f in fichiers:
                    message += f"   - {f}\n"
            if log_path:
                message += f"   ↪️ Log: {log_path.group(1)}"
            
            key = f"{key_prefix} Fichiers échoués - {error_identifier}"
            self.load_errors[key].append((heure_str, message.strip()))
            return

        # --- Cas 4b : Erreur FileWatcher (format liste de fichiers)
        if "Erreur FileWatcher" in subject and self._is_file_list_error(body):
            # Extraire tous les fichiers listés dans le corps
            fichiers = self._extract_all_files_from_body(body)
            
            # Créer une clé spécifique basée sur le pattern des fichiers
            error_identifier = ""
            if fichiers:
                error_identifier = self._extract_error_pattern(fichiers[0])
                # Si tous les fichiers ont le même pattern de base, c'est la même erreur
                all_same_pattern = all(self._extract_error_pattern(f) == error_identifier for f in fichiers[:5])
                if not all_same_pattern:
                    error_identifier += f"_Mixed_{len(fichiers)}"
            else:
                error_identifier = "Liste_Fichiers"
            
            message = ""
            if fichiers:
                message += f"{len(fichiers)} fichier(s) en erreur:\n"
                for f in fichiers:
                    message += f"   - {f}\n"
            else:
                message = "Erreur de chargement détectée (détails dans le corps de l'email)"
            
            key = f"{key_prefix} Fichiers échoués - {error_identifier}"
            self.load_errors[key].append((heure_str, message.strip()))
            return

        # --- Cas 5 : Autres alertes
        self.other_alerts[f"{key_prefix} {subject}"] += 1
    
    def process_emails_by_sender(self):
        """Traite les emails FileWatcher par expéditeur spécifique."""
        print("📧 Traitement des emails par expéditeur...")
        
        # Parcourir tous les messages de la boîte de réception
        messages = self.inbox.Items
        messages.Sort("[ReceivedTime]", True)
        
        total_processed = 0
        for sender_email, source_name in FILEWATCHER_SENDERS.items():
            print(f"📬 Recherche d'emails de : {sender_email} -> {source_name}")
            count = 0
            
            for msg in messages:
                try:
                    received_time = msg.ReceivedTime
                    if received_time.date() != TODAY:
                        continue
                    
                    # Vérifier l'expéditeur
                    if hasattr(msg, 'SenderEmailAddress') and msg.SenderEmailAddress:
                        if msg.SenderEmailAddress.lower() == sender_email.lower():
                            subject = msg.Subject.strip()
                            body = msg.Body.strip()
                            self.analyze_email(subject, body, source_name, received_time)
                            count += 1
                            total_processed += 1
                except Exception as e:
                    print(f"⚠️ Erreur lors du traitement d'un mail de {sender_email} : {e}")
            
            print(f"✅ {count} emails traités pour {source_name}")
        
        print(f"📊 Total emails par expéditeur : {total_processed}")
    
    def process_filewatcher_emails(self):
        """Traite tous les emails FileWatcher pour aujourd'hui."""
        print("📧 Traitement des emails Outlook...")
        
        # 1. Traiter les emails par dossier (méthode existante)
        for folder_name in OUTLOOK_FOLDERS:
            try:
                folder = self.inbox.Folders(folder_name)
                messages = folder.Items
                messages.Sort("[ReceivedTime]", True)

                print(f"📁 Traitement du dossier : {folder_name}")
                count = 0
                
                for msg in messages:
                    try:
                        received_time = msg.ReceivedTime
                        if received_time.date() != TODAY:
                            break

                        subject = msg.Subject.strip()
                        body = msg.Body.strip()
                        self.analyze_email(subject, body, folder_name, received_time)
                        count += 1
                    except Exception as e:
                        print(f"⚠️ Erreur lors du traitement d'un mail : {e}")

                print(f"✅ {count} emails traités dans {folder_name}")
                
            except Exception as e:
                print(f"❌ Erreur d'accès au dossier {folder_name} : {e}")
        
        # 2. Traiter les emails par expéditeur spécifique
        self.process_emails_by_sender()
        
        # Statistiques finales
        total_issues = len(self.missing_files) + len(self.missing_sequences) + len(self.load_errors)
        print(f"📊 Résumé : {total_issues} problèmes détectés")
        print(f"   - {len(self.missing_files)} fichiers manquants")
        print(f"   - {len(self.missing_sequences)} séquences manquantes") 
        print(f"   - {len(self.load_errors)} erreurs de chargement")
    
    def get_daily_commercial_summary(self):
        """Récupère le résumé commercial quotidien."""
        print("📈 Récupération des données commerciales...")
        
        try:
            folder = self.inbox.Folders[COMMERCIAL_FOLDER]
            messages = folder.Items
            messages.Sort("[ReceivedTime]", True)
        except Exception as e:
            return f"❌ Erreur accès dossier Outlook : {e}\n\n"

        # Recherche du dernier email valide
        for msg in messages:
            if msg.SenderEmailAddress.lower() != COMMERCIAL_SENDER.lower():
                continue
            subject = msg.Subject
            if "Daily Commercial performance overview" not in subject:
                continue

            body = msg.Body
            dates, kpis = parse_table_block(body)
            if dates and kpis:
                today = dates[-1]
                output = f"📈 Rapport Daily Commercial – {today}\n"
                output += "-" * 60 + "\n"

                for kpi, values in kpis.items():
                    current_value = values[-1]
                    if current_value is not None:
                        output += f"{kpi} ➤ {current_value:,} DZD\n"

                output += "\n📌 Remarques :\n"
                for kpi, values in kpis.items():
                    note = detect_anomalies(kpi, values, dates)
                    if note:
                        output += f"- {note}\n"
                
                print("✅ Données commerciales récupérées avec succès")
                return output + "\n"
        
        print("⚠️ Aucun email commercial trouvé")
        return "⚠️ Aucun email Daily Commercial trouvé ou tableau manquant.\n\n"
    
    def get_all_alerts(self):
        """Retourne toutes les alertes collectées."""
        return {
            "missing_files": dict(self.missing_files),
            "missing_sequences": dict(self.missing_sequences), 
            "load_errors": dict(self.load_errors),
            "other_alerts": dict(self.other_alerts)
        }
    
    def reset_alerts(self):
        """Remet à zéro toutes les alertes."""
        self.missing_files.clear()
        self.missing_sequences.clear()
        self.load_errors.clear()
        self.other_alerts.clear()
    
    def test_connection(self):
        """Test la connexion Outlook."""
        try:
            # Essayer d'accéder à la boîte de réception
            inbox_name = self.inbox.Name
            folder_count = len(self.inbox.Folders)
            print(f"✅ Test de connexion Outlook réussi - Boîte : {inbox_name}, {folder_count} dossiers")
            return True
        except Exception as e:
            print(f"❌ Test de connexion Outlook échoué : {e}")
            return False