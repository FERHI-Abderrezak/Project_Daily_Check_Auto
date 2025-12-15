"""
Script to deploy the fixed log analyzer to the FileWatcher server
"""

import paramiko
from config import FILEWATCHER_SSH_CONFIG

def deploy_fixed_script():
    """Deploy the fixed log analyzer script to the FileWatcher server."""
    
    print("🚀 Déploiement du script log_analyser.sh corrigé...")
    
    # Read the fixed script content with UTF-8 encoding
    with open('log_analyser_fixed.sh', 'r', encoding='utf-8') as f:
        fixed_script_content = f.read()
    
    try:
        # Connect to the server
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        
        print(f"🔗 Connexion au serveur {FILEWATCHER_SSH_CONFIG['hostname']}...")
        ssh.connect(
            hostname=FILEWATCHER_SSH_CONFIG["hostname"],
            username=FILEWATCHER_SSH_CONFIG["username"],
            password=FILEWATCHER_SSH_CONFIG["password"],
            timeout=30
        )
        
        # Backup the original script first
        print("📦 Sauvegarde du script original...")
        backup_cmd = "cd /home/fast/FILEWATCHER/log && cp log_analyser.sh log_analyser.sh.backup.$(date +%Y%m%d_%H%M%S)"
        stdin, stdout, stderr = ssh.exec_command(backup_cmd)
        stdout.read()  # Wait for completion
        
        # Create the fixed script on the server
        print("📝 Déploiement du script corrigé...")
        
        # Use SFTP to upload the file
        sftp = ssh.open_sftp()
        
        # Write the fixed script to a temporary file on the server
        temp_script_path = '/tmp/log_analyser_fixed.sh'
        with sftp.open(temp_script_path, 'w') as remote_file:
            remote_file.write(fixed_script_content)
        
        # Move the temp file to the correct location and set permissions
        deploy_cmd = f"""
        cd /home/fast/FILEWATCHER/log &&
        mv {temp_script_path} log_analyser.sh &&
        chmod +x log_analyser.sh &&
        echo "Script déployé avec succès"
        """
        
        stdin, stdout, stderr = ssh.exec_command(deploy_cmd)
        result = stdout.read().decode().strip()
        error = stderr.read().decode().strip()
        
        sftp.close()
        ssh.close()
        
        if error:
            print(f"⚠️ Avertissement: {error}")
        
        print(f"✅ {result}")
        print("✅ Script log_analyser.sh corrigé déployé avec succès!")
        print("📋 Une sauvegarde a été créée avec un timestamp")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors du déploiement: {e}")
        return False

def test_fixed_script():
    """Test the fixed script on the server."""
    
    print("\n🧪 Test du script corrigé...")
    
    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        
        ssh.connect(
            hostname=FILEWATCHER_SSH_CONFIG["hostname"],
            username=FILEWATCHER_SSH_CONFIG["username"],
            password=FILEWATCHER_SSH_CONFIG["password"],
            timeout=30
        )
        
        # Run the script with current date
        test_cmd = "cd /home/fast/FILEWATCHER/log && ./log_analyser.sh"
        stdin, stdout, stderr = ssh.exec_command(test_cmd)
        
        output = stdout.read().decode('utf-8', errors='ignore')
        error = stderr.read().decode('utf-8', errors='ignore')
        
        ssh.close()
        
        if error:
            print(f"⚠️ Erreurs: {error}")
        
        print("📄 Sortie du script corrigé (premiers 1000 caractères):")
        print("=" * 60)
        print(output[:1000])
        if len(output) > 1000:
            print(f"... (sortie complète: {len(output)} caractères)")
        print("=" * 60)
        
        # Check if we can find complete messages
        if "Le nombre de fichiers charges est" in output and "pour" in output:
            print("✅ Le script semble maintenant capturer les messages complets!")
        else:
            print("⚠️ Vérifiez si le script capture bien les messages complets")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors du test: {e}")
        return False

if __name__ == "__main__":
    print("🔧 DÉPLOIEMENT DU SCRIPT LOG_ANALYSER.SH CORRIGÉ")
    print("=" * 60)
    
    # Deploy the fixed script
    if deploy_fixed_script():
        # Test the deployed script
        test_fixed_script()
        
        print("\n" + "=" * 60)
        print("✅ Déploiement terminé!")
        print("📝 Le script log_analyser.sh sur le serveur devrait maintenant")
        print("   capturer les messages complets au lieu de les tronquer.")
        print("📋 Une sauvegarde de l'ancien script a été créée.")
    else:
        print("\n❌ Échec du déploiement")
        print("Vous devrez modifier le script manuellement sur le serveur.")