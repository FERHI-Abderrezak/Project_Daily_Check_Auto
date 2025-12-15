# 📋 Générateur de Rapports FileWatcher - Version Modulaire

## 🎯 Vue d'ensemble

Cette application génère automatiquement des rapports PDF quotidiens pour le monitoring des systèmes FileWatcher. Elle a été refactorisée en une architecture modulaire pour une meilleure maintenabilité, extensibilité et réutilisabilité.

## 📁 Structure des fichiers

```
modulaire/
├── main.py                    # 🚀 Script principal - orchestration
├── config.py                  # ⚙️  Configuration centralisée
├── requirements.txt           # 📦 Dépendances Python
│
├── database_handler.py        # 🗄️  Gestionnaire Teradata
├── outlook_handler.py         # 📧 Gestionnaire Outlook/emails  
├── informatica_handler.py     # 🔧 Gestionnaire SSH/Informatica
├── pdf_generator.py           # 📄 Générateur de rapports PDF
├── utils.py                   # 🛠️  Fonctions utilitaires
│
└── README.md                  # 📚 Cette documentation
```

## 🏗️ Architecture modulaire

### 🚀 `main.py` - Orchestrateur principal
- Point d'entrée de l'application
- Coordonne tous les modules
- Gestion des erreurs globales
- Interface en ligne de commande
- Tests de connectivité

### ⚙️ `config.py` - Configuration centralisée
- Constantes et paramètres
- Configurations des connexions (Outlook, Teradata, SSH)
- Requêtes SQL pré-définies
- Seuils et limites métier

### 🗄️ `database_handler.py` - Gestionnaire Teradata
- Connexions sécurisées à Teradata
- Exécution des requêtes SQL
- Gestion des erreurs de base de données
- Récupération des métriques (GAP, stockage)

### 📧 `outlook_handler.py` - Gestionnaire Outlook
- Interface avec Outlook via COM
- Analyse intelligente des emails FileWatcher
- Extraction des alertes et problèmes
- Récupération des données commerciales

### 🔧 `informatica_handler.py` - Gestionnaire SSH/Informatica  
- Connexions SSH sécurisées
- Exécution de commandes distantes
- Parsing du statut des workflows
- Formatage intelligent des résultats

### 📄 `pdf_generator.py` - Générateur PDF
- Création de rapports PDF professionnels
- Styles et formatage avancés
- Graphiques intégrés (matplotlib)
- Tableaux et visualisations

### 🛠️ `utils.py` - Utilitaires
- Fonctions partagées
- Parsing et formatage de données
- Détection d'anomalies
- Génération de résumés

## 🚀 Installation et utilisation

### Prérequis
- Python 3.8+ 
- Microsoft Outlook installé et configuré
- Accès réseau aux serveurs Teradata et SSH
- Permissions appropriées pour COM Outlook

### Installation
```bash
# Cloner le répertoire
cd modulaire

# Installer les dépendances
pip install -r requirements.txt
```

### Utilisation de base
```bash
# Génération complète du rapport
python main.py

# Aide et options
python main.py --help

# Test des connexions uniquement  
python main.py --test-only

# Mode rapide (sans tests)
python main.py --no-test

# Version
python main.py --version
```

## 🔧 Configuration

### Modification des paramètres
Éditez `config.py` pour adapter :
- Serveurs et identifiants
- Dossiers Outlook à surveiller
- Requêtes SQL personnalisées
- Seuils d'alerte

### Exemple de personnalisation
```python
# Dans config.py
OUTLOOK_FOLDERS = ["MonDossier1", "MonDossier2"]
TERADATA_CONFIG = {
    "host": "mon-serveur.com",
    "user": "mon-utilisateur", 
    "password": "mon-mot-de-passe"
}
```

## 📊 Fonctionnalités du rapport

### 📧 Analyse des emails
- **Fichiers manquants** : Détection automatique des écarts
- **Séquences manquantes** : Identification des trous dans les séquences
- **Erreurs de chargement** : Consolidation des erreurs
- **Alertes diverses** : Catégorisation intelligente

### 🗄️ Métriques de base de données
- **GAP GROSSADD vs VENTES** : Analyse comparative avec graphiques
- **GAP SOMME_MONEY** : Suivi des écarts financiers
- **Stockage BDD** : Monitoring de l'espace disque

### 📈 Données commerciales
- **KPIs quotidiens** : Extraction automatique des performances
- **Détection d'anomalies** : Alertes sur les variations importantes
- **Tendances** : Analyse des évolutions

### ⚙️ Workflows Informatica
- **Statut des workflows** : Parsing intelligent des résultats SSH
- **Historique d'exécution** : Temps de début/fin
- **Codes de sortie** : Identification des succès/échecs

## 🔍 Dépannage

### Problèmes courants

**Erreur de connexion Outlook**
```
❌ Test de connexion Outlook échoué
```
- Vérifiez qu'Outlook est ouvert et configuré
- Exécutez Python en tant qu'administrateur
- Vérifiez les permissions COM

**Erreur Teradata**  
```
❌ Database connection error
```
- Vérifiez la connectivité réseau
- Testez les identifiants manuellement
- Vérifiez les permissions sur les bases

**Erreur SSH/Informatica**
```
❌ Erreur SSH vers serveur ETL
```
- Vérifiez l'accès réseau au serveur
- Testez la connexion SSH manuellement  
- Vérifiez les clés SSH/mots de passe

### Mode debug
Pour plus d'informations, modifiez temporairement le code :
```python
# Dans main.py, remplacer try/except par :
# try:
#     # code...
# except Exception as e:
#     import traceback
#     print(traceback.format_exc())
```

## 🔄 Migration depuis l'ancienne version

### Différences principales
- **Avant** : Un seul fichier monolithique
- **Après** : Architecture modulaire avec séparation des responsabilités

### Avantages de la refactorisation
- ✅ **Maintenabilité** : Code organisé et documenté
- ✅ **Extensibilité** : Ajout facile de nouvelles fonctionnalités  
- ✅ **Réutilisabilité** : Modules indépendants
- ✅ **Testabilité** : Tests unitaires possibles
- ✅ **Debugging** : Isolation des problèmes
- ✅ **Configuration** : Paramètres centralisés

## 🚀 Développements futurs

### Améliorations prévues
- 📊 **Dashboard web** : Interface de monitoring en temps réel
- 🔔 **Notifications** : Alertes email/SMS automatiques
- 📈 **Historiques** : Base de données des rapports
- 🔄 **Planification** : Intégration avec Windows Task Scheduler
- 🧪 **Tests unitaires** : Couverture de test complète
- 📱 **API REST** : Interface programmable

### Contribution
Pour contribuer au projet :
1. Respectez la structure modulaire existante
2. Documentez les nouvelles fonctions
3. Testez sur l'environnement de développement
4. Suivez les conventions de nommage Python (PEP 8)

## 📞 Support

Pour toute question ou problème :
- Consultez d'abord cette documentation
- Vérifiez les logs d'erreur détaillés
- Testez les connexions individuellement
- Documentez les cas d'erreur pour amélioration

---

**Version** : 1.0 (Architecture modulaire)  
**Dernière mise à jour** : Décembre 2024  
**Compatibilité** : Python 3.8+, Windows 10+