"""Permet aux tests d'importer le dossier src/ (racine du dépôt ajoutée au chemin Python)."""

import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
