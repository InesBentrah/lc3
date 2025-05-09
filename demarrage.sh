#!/bin/bash

set -e  # Quitte en cas d'erreur

# Met à jour les paquets
echo "🔄 Mise à jour des paquets..."
sudo apt update
sudo apt upgrade -y

# Installe Python 3, pip et les outils essentiels
echo "🐍 Installation de Python, pip et outils de compilation..."
sudo apt install -y python3 python3-pip python3-venv build-essential git

# Crée un environnement virtuel
echo "📦 Création d'un environnement virtuel..."
python3 -m venv nmigen-env
source nmigen-env/bin/activate

# Installe nMigen depuis PyPI
echo "⚙️ Installation de nMigen et de ses dépendances..."
pip install --upgrade pip
pip install nmigen

# Installe GTKWave
echo "📊 Installation de GTKWave..."
sudo apt install -y gtkwave

# Installe keybord 
echo "⌨️​ Installation de Keyboard..."
sudo apt install -y keyboard

# Installe la bibliothèque Rich
echo "🎨 Installation de Rich..."
pip install rich

# Fin
echo "✅ Installation terminée. Active l'environnement avec :"
echo "   source nmigen-env/bin/activate"
