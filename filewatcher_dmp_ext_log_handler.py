"""
FileWatcher DMP EXT Log Handler pour l'analyse des logs via SSH - FIXED VERSION
Connecte au serveur DMP EXT FileWatcher et exécute l'analyseur de logs
"""

import paramiko
import socket
import re
from datetime import datetime


class FileWatcherDMPExtLogHandler:
    """Gestionnaire pour l'analyse des logs DMP EXT FileWatcher via SSH."""
    
    def __init__(self, hostname, username, password, log_analyzer_path):
        """
        Initialise le gestionnaire DMP EXT FileWatcher.
        
        Args:
            hostname (str): Adresse IP du serveur DMP EXT FileWatcher
            username (str): Nom d'utilisateur SSH
            password (str): Mot de passe SSH  
            log_analyzer_path (str): Chemin vers le script d'analyse des logs sur le serveur
        """
        self.hostname = hostname
        self.username = username
        self.password = password
        self.log_analyzer_path = log_analyzer_path
    
    def test_connection(self):
        """
        Test la connexion SSH au serveur DMP EXT FileWatcher.
        
        Returns:
            tuple: (success: bool, message: str, details: str)
        """
        try:
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            # Connexion avec timeout
            ssh.connect(
                hostname=self.hostname,
                username=self.username,
                password=self.password,
                timeout=10
            )
            
            # Test simple : lister le répertoire de travail
            stdin, stdout, stderr = ssh.exec_command('pwd')
            current_dir = stdout.read().decode().strip()
            
            ssh.close()
            
            return True, "✅ Connexion DMP EXT FileWatcher SSH réussie", f"Répertoire : {current_dir}"
            
        except paramiko.AuthenticationException:
            return False, "❌ Échec d'authentification SSH DMP EXT FileWatcher", "Vérifiez les identifiants"
        except socket.timeout:
            return False, "❌ Timeout de connexion SSH DMP EXT FileWatcher", f"Serveur {self.hostname} injoignable"
        except Exception as e:
            return False, "❌ Erreur de connexion SSH DMP EXT FileWatcher", str(e)
    
    def analyze_logs(self, date=None):
        """
        Analyse les logs DMP EXT FileWatcher pour une date donnée.
        
        Args:
            date (str, optional): Date au format YYYY-MM-DD. Par défaut, date du jour.
            
        Returns:
            dict: Résultats de l'analyse structurés
        """
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        
        try:
            print(f"🔗 Connexion au serveur DMP EXT FileWatcher {self.hostname}...")
            
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            ssh.connect(
                hostname=self.hostname,
                username=self.username,
                password=self.password,
                timeout=15
            )
            
            print(f"📊 Exécution de l'analyse des logs DMP EXT pour le {date}...")
            
            # Exécuter l'analyseur de logs avec la date spécifiée
            command = f"cd /home/{self.username}/FILEWATCHER_V4/log && bash {self.log_analyzer_path} {date}"
            
            stdin, stdout, stderr = ssh.exec_command(command)
            
            # Lire la sortie complète
            output = stdout.read().decode('utf-8', errors='ignore')
            error_output = stderr.read().decode('utf-8', errors='ignore')
            
            ssh.close()
            
            if error_output:
                print(f"⚠️ Avertissements lors de l'analyse DMP EXT : {error_output}")
            
            # Parser la sortie
            parsed_results = self._parse_log_analysis(output)
            parsed_results['raw_output'] = output
            parsed_results['analysis_date'] = date
            
            print(f"✅ Analyse des logs DMP EXT FileWatcher terminée")
            return parsed_results
            
        except Exception as e:
            print(f"❌ Erreur lors de l'analyse des logs DMP EXT FileWatcher : {e}")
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
        Parse la sortie de l'analyseur de logs DMP EXT et structure les données.
        FIXED: Capture tous les types de fichiers sans restriction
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
                # Sauvegarder la section précédente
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
                    # Parser le message pour extraire les nombres
                    details_text = line.replace('->', '').strip()
                    current_data['raw_details'] = details_text
                    
                    # Chercher les patterns "charges est X" et "charges Y pour"
                    received_match = re.search(r'charges est (\d+)', details_text)
                    expected_match = re.search(r'charges (\d+) pour', details_text)
                    
                    if received_match and expected_match:
                        received = int(received_match.group(1))
                        expected = int(expected_match.group(1))
                        
                        # Ne garder que les cas où received < expected (vraiment manquants)
                        if received < expected:
                            current_data['received'] = received
                            current_data['expected'] = expected
                            current_data['details'] = f"received: {received} / expected: {expected}"
                        else:
                            # Cas où received >= expected, on ignore cette entrée
                            current_data['ignored'] = True
                    else:
                        # Fallback si on ne peut pas parser
                        current_data['details'] = details_text
                    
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
                    
                elif line and not line.startswith(('Subject:', 'Time:', 'Log file:', '---', '===', '====', 'Date d', 'Fichiers traités', 'Analyse FileWatcher')):
                    # FIXED: Tout le reste qui n'est pas un marqueur de section est un fichier
                    # Exclure seulement les lignes qui sont clairement des en-têtes ou des emojis seuls
                    if not (line.startswith('Erreur') or line.startswith('⚠️') or line.startswith('📦') or 
                            line.startswith('🔗') or line.startswith('📂') or line.startswith('Bonjour') or
                            line.startswith('Merci') or line.startswith('Cordialement')):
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
            # Ne sauvegarder que si pas ignoré
            if not data.get('ignored', False):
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
        FIXED: Détection automatique de tous les types de fichiers
        """
        analysis = self.analyze_logs(date)
        
        if 'error' in analysis:
            return {
                'missing_files': {},
                'missing_sequences': {},
                'load_errors': {f"Erreur SSH DMP EXT FileWatcher": [f"Erreur de connexion : {analysis['error']}"]},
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
            
            key = f"[DMP_EXT] [Current] Séquences manquantes pour {dataset_name}"
            message = f"Total: {total}, Première: {first}, Dernière: {last}"
            formatted_summary['missing_sequences'][key] = [message]
        
        # Traiter les fichiers manquants
        for subject, data in analysis['missing_files'].items():
            details = data.get('details', 'Nombre de fichiers incorrect')
            
            dataset_name = subject.replace('Manque fichiers ', '').strip()
            if not dataset_name:
                dataset_name = subject
            
            key = f"[DMP_EXT] [Current] Manque fichiers pour {dataset_name}"
            formatted_summary['missing_files'][key] = [details]
        
        # Traiter les erreurs de chargement DMP EXT FileWatcher - FIXED VERSION
        for error_key, data in analysis['filewatcher_errors'].items():
            files = data.get('files', [])
            subject = data.get('subject', 'Unknown')
            message = data.get('message', '').strip()
            
            # FIXED: Afficher même si pas de fichiers détectés
            if not files and not message:
                continue
            
            key = f"[DMP_EXT] [Current] {subject}"
            
            if files:
                # Si beaucoup de fichiers (plus de 20), grouper intelligemment
                if len(files) > 20:
                    # FIXED: Détecter automatiquement les patterns dans les noms de fichiers
                    file_types = {}
                    for file in files:
                        # Extraire le préfixe avant le premier underscore ou date
                        parts = file.split('_')
                        if len(parts) >= 2:
                            # Prendre les 2 premiers mots comme type
                            file_type = '_'.join(parts[:2]) if not parts[1].isdigit() else parts[0]
                        else:
                            # Sinon détecter par extension
                            if '.' in file:
                                ext = file.split('.')[-1].upper()
                                file_type = f"{ext}_FILES"
                            else:
                                file_type = parts[0] if parts else 'OTHER'
                        
                        if file_type not in file_types:
                            file_types[file_type] = []
                        file_types[file_type].append(file)
                    
                    # Créer des entrées séparées pour chaque type détecté
                    for file_type, file_list in file_types.items():
                        type_key = f"[DMP_EXT] [Current] Erreur chargement {file_type}"
                        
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
            
            key = f"[DMP_EXT] [Current] Problème chargement {dataset_name}"
            formatted_summary['load_errors'][key] = [message]
        
        return formatted_summary