"""
Explications en langage simple : quels facteurs pèsent le plus dans un score ?
"""

import pandas as pd

from src.modele import contributions, valeurs_standardisees
from src.textes import MODALITES_FR, libelle, valeur_lisible


def facteurs_principaux(modele, ligne, nombre=5):
    """
    Les `nombre` variables qui pèsent le plus dans le score d'UN employé.

    `ligne` : DataFrame d'une seule ligne (les 26 colonnes).
    Renvoie un tableau avec : variable, contribution, libellé, valeur lisible, position
    par rapport à la moyenne (variables numériques) et phrase d'explication.
    """
    contrib = contributions(modele, ligne).iloc[0]
    ecarts = valeurs_standardisees(modele, ligne).iloc[0]
    choisies = contrib.abs().sort_values(ascending=False).index[:nombre]

    lignes = []
    for var in choisies:
        c = contrib[var]
        valeur = valeur_lisible(var, ligne.iloc[0][var])
        effet = "augmente le risque" if c > 0 else "diminue le risque"
        position = ""
        if var in ecarts.index:  # variable numérique : on situe la valeur par rapport à la moyenne
            position = ", au-dessus de la moyenne" if ecarts[var] > 0 else ", en dessous de la moyenne"
        lignes.append({"variable": var, "contribution": c, "libelle": libelle(var), "valeur": valeur,
                       "position": position,
                       "phrase": f"{libelle(var)} : {valeur}{position} → {effet}."})
    return pd.DataFrame(lignes)


def facteur_principal_par_ligne(modele, X):
    """Pour chaque employé, la variable qui augmente le plus son risque (ou « — » s'il n'y en a pas)."""
    contrib = contributions(modele, X)
    resultat = []
    for i, ligne in contrib.iterrows():
        var = ligne.idxmax()
        if ligne[var] <= 0:
            resultat.append("—")
        else:
            resultat.append(f"{libelle(var)} : {valeur_lisible(var, X.loc[i, var])}")
    return pd.Series(resultat, index=X.index)


def traduire_colonne_preparee(nom):
    """'MaritalStatus_Single' -> 'Statut marital : Célibataire' ; 'Age' -> 'Âge'."""
    for var, modalites in MODALITES_FR.items():
        if nom.startswith(var + "_"):
            modalite = nom[len(var) + 1:]
            return f"{libelle(var)} : {modalites.get(modalite, modalite)}"
    return libelle(nom)
