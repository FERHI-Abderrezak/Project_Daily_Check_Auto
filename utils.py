"""
Fonctions utilitaires pour l'application de génération de rapports FileWatcher
"""

import re
from collections import defaultdict, Counter


def extract_sequences(text):
    """Extrait toutes les séquences du type PREFIX--NNNN en ignorant celles se terminant par --0000."""
    sequences = re.findall(r"([A-Z0-9_]+--\d+)", text)
    filtered = [seq for seq in sequences if not seq.endswith('--0000')]
    return filtered


def format_sequence_info(sequences):
    """Formate les informations de séquences manquantes."""
    if not sequences:
        return None
    if len(sequences) == 1:
        return f"Séquence manquante : {sequences[0]}"
    return f"Séquences manquantes : {sequences[0]} ➤ {sequences[-1]} ({len(sequences)} séquences)"


def truncate_text(text, max_length=50):
    """Fonction d'aide pour tronquer le texte tout en préservant la lisibilité."""
    if len(text) <= max_length:
        return text
    
    # Essayer de casser aux limites des mots
    words = text[:max_length].split()
    if len(words) > 1:
        words.pop()  # Supprimer le dernier mot potentiellement coupé
        return " ".join(words) + "..."
    else:
        return text[:max_length-3] + "..."


def parse_table_block(body):
    """Parse le bloc de tableau commercial pour extraire les en-têtes et les données."""
    lines = [line.strip() for line in body.splitlines() if line.strip()]
    kpi_start_idx = None
    
    for idx, line in enumerate(lines):
        if line.startswith("DAILY COMMERCIAL PERFORMANCE OVERVIEW"):
            kpi_start_idx = idx
            break

    if kpi_start_idx is None:
        return None, None

    headers = lines[kpi_start_idx].split("\t")[1:]
    rows = {}
    
    for i in range(kpi_start_idx + 1, len(lines)):
        line = lines[i]
        if not re.match(r"^[A-Za-z ]+", line):
            break
        parts = line.split("\t")
        kpi_name = parts[0].strip()
        values = []
        for val in parts[1:]:
            try:
                values.append(int(val.replace(",", "").replace("–", "-")))
            except:
                values.append(None)
        rows[kpi_name] = values

    return headers, rows


def detect_anomalies(kpi_name, values, dates):
    """Détecte les anomalies dans les KPIs commerciaux."""
    if len(values) < 2:
        return None
    
    today_value = values[-1]
    yesterday_value = values[-2]
    
    if today_value is None or yesterday_value is None:
        return None
        
    variation = today_value - yesterday_value
    percent = (variation / yesterday_value) * 100 if yesterday_value else 0

    if abs(percent) > 10:
        if percent < 0:
            return f"⬇️ {kpi_name} a baissé de {abs(percent):.1f}% ({yesterday_value:,} ➝ {today_value:,})"
        else:
            return f"⬆️ {kpi_name} a augmenté de {percent:.1f}% ({yesterday_value:,} ➝ {today_value:,})"
    return None


def generate_summary(missing_files, missing_sequences, load_errors, other_alerts):
    """Génère un résumé condensé des problèmes par dossier"""
    summary = {}
    
    # Résumé des fichiers manquants
    for key, value in missing_files.items():
        folder = key.split(']')[0][1:]
        if folder not in summary:
            summary[folder] = []
        dataset_match = re.search(r'Manque fichiers pour (.+)$', key)
        dataset = dataset_match.group(1) if dataset_match else "dataset inconnu"
        summary[folder].append(f"Fichiers manquants: {dataset}")
    
    # Résumé des séquences manquantes
    for key, value in missing_sequences.items():
        folder = key.split(']')[0][1:]
        if folder not in summary:
            summary[folder] = []
        dataset_match = re.search(r'Séquences manquantes pour (.+)$', key)
        dataset = dataset_match.group(1) if dataset_match else "dataset inconnu"
        summary[folder].append(f"Séquences manquantes: {dataset}")
    
    # Résumé des erreurs de chargement
    for key, entries in load_errors.items():
        folder = key.split(']')[0][1:]
        if folder not in summary:
            summary[folder] = []
        
        if "Aucun fichier chargé" in key:
            dataset_match = re.search(r'Aucun fichier chargé pour (.+)$', key)
            dataset = dataset_match.group(1) if dataset_match else "dataset inconnu"
            summary[folder].append(f"Aucun fichier chargé: {dataset}")
        elif "Fichiers échoués" in key:
            summary[folder].append(f"Fichiers en erreur ({len(entries)} occurrence(s))")
    
    # Résumé des autres alertes
    for key, count in other_alerts.items():
        folder = key.split(']')[0][1:]
        if folder not in summary:
            summary[folder] = []
        alert_name = key.split('] ')[1] if '] ' in key else key
        summary[folder].append(f"Autres alertes: {alert_name} ({count}x)")
    
    return summary


def find_column_by_names(df, possible_names):
    """Trouve une colonne dans un DataFrame en testant plusieurs noms possibles."""
    for name in possible_names:
        if name in df.columns:
            return name
    return None