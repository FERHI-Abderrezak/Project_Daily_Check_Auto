#!/usr/bin/env bash
# log_analyser.sh
# Analyse tous les fichiers filewatcher d'une journée
# Usage: ./log_analyser.sh [YYYY-MM-DD]
# Si aucune date fournie => prend la date du jour

# Date du jour ou celle passée en argument
TODAY="${1:-$(date +%Y-%m-%d)}"

# Récupère tous les fichiers de la journée
FILES=$(ls -1 filewatcher.log-${TODAY}* 2>/dev/null; [ -f filewatcher.log ] && echo filewatcher.log)

if [ -z "$FILES" ]; then
  echo "Aucun fichier filewatcher trouvé pour la date $TODAY"
  exit 1
fi

echo "==== Analyse FileWatcher (Erreurs Critiques) ===="
echo "Date d'analyse : $(date)"
echo "Fichiers traités :"
echo "$FILES"
echo

for LOGFILE in $FILES; do
  echo "----- Analyse de $LOGFILE -----"

  gawk -v MIN_SKIP=20 '
    function print_seq_report(subject, seqArr, seqCount) {
      nonzero = 0
      for(i=1;i<=seqCount;i++) if (seqArr[i] !~ /--0+$/) nonzero++
      if (nonzero==0 && seqCount < MIN_SKIP) return

      min = 1e18; max = -1
      for(i=1;i<=seqCount;i++) {
        n = split(seqArr[i], p, "--")
        num = p[n]; gsub(/[^0-9]/,"",num); num += 0
        if (num < min) { min = num; first = seqArr[i] }
        if (num > max) { max = num;  last  = seqArr[i] }
      }
      print "🔗 [SEQUENCES MANQUANTES]"
      print " Subject: " subject
      print " -> Total : " seqCount
      print " -> Première : " first
      print " -> Dernière : " last
      print ""
    }

    /FWMailSender\.sendMail - Send email:/ {
      in_block = 1
      subject = ""; msg = ""; inMsg = 0
      seqCount = 0
      delete seqs
      next
    }

    in_block && /^[0-9]{2}-[0-9]{2}-[0-9]{4} / {
      if (subject ~ /[Mm]anque fichiers/) {
        if (seqCount>0) {
          print_seq_report(subject, seqs, seqCount)
        } else if (msg ~ /Le nombre de fichiers charges/) {
          print "📂 [MANQUE FICHIERS - NOMBRE INCORRECT]"
          print " Subject: " subject
          # FIXED: Print the complete message instead of using regex match
          print " -> " msg
          print ""
        }
      } else if (subject ~ /[Pp]robleme chargement fichier/) {
        print "📦 [PROBLEME CHARGEMENT FICHIER]"
        print " Subject: " subject
        print msg "\n"
      } else if (subject ~ /[Ee]rreur FileWatcher/) {
        print "⚠️  [ERREUR FILEWATCHER]"
        print " Subject: " subject
        print msg "\n"
      }
      in_block = 0
      next
    }

    in_block {
      if ($0 ~ /^[[:space:]]*Subject:/) {
        sub(/^[[:space:]]*Subject:[[:space:]]*/, "", $0)
        subject = $0
        next
      }
      if ($0 ~ /^[[:space:]]*Message:/) {
        sub(/^[[:space:]]*Message:[[:space:]]*/, "", $0)
        msg = $0
        inMsg = 1
        next
      }
      if (inMsg) {
        msg = msg "\n" $0
        n = split($0, toks, /[[:space:]]+/)
        for (i=1;i<=n;i++) {
          if (toks[i] ~ /--[0-9]+$/) {
            seqCount++; seqs[seqCount] = toks[i]
          }
        }
      }
    }
  ' "$LOGFILE"

done

echo "================= Fin de l'analyse ================="