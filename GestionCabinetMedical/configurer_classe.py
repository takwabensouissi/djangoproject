"""Demande le nom de la classe une seule fois et l'écrit dans settings.py."""
import re
from pathlib import Path

SETTINGS = Path(__file__).resolve().parent / "GestionCabinetMedical" / "settings.py"
OLD = 'CLASSE = "MaClasse"'

text = SETTINGS.read_text(encoding="utf-8")
if OLD in text:
    while True:
        classe = input("Nom de votre classe (ex. 3A12) : ").strip()
        if re.fullmatch(r"[A-Za-z0-9_-]+", classe):
            break
        print("Lettres, chiffres, - et _ uniquement.")
    SETTINGS.write_text(text.replace(OLD, f'CLASSE = "{classe}"'), encoding="utf-8")
