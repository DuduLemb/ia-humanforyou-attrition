"""
Chargement du modèle, calcul du score de risque et explication des résultats.
"""

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

DOSSIER_MODELE = Path(__file__).resolve().parent.parent / "model"

# Seuil de décision du notebook : au-dessus, le modèle prédit « part »
SEUIL_DEFAUT = 0.5

# Niveaux de risque : (borne basse du score, nom, couleur, couleur de fond)
# Bornes choisies pour que chaque niveau ait un sens réel (validation croisée, Train_set) :
#   faible (< 0,5) : 6,7 % de départs ; moyen (0,5 à 0,7) : 24,3 % ; élevé (>= 0,7) : 57,0 %
#   (moyenne de l'entreprise : 16 %). Le seuil d'alerte 0,5 = niveau moyen ou élevé.
NIVEAUX = [
    (0.0, "Faible", "#4E9A6B", "#E6F2EA"),
    (0.5, "Moyen", "#D9963A", "#FBF0E0"),
    (0.7, "Élevé", "#C0504D", "#F6E3E2"),
]


@st.cache_resource
def charger_modele():
    """Charge le pipeline entraîné (une seule fois, puis gardé en mémoire)."""
    return joblib.load(DOSSIER_MODELE / "pipeline.joblib")


@st.cache_data
def charger_metriques():
    """Charge les chiffres calculés par train_model.py."""
    with open(DOSSIER_MODELE / "metriques.json", encoding="utf-8") as f:
        return json.load(f)


def colonnes_entree(modele):
    """Les 26 colonnes attendues par le modèle, dans l'ordre de l'entraînement."""
    return list(modele.feature_names_in_)


def scores(modele, X):
    """Score de risque (entre 0 et 1) pour chaque ligne de X."""
    return modele.predict_proba(X[colonnes_entree(modele)])[:, 1]


def niveau(score):
    """Renvoie (nom, couleur, fond) du niveau de risque correspondant au score."""
    choix = NIVEAUX[0]
    for borne, nom, couleur, fond in NIVEAUX:
        if score >= borne:
            choix = (borne, nom, couleur, fond)
    return choix[1], choix[2], choix[3]


def contributions(modele, X):
    """
    Contribution de chaque variable au score, pour chaque ligne de X.

    contribution = coefficient × valeur préparée
      - variable numérique : valeur standardisée (0 = moyenne des employés) ;
      - variable catégorielle : 1 pour la modalité de l'employé, 0 sinon.
    Une contribution positive pousse vers « part », négative vers « reste ».
    La somme des contributions + la constante du modèle donne le score avant
    transformation en nombre entre 0 et 1.

    Renvoie un tableau : une ligne par employé, une colonne par variable d'origine (26).
    """
    prep = modele.named_steps["prep"]
    coef = modele.named_steps["modele"].coef_[0]
    prepare = prep.transform(X[colonnes_entree(modele)])  # 46 colonnes préparées
    detail = prepare.values * coef

    # On regroupe les colonnes one-hot par variable d'origine (ex : MaritalStatus_Single -> MaritalStatus)
    cat = list(prep.transformers_[1][2])
    variables = []
    for nom in prep.get_feature_names_out():
        nom = nom.split("__", 1)[1]
        variables.append(next((c for c in cat if nom.startswith(c + "_")), nom))
    detail = pd.DataFrame(detail, columns=variables, index=X.index)
    return detail.T.groupby(level=0, sort=False).sum().T


def valeurs_standardisees(modele, X):
    """Valeurs standardisées des variables numériques (positif = au-dessus de la moyenne)."""
    prep = modele.named_steps["prep"]
    prepare = prep.transform(X[colonnes_entree(modele)])
    num = [c for c in prepare.columns if c.startswith("num__")]
    return prepare[num].rename(columns=lambda c: c.split("__", 1)[1])


def taux_reel_par_niveau(metriques):
    """
    Part d'employés réellement partis dans chaque niveau de risque,
    calculée à partir des prédictions en validation croisée (Train_set).
    """
    vrais_departs = sum(metriques["matrice_cv"][1])
    total = sum(sum(ligne) for ligne in metriques["matrice_cv"])
    par_seuil = {s["seuil"]: s for s in metriques["seuils"]}

    def au_dessus(borne):
        """(nombre d'employés, nombre de vrais départs) avec un score >= borne."""
        if borne == 0:
            return total, vrais_departs
        s = par_seuil[round(borne, 2)]
        return s["alertes"], round(s["rappel"] * vrais_departs)

    resultat = []
    bornes = [n[0] for n in NIVEAUX] + [None]
    for i, (borne, nom, couleur, fond) in enumerate(NIVEAUX):
        n_haut, d_haut = au_dessus(borne)
        n_bas, d_bas = au_dessus(bornes[i + 1]) if bornes[i + 1] is not None else (0, 0)
        effectif, departs = n_haut - n_bas, d_haut - d_bas
        resultat.append({"niveau": nom, "effectif": effectif, "departs": departs,
                         "taux": departs / effectif if effectif else np.nan})
    return resultat


def ligne_seuil(metriques, seuil):
    """Précision, rappel et nombre d'alertes en validation croisée pour un seuil donné."""
    return next(s for s in metriques["seuils"] if abs(s["seuil"] - seuil) < 1e-9)
