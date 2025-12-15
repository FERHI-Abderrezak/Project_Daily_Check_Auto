"""
Gestionnaire Informatica/SSH pour l'application de génération de rapports FileWatcher
"""

import paramiko
from config import SSH_CONFIG


class InformaticaHandler:
    """Classe pour gérer les connexions SSH et l'exécution de workflows Informatica."""
    
    def __init__(self):
        self.config = SSH_CONFIG
    
    def execute_ssh_command(self, command):
        """Exécute une commande SSH sur le serveur ETL."""
        try:
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            print(f"🔐 Connexion SSH à {self.config['hostname']}...")
            ssh.connect(
                hostname=self.config["hostname"],
                username=self.config["username"],
                password=self.config["password"]
            )
            
            print(f"⚙️ Exécution de la commande : {command}")
            stdin, stdout, stderr = ssh.exec_command(command)
            
            output = stdout.read().decode().strip()
            error = stderr.read().decode().strip()
            
            ssh.close()
            print("✅ Commande SSH exécutée avec succès")
            
            if error:
                return f"⚠️ Erreur lors de l'exécution du script:\n{error}\n\nSortie:\n{output}"
            elif not output:
                return "⚠️ Le script n'a retourné aucun résultat.\nVérifie que le script fait bien un echo/print."
            else:
                return output
                
        except Exception as e:
            error_msg = f"❌ Erreur SSH vers serveur ETL: {e}"
            print(error_msg)
            return error_msg
    
    def get_workflow_status(self):
        """Récupère le statut des workflows Informatica."""
        script_command = f"sh {self.config['script_path']}"
        return self.execute_ssh_command(script_command)
    
    def parse_workflow_output(self, output):
        """Parse la sortie des workflows pour extraire des informations structurées."""
        if "❌" in output or "Erreur SSH" in output:
            return {"error": True, "message": output, "workflows": []}
        
        lines = [line.strip() for line in output.split('\n') if line.strip()]
        workflows = []
        current_workflow = None
        
        for line in lines:
            # Ignorer les lignes de séparation
            if line.startswith('=') or line.startswith('-'):
                continue
            
            # Détecter les en-têtes de workflow
            if line.lower().startswith('etat workflow'):
                # Sauvegarder le workflow précédent
                if current_workflow:
                    workflows.append(current_workflow)
                current_workflow = {'title': line, 'details': {}}
            
            elif line.startswith('Workflow :') and current_workflow:
                current_workflow['details']['name'] = line.replace('Workflow :', '').strip()
            
            elif line.startswith('Status :') and current_workflow:
                status = line.replace('Status :', '').strip()
                current_workflow['details']['status'] = status
                
                # Ajouter une icône basée sur le statut
                if status.lower() == 'succeeded':
                    current_workflow['details']['icon'] = "✅"
                elif 'failed' in status.lower():
                    current_workflow['details']['icon'] = "❌"
                else:
                    current_workflow['details']['icon'] = "⚠️"
            
            elif line.startswith('Start :') and current_workflow:
                current_workflow['details']['start'] = line.replace('Start :', '').strip()
            
            elif line.startswith('End :') and current_workflow:
                current_workflow['details']['end'] = line.replace('End :', '').strip()
            
            elif current_workflow and line and not line.startswith('='):
                # Autres détails
                if 'other_details' not in current_workflow['details']:
                    current_workflow['details']['other_details'] = []
                current_workflow['details']['other_details'].append(line)
        
        # Ajouter le dernier workflow
        if current_workflow:
            workflows.append(current_workflow)
        
        return {"error": False, "message": "Success", "workflows": workflows}
    
    def get_formatted_workflow_status(self):
        """Récupère et formate le statut des workflows."""
        raw_output = self.get_workflow_status()
        parsed_output = self.parse_workflow_output(raw_output)
        
        if parsed_output["error"]:
            return raw_output
        
        # Formatage pour affichage
        if not parsed_output["workflows"]:
            return "ℹ️ Aucun workflow détecté dans la sortie"
        
        formatted_lines = []
        for workflow in parsed_output["workflows"]:
            title = workflow.get('title', 'Workflow Status')
            details = workflow.get('details', {})
            
            formatted_lines.append(f"\n=== {title} ===")
            
            if 'name' in details:
                formatted_lines.append(f"Workflow : {details['name']}")
            
            if 'status' in details:
                icon = details.get('icon', '')
                formatted_lines.append(f"Status : {icon} {details['status']}")
            
            if 'start' in details:
                formatted_lines.append(f"Start : {details['start']}")
            
            if 'end' in details:
                formatted_lines.append(f"End : {details['end']}")
            
            # Autres détails
            for detail in details.get('other_details', []):
                formatted_lines.append(f"Info : {detail}")
        
        return '\n'.join(formatted_lines)
    
    def test_connection(self):
        """Test la connexion SSH."""
        try:
            result = self.execute_ssh_command("echo 'Test SSH connection'")
            if "Test SSH connection" in result:
                print("✅ Test de connexion SSH réussi")
                return True
            else:
                print("⚠️ Test de connexion SSH : réponse inattendue")
                return False
        except Exception as e:
            print(f"❌ Test de connexion SSH échoué : {e}")
            return False