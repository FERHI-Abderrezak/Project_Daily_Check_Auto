# 📊 Rapport Automatique Daily Check

Automatisation du rapport quotidien Daily check 



### Fonctionnalités principales

- 🔍 **Analyse des FileWatchers** - reporting de 3 instances (Principal, DMP, DMP_EXT)
- 📈 **KPI** - Analyse GAP, stockage, tâches ETL
- 💼 **KPIs commerciaux** - analyse des tendances
- ⚙️ **Statut Informatica** - consultation des etas des workflows
- 📧 **Envoi automatique par email** - Emails HTML avec pièce jointe PDF


---

## 📁 Structure du Projet

```
project/
├── main.py                              # Script principal
├── config.py                            # Configuration
├── database_handler.py                  # Interface Teradata
├── commercial_handler.py                # Traitement KPIs commerciaux
├── informatica_handler.py               # Monitoring workflows ETL
├── filewatcher_log_handler.py           # Analyse FileWatcher principal
├── filewatcher_dmp_log_handler.py       # Analyse FileWatcher DMP
├── filewatcher_dmp_ext_log_handler.py   # Analyse FileWatcher DMP_EXT
├── pdf_generator.py                     # Génération PDF
|__ requirements.txt                     #fichier contenant les dependences
└── utils.py                             # Fonctions utilitaires
```

---

## Installation

### Prérequis

- Python 3.8 ou supérieur
- Accès à la base de données Teradata
- Accès SSH aux serveurs FileWatcher et Informatica
- Accès au serveur SMTP

### Étapes d'installation

1. **Installer les dépendances**

pip install -r requirements.txt



2. **Configurer les accès**

Modifier le fichier `config.py` afin de le parametrer

3. **Lancer le système**
```bash
python main.py
```

---

## 📋 Contenu du Rapport

Le rapport généré contient les sections suivantes :

### 1. 📊 Résumé Exécutif
- Nombre de problèmes détectés par système
- Indicateurs de statut (OK / Attention / Critique)

### 2. 📈 Métriques Base de Données

#### GAP SOMME_MONEY
- Graphique d'évolution (14 derniers jours)
- Tableau détaillé des valeurs
- Détection automatique des seuils

#### GROSSADD vs VENTES
- GAP du jour précédent mis en évidence
- Statistiques (moyenne, max, min)
- Graphique de tendance (15 jours)

#### Stockage Base de Données
- Espace libre par base de données
- Alertes automatiques :
  - 🟢 OK : > 20% libre
  - 🟡 Attention : 10-20% libre
  - 🔴 Critique : < 10% libre

### 3. Résumé Commercial

8 KPIs quotidiens avec :
- Valeur semaine précédente (PW)
- Valeur actuelle (ACT)
- Variation Week-over-Week (WOW)
- Détection d'anomalies (variations > 20%)

### 4. ⚙️ Statut Informatica

- État d'exécution des workflows
- Horodatages (début/fin)
- Logs détaillés

### 5.  Tâches ETL Échouées

- Liste des tâches en erreur
- Codes d'erreur
- Horodatages d'exécution

### 6. 🔍 Problèmes FileWatcher

Pour chaque instance (Principal, DMP, DMP_EXT) :
- **Fichiers manquants** - Comptages précis (reçu vs attendu)
- **Séquences manquantes** - Détails des gaps
- **Erreurs de chargement** - Listes complètes des fichiers

---

## 💻 Utilisation

### Exécution manuelle

```bash
# Exécution standard
python main.py

# Afficher l'aide
python main.py --help

# Afficher la version
python main.py --version
```