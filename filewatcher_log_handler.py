"""
Gestionnaire d'analyse des logs FileWatcher via SSH - FIXED VERSION
"""

import paramiko
import re
from datetime import datetime
from config import FILEWATCHER_SSH_CONFIG


class FileWatcherLogHandler:
    """Classe pour analyser les logs FileWatcher via SSH."""
    
    def __init__(self):
        self.ssh_config = FILEWATCHER_SSH_CONFIG
    
    def _clean_filewatcher_message(self, message):
        # Couper tout ce qui vient après "Cordialement"
        message = re.split(r'(?i)\bcordialement\b', message)[0]
        # Supprimer les lignes techniques de fin
        message = re.sub(r'=+\s*fin de l\'analyse\s*=+', '', message, flags=re.IGNORECASE)
        # Nettoyage final
        return message.strip()
   
    def test_connection(self):
        """Test la connexion SSH au serveur FileWatcher."""
        try:
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            ssh.connect(
                hostname=self.ssh_config["hostname"],
                username=self.ssh_config["username"],
                password=self.ssh_config["password"],
                timeout=30
            )
            
            # Test simple avec pwd
            stdin, stdout, stderr = ssh.exec_command("pwd")
            result = stdout.read().decode().strip()
            
            ssh.close()
            
            print(f"✅ Test de connexion FileWatcher SSH réussi - Répertoire : {result}")
            return True
            
        except Exception as e:
            print(f"❌ Test de connexion FileWatcher SSH échoué : {e}")
            return False
    
    def analyze_logs(self, date=None):
        """
        Exécute l'analyseur de logs FileWatcher et retourne les résultats structurés.
        """
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        
        try:
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            print(f"🔗 Connexion au serveur FileWatcher {self.ssh_config['hostname']}...")
            ssh.connect(
                hostname=self.ssh_config["hostname"],
                username=self.ssh_config["username"],
                password=self.ssh_config["password"],
                timeout=30
            )
            
            # Changer vers le répertoire des logs et exécuter l'analyseur
            log_dir = "/home/fast/FILEWATCHER/log"
            script_name = "log_analyser.sh"
            command = f"cd {log_dir} && ./{script_name} {date}"
            
            print(f"📊 Exécution de l'analyse des logs pour le {date}...")
            stdin, stdout, stderr = ssh.exec_command(command)
            
            # Lire la sortie complète
            output = stdout.read().decode('utf-8', errors='ignore')
            error_output = stderr.read().decode('utf-8', errors='ignore')
            
            ssh.close()
            
            if error_output:
                print(f"⚠️ Avertissements lors de l'analyse : {error_output}")
            
            # Parser la sortie
            parsed_results = self._parse_log_analysis(output)
            parsed_results['raw_output'] = output
            parsed_results['analysis_date'] = date
            
            print(f"✅ Analyse des logs FileWatcher terminée")
            return parsed_results
            
        except Exception as e:
            print(f"❌ Erreur lors de l'analyse des logs FileWatcher : {e}")
            return {
                'error': str(e),
                'missing_sequences': {},
                'missing_files': {},
                'load_errors': {},
                'filewatcher_errors': {},
                'analysis_date': date,
                'raw_output': ''
            }
    
    def _parse_log_analysis(self, output):
        """
        Parse la sortie de l'analyseur de logs et structure les données.
        FIXED: Gère correctement les sections ERREUR FILEWATCHER
        """
        results = {
            'missing_sequences': {},
            'missing_files': {},
            'load_errors': {},
            'filewatcher_errors': {},
            'file_loading_problems': {}
        }
        
        lines = output.split('\n')
        current_section = None
        current_data = {}
        
        for line in lines:
            line = line.strip()
            
            # Détecter les différents types de problèmes
            if '🔗 [SEQUENCES MANQUANTES]' in line:
                # Sauvegarder la section précédente si elle existe
                if current_data and current_section:
                    self._save_section(results, current_section, current_data)
                current_section = 'sequences'
                current_data = {}
                
            elif '📂 [MANQUE FICHIERS - NOMBRE INCORRECT]' in line:
                if current_data and current_section:
                    self._save_section(results, current_section, current_data)
                current_section = 'missing_files'
                current_data = {}
                
            elif re.search(r'📦\s*\[(?:PROBL[ÈE]ME|PROBLEME)\s+(?:DE\s+)?CHARGEMENT(?:\s+FICHIER)?\]', line, re.IGNORECASE):
                if current_data and current_section:
                    self._save_section(results, current_section, current_data)
                current_section = 'loading_problems'
                current_data = {}
                
            elif '⚠️' in line and '[ERREUR FILEWATCHER]' in line:
                if current_data and current_section:
                    self._save_section(results, current_section, current_data)
                current_section = 'filewatcher_errors'
                current_data = {'files': [], 'message': ''}
                
            # Parser les détails selon la section
            elif current_section == 'sequences':
                if line.startswith('Subject:'):
                    current_data['subject'] = line.replace('Subject:', '').strip()
                elif line.startswith('-> Total :'):
                    current_data['total'] = line.replace('-> Total :', '').strip()
                elif line.startswith('-> Première :'):
                    current_data['first'] = line.replace('-> Première :', '').strip()
                elif line.startswith('-> Dernière :'):
                    current_data['last'] = line.replace('-> Dernière :', '').strip()
                    
            elif current_section == 'missing_files':
                if line.startswith('Subject:'):
                    current_data['subject'] = line.replace('Subject:', '').strip()
                elif line.startswith('->'):
                    current_data['details'] = line.replace('->', '').strip()
                    
            elif current_section == 'loading_problems':
                if line.startswith('Subject:'):
                    current_data['subject'] = line.replace('Subject:', '').strip()
                    current_data['message'] = ""
                else:
                    # Garder absolument toutes les lignes
                    current_data['message'] += line + "\n"
                    
            elif current_section == 'filewatcher_errors':
                if line.startswith('Subject:'):
                    current_data['subject'] = line.replace('Subject:', '').strip()
                    
                elif line.startswith('Time:'):
                    # Capturer le timestamp mais ne pas l'ajouter aux fichiers
                    current_data['timestamp'] = line.replace('Time:', '').strip()
                    
                elif line.startswith('Log file:'):
                    current_data['log_file'] = line.replace('Log file:', '').strip()
                    
                elif line.lower().startswith('erreur lors') or line.lower().startswith('erreur de'):
                    # C'est la description de l'erreur, pas un fichier
                    current_data['message'] += line + "\n"
                    
                elif line and not line.startswith(('Subject:', 'Time:', 'Log file:', '---', '===', '====', 'Date d', 'Fichiers traités')):
                    # Tout le reste qui n'est pas un marqueur de section est considéré comme un fichier
                    # Exclure seulement les lignes qui sont clairement des messages d'erreur descriptifs
                    if not (line.startswith('Erreur') or line.startswith('⚠️') or line.startswith('📦') or line.startswith('🔗') or line.startswith('📂')):
                        current_data['files'].append(line)
        
        # Sauvegarder la dernière section
        if current_data and current_section:
            self._save_section(results, current_section, current_data)
        
        return results
    
    def _save_section(self, results, section, data):
        """Helper pour sauvegarder une section parsée"""
        if section == 'sequences':
            key = data.get('subject', 'Unknown')
            results['missing_sequences'][key] = data.copy()
            
        elif section == 'missing_files':
            key = data.get('subject', 'Unknown')
            results['missing_files'][key] = data.copy()
            
        elif section == 'loading_problems':
            key = data.get('subject', 'Unknown')
            results['file_loading_problems'][key] = data.copy()
            
        elif section == 'filewatcher_errors':
            key = f"{data.get('subject', 'Unknown')}_{len(results['filewatcher_errors'])}"
            results['filewatcher_errors'][key] = data.copy()
    
    def get_formatted_summary(self, date=None):
        """
        Retourne un résumé formaté compatible avec l'interface existante.
        FIXED: Affiche les erreurs FileWatcher même sans fichiers détectés
        """
        analysis = self.analyze_logs(date)
        
        if 'error' in analysis:
            return {
                'missing_files': {},
                'missing_sequences': {},
                'load_errors': {f"Erreur SSH FileWatcher": [f"Erreur de connexion : {analysis['error']}"]},
                'other_alerts': {}
            }
        
        formatted_summary = {
            'missing_files': {},
            'missing_sequences': {},
            'load_errors': {},
            'other_alerts': {}
        }
        
        # Traiter les séquences manquantes
        for subject, data in analysis['missing_sequences'].items():
            total = data.get('total', 'Unknown')
            first = data.get('first', 'Unknown')
            last = data.get('last', 'Unknown')
            
            dataset_name = subject.replace('Manque fichiers ', '').strip()
            if not dataset_name:
                dataset_name = subject
            
            key = f"[FileWatcher] [Current] Séquences manquantes pour {dataset_name}"
            message = f"Total: {total}, Première: {first}, Dernière: {last}"
            formatted_summary['missing_sequences'][key] = [message]
        
        # Traiter les fichiers manquants
        for subject, data in analysis['missing_files'].items():
            details = data.get('details', 'Nombre de fichiers incorrect')
            
            dataset_name = subject.replace('Manque fichiers ', '').strip()
            if not dataset_name:
                dataset_name = subject
            
            key = f"[FileWatcher] [Current] Manque fichiers pour {dataset_name}"
            formatted_summary['missing_files'][key] = [details]
        
        # Traiter les erreurs de chargement FileWatcher - FIXED VERSION
        for error_key, data in analysis['filewatcher_errors'].items():
            files = data.get('files', [])
            subject = data.get('subject', 'Unknown')
            message = data.get('message', '').strip()
            
            # FIXED: Afficher même si pas de fichiers détectés
            if not files and not message:
                continue  # Skip seulement si vraiment vide
            
            # Créer une clé détaillée
            key = f"[FileWatcher] [Current] {subject}"
            
            if files:
                # Si beaucoup de fichiers (plus de 20), grouper intelligemment
                if len(files) > 20:
                    # Détecter automatiquement les patterns dans les noms de fichiers
                    file_types = {}
                    for file in files:
                        # Extraire le préfixe avant le premier underscore ou date
                        # Ex: "BASIC_DEVICE_20251214..." -> "BASIC_DEVICE"
                        parts = file.split('_')
                        if len(parts) >= 2:
                            # Prendre les 2 premiers mots comme type (ex: BASIC_DEVICE, INTERFACE_TRAFFIC)
                            file_type = '_'.join(parts[:2]) if not parts[1].isdigit() else parts[0]
                        else:
                            file_type = parts[0] if parts else 'OTHER'
                        
                        if file_type not in file_types:
                            file_types[file_type] = []
                        file_types[file_type].append(file)
                    
                    # Créer des entrées séparées pour chaque type détecté
                    for file_type, file_list in file_types.items():
                        type_key = f"[FileWatcher] [Current] Erreur chargement {file_type}"
                        
                        if len(file_list) <= 10:
                            file_summary = f"{len(file_list)} fichiers échoués: " + ", ".join(file_list)
                        else:
                            file_summary = f"{len(file_list)} fichiers échoués: " + ", ".join(file_list[:8]) + f"... et {len(file_list)-8} autres"
                        
                        formatted_summary['load_errors'][type_key] = [file_summary]
                else:
                    # Pour peu de fichiers, les lister tous
                    file_list_str = f"Fichiers échoués ({len(files)}): " + ", ".join(files)
                    formatted_summary['load_errors'][key] = [file_list_str]
            else:
                # Pas de fichiers détectés mais il y a un message
                formatted_summary['load_errors'][key] = [message if message else "Erreur de chargement (détails non disponibles)"]
        
        # Traiter les problèmes de chargement de fichiers
        for subject, data in analysis['file_loading_problems'].items():
            message = data.get('message', 'Problème de chargement de fichier')
            
            cleaned_subject = re.sub(r'(?i)^probl[èe]me\s+(?:de\s+)?chargement(?:\s+fichier)?\s*', '', subject).strip()
            dataset_name = cleaned_subject if cleaned_subject else subject
            
            key = f"[FileWatcher] [Current] Problème de chargement {dataset_name}"
            formatted_summary['load_errors'][key] = [message]
        
        return formatted_summary