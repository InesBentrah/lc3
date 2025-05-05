#!/bin/bash

# Lancer les tests unitaires
echo "Lancement des tests unitaires..."

# Lancer les tests dans le répertoire testUnitaire
python3 src/testUnitaire/TestLDI.py
python3 src/testUnitaire/TestLD.py
python3 src/testUnitaire/TestLDR.py
python3 src/testUnitaire/TestSTI.py
python3 src/testUnitaire/TestST.py
python3 src/testUnitaire/TestSTR.py

# Vérifier si les tests ont réussi
if [ $? -eq 0 ]; then
    echo "Tous les tests unitaires ont réussi."
else
    echo "Des tests ont échoué. Arrêt du script."
    exit 1
fi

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
