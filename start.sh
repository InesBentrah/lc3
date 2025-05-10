#!/bin/bash
source nmigen-env/bin/activate
# Lancer les tests unitaires
echo "Lancement des tests unitaires..."

# Lancer uniquement les fichiers Python dans le dossier testUnitaire
for test_file in src/testUnitaire/Test*.py; do
    echo "→ Exécution de $test_file"
    python3 "$test_file"
    if [ $? -ne 0 ]; then
        echo "❌ Échec dans $test_file. Arrêt du script."
        exit 1
    fi
done


# Lancer le MainModule
echo "Lancement du MainModule..."

# Exécution du MainModule dans src
python3 src/MainModule.py

# Vérifier si MainModule a réussi
if [ $? -eq 0 ]; then
    echo "MainModule exécuté avec succès."
else
    echo "Erreur lors de l'exécution du MainModule."
    exit 1
fi
