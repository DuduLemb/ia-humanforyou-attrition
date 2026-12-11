"""
Lecture et vérification d'un fichier CSV téléversé par l'utilisateur.

Le but : refuser clairement un fichier inutilisable (erreurs) et prévenir
quand un résultat risque d'être moins fiable (avertissements), avec des
messages compréhensibles par une personne non technicienne.
"""

import io
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from src.textes import VALEURS_ADMISES, libelle

COLONNE_ID = "EmployeeID"
MAX_EXEMPLES = 5  # nombre maximum de numéros de ligne cités dans un message


@dataclass
class Resultat:
    """Résultat de la vérification d'un fichier."""
    donnees: pd.DataFrame | None = None          # données prêtes pour le modèle
    identifiants: pd.Series | None = None        # EmployeeID ou « Ligne N »
    erreurs: list = field(default_factory=list)          # bloquantes
    avertissements: list = field(default_factory=list)   # non bloquantes

    @property
    def valide(self):
        return not self.erreurs


def lire_csv(contenu):
    """
    Lit un CSV (octets) en acceptant les formats courants :
    séparateur « , » ou « ; » (export Excel français), encodage UTF-8 ou Windows.
    """
    for encodage in ("utf-8-sig", "cp1252"):
        try:
            texte = contenu.decode(encodage)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ValueError("Le fichier n'est pas un fichier texte lisible (CSV).")

    premiere_ligne = texte.splitlines()[0] if texte.strip() else ""
    if premiere_ligne.count(";") > premiere_ligne.count(","):
        return pd.read_csv(io.StringIO(texte), sep=";", decimal=",")
    return pd.read_csv(io.StringIO(texte), sep=",")


def _lignes(masque):
    """Numéros de ligne (comme dans Excel : l'en-tête est la ligne 1) des lignes concernées."""
    numeros = [str(i + 2) for i in masque[masque].index[:MAX_EXEMPLES]]
    suite = "…" if masque.sum() > MAX_EXEMPLES else ""
    return ", ".join(numeros) + suite


def valider(df, metriques):
    """
    Vérifie un tableau lu depuis un CSV.

    - colonnes manquantes -> erreur ;
    - texte à la place d'un nombre, modalité inconnue, note hors échelle -> erreur ;
    - valeurs manquantes -> avertissement (remplacées comme dans le notebook) ;
    - valeurs hors de ce que le modèle a vu -> avertissement.
    """
    res = Resultat()
    colonnes_num = metriques["colonnes_num"]
    colonnes_cat = metriques["colonnes_cat"]
    attendues = colonnes_num + colonnes_cat
    infos = metriques["colonnes"]

    if df is None or len(df) == 0:
        res.erreurs.append("Le fichier ne contient aucune ligne de données.")
        return res

    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    df = df.reset_index(drop=True)

    manquantes = [c for c in attendues if c not in df.columns]
    if manquantes:
        liste = ", ".join(f"« {c} » ({libelle(c)})" for c in manquantes)
        res.erreurs.append(
            f"{len(manquantes)} colonne(s) manquante(s) : {liste}. "
            "Téléchargez le modèle de fichier pour voir les noms exacts attendus.")
        return res

    ignorees = [c for c in df.columns if c not in attendues and c != COLONNE_ID]
    if ignorees:
        res.avertissements.append(
            "Colonnes non utilisées par le modèle (ignorées) : " + ", ".join(ignorees) + ".")

    # --- Colonnes numériques ---
    for c in colonnes_num:
        brut = df[c]
        if brut.dtype == object or str(brut.dtype) in ("str", "string"):
            brut = brut.astype("string").str.strip().str.replace(",", ".", regex=False)
            brut = brut.replace("", pd.NA)
        nombres = pd.to_numeric(brut, errors="coerce")
        texte_invalide = nombres.isna() & brut.notna()
        if texte_invalide.any():
            res.erreurs.append(
                f"« {c} » ({libelle(c)}) doit contenir des nombres : valeur incorrecte "
                f"ligne(s) {_lignes(texte_invalide)}.")
            continue
        negatif = nombres < 0
        if negatif.any():
            res.erreurs.append(f"« {c} » ({libelle(c)}) ne peut pas être négatif : "
                               f"ligne(s) {_lignes(negatif)}.")
        if c in VALEURS_ADMISES:
            hors_echelle = nombres.notna() & ~nombres.isin(VALEURS_ADMISES[c])
            if hors_echelle.any():
                admises = ", ".join(str(v) for v in VALEURS_ADMISES[c])
                res.erreurs.append(f"« {c} » ({libelle(c)}) accepte seulement {admises} : "
                                   f"ligne(s) {_lignes(hors_echelle)}.")
        mini, maxi = infos[c]["min"], infos[c]["max"]
        hors_plage = (nombres < mini) | (nombres > maxi)
        if hors_plage.any() and not negatif.any():
            res.avertissements.append(
                f"{libelle(c)} : {int(hors_plage.sum())} valeur(s) en dehors de celles vues à "
                f"l'entraînement ({mini:g} à {maxi:g}), ligne(s) {_lignes(hors_plage)}. "
                "Le score est moins fiable pour ces employés.")
        df[c] = nombres

    # --- Colonnes catégorielles (on tolère majuscules/minuscules et espaces) ---
    for c in colonnes_cat:
        modalites = infos[c]["modalites"]
        correspondance = {m.lower(): m for m in modalites}
        texte = df[c].astype("string").str.strip()
        corrige = texte.str.lower().map(correspondance)
        inconnue = texte.notna() & (texte != "") & corrige.isna()
        if inconnue.any():
            exemples = ", ".join(sorted(set(texte[inconnue].dropna().astype(str)))[:MAX_EXEMPLES])
            res.erreurs.append(
                f"« {c} » ({libelle(c)}) : valeur(s) inconnue(s) « {exemples} » "
                f"ligne(s) {_lignes(inconnue)}. Valeurs acceptées : {', '.join(modalites)}.")
        df[c] = corrige.astype(object).where(corrige.notna(), np.nan)

    if res.erreurs:
        return res

    # --- Valeurs manquantes : acceptées, remplacées par le pipeline ---
    vides = df[attendues].isna().sum()
    vides = vides[vides > 0]
    if len(vides):
        detail = ", ".join(f"{libelle(c)} ({n})" for c, n in vides.items())
        res.avertissements.append(
            f"{int(vides.sum())} valeur(s) manquante(s) : {detail}. Elles sont remplacées par la "
            "valeur médiane (nombres) ou la plus fréquente (textes), comme dans le notebook.")

    if COLONNE_ID in df.columns:
        res.identifiants = df[COLONNE_ID].astype(str)
    else:
        res.identifiants = pd.Series([f"Ligne {i + 2}" for i in df.index], index=df.index)
    res.donnees = df[attendues]
    return res


def modele_vide(metriques):
    """En-têtes du fichier attendu (EmployeeID est facultatif mais conseillé)."""
    return pd.DataFrame(columns=[COLONNE_ID] + metriques["colonnes_num"] + metriques["colonnes_cat"])
