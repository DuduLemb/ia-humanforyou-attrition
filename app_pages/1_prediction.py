"""
Page 2 : prédiction pour un employé.
Le formulaire est groupé par thèmes ; le résultat se met à jour à chaque modification.
"""

from pathlib import Path

import pandas as pd
import streamlit as st

from src.explications import facteurs_principaux
from src.graphiques import barres_facteurs, jauge
from src.modele import (SEUIL_DEFAUT, charger_metriques, charger_modele, colonnes_entree, niveau,
                        scores, taux_reel_par_niveau)
from src.style import CONFIG_PLOTLY, badge, fmt, pct
from src.textes import AIDES, ECHELLES, GROUPES, MODALITES_FR, UNITES, libelle

modele = charger_modele()
m = charger_metriques()
infos = m["colonnes"]
EXEMPLE = Path(__file__).resolve().parent.parent / "data" / "exemple.csv"


@st.cache_data
def charger_exemple():
    return pd.read_csv(EXEMPLE)


def valeur_par_defaut(col):
    """Valeur « typique » : médiane (nombres) ou modalité la plus fréquente (textes)."""
    if infos[col]["type"] == "categorielle":
        return infos[col]["plus_frequente"]
    if col == "HeuresMoyennes":
        return round(infos[col]["mediane"], 1)
    return int(infos[col]["mediane"])


def remplir():
    """Pré-remplit le formulaire avec le profil choisi dans la liste « Partir de »."""
    choix = st.session_state["source"]
    exemple = charger_exemple()
    for col in colonnes_entree(modele):
        valeur = valeur_par_defaut(col)
        if choix != "type":
            brut = exemple.loc[exemple["EmployeeID"] == choix, col].iloc[0]
            if pd.notna(brut):  # valeur manquante dans l'exemple -> valeur typique
                valeur = round(float(brut), 1) if col == "HeuresMoyennes" else (
                    brut if infos[col]["type"] == "categorielle" else int(brut))
        st.session_state[f"f_{col}"] = valeur


# Garde les valeurs saisies quand on change de page, et initialise la première fois
for cle in [k for k in st.session_state if str(k).startswith("f_")]:
    st.session_state[cle] = st.session_state[cle]
if "f_Age" not in st.session_state:
    st.session_state["source"] = "type"
    remplir()


def champ(col):
    """Affiche le bon type de champ pour une colonne et renvoie la valeur saisie."""
    cle, aide = f"f_{col}", AIDES.get(col)
    titre = libelle(col) + (f" ({UNITES[col]})" if col in UNITES and col != "MonthlyIncome" else "")
    info = infos[col]

    if info["type"] == "categorielle":
        traduction = MODALITES_FR[col]
        options = info["modalites"]
        if len(options) <= 3:
            return st.radio(titre, options, key=cle, help=aide, horizontal=True,
                            format_func=traduction.get)
        return st.selectbox(titre, options, key=cle, help=aide, format_func=traduction.get)

    if col in ECHELLES:
        options = list(range(int(info["min"]), int(info["max"]) + 1))
        if col == "Education":
            return st.selectbox(titre, options, key=cle, help=aide, format_func=ECHELLES[col].get)
        return st.select_slider(titre, options, key=cle, help=aide, format_func=ECHELLES[col].get)

    if col == "MonthlyIncome":
        return st.number_input(f"{titre} (roupies)", min_value=10000, max_value=200000, step=1000,
                               key=cle, help=aide)
    if col == "HeuresMoyennes":
        return st.slider(titre, min_value=5.9, max_value=11.1, step=0.1, format="%.1f",
                         key=cle, help=aide)
    return st.slider(titre, min_value=int(info["min"]), max_value=int(info["max"]), key=cle,
                     help=aide)


# ---------------------------------------------------------------------------
st.title("Prédiction individuelle")
st.markdown("Renseignez la situation d'un employé : le score de risque et ses principaux facteurs "
            "se mettent à jour automatiquement.")

exemple = charger_exemple()
choix_sources = ["type"] + exemple["EmployeeID"].tolist()
st.selectbox("Partir de :", choix_sources, key="source", on_change=remplir,
             format_func=lambda s: "Profil type (valeurs les plus courantes)" if s == "type"
             else f"Exemple : employé n° {s}",
             help="Pré-remplit le formulaire. Vous pouvez ensuite modifier chaque valeur.")

gauche, droite = st.columns([5, 4], gap="large")

with gauche:
    valeurs = {}
    onglets = st.tabs(list(GROUPES))
    for onglet, (theme, colonnes) in zip(onglets, GROUPES.items()):
        with onglet:
            c1, c2 = st.columns(2)
            for i, col in enumerate(colonnes):
                with (c1 if i % 2 == 0 else c2):
                    valeurs[col] = champ(col)
    st.caption("Astuce : les 5 onglets regroupent les 26 informations utilisées par le modèle. "
               "Les valeurs proposées par défaut sont les plus courantes dans l'entreprise.")

ligne = pd.DataFrame([valeurs])[colonnes_entree(modele)]
for col in m["colonnes_num"]:
    ligne[col] = ligne[col].astype(float)

score = float(scores(modele, ligne)[0])
nom, couleur, fond = niveau(score)
taux = {t["niveau"]: t["taux"] for t in taux_reel_par_niveau(m)}

with droite:
    with st.container(border=True):
        st.markdown("#### Score de risque de départ")
        st.plotly_chart(jauge(score), config=CONFIG_PLOTLY, theme=None)
        st.markdown(f"<div style='text-align:center; margin-top:-.5rem'>"
                    f"{badge('Risque ' + nom.lower(), couleur, fond)}</div>", unsafe_allow_html=True)
        alerte = "déclencherait une alerte" if score >= SEUIL_DEFAUT else "ne déclencherait pas d'alerte"
        st.markdown(
            f"<p style='text-align:center; margin-top:.6rem'>Au seuil de décision "
            f"{fmt(SEUIL_DEFAUT, 1)}, ce profil <b>{alerte}</b>.<br><span class='secondaire'>"
            f"Dans les données d'entraînement, {pct(taux[nom])} des employés de ce niveau sont "
            f"réellement partis (moyenne : {pct(m['donnees']['taux_depart'])}).</span></p>",
            unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown("#### Les 5 facteurs qui pèsent le plus")
        facteurs = facteurs_principaux(modele, ligne)
        st.markdown(barres_facteurs(facteurs), unsafe_allow_html=True)

    with st.expander("Comment lire ce résultat ?"):
        st.markdown(
            f"- **Le score n'est pas une probabilité.** Le modèle a été entraîné en donnant plus de "
            f"poids aux départs (pour en rater moins) : ses scores sont donc plus élevés que le vrai "
            f"risque. Comparez-les entre employés, et fiez-vous au taux réel indiqué sous la jauge.\n"
            f"- **Niveaux** : faible sous 0,5 ; moyen de 0,5 à 0,7 ; élevé à partir de 0,7. "
            f"Une alerte est déclenchée dès 0,5 (seuil de décision du modèle, trait bleu foncé sur "
            f"la jauge), donc pour les niveaux moyen et élevé.\n"
            f"- **Facteurs** : chaque barre = coefficient du modèle × valeur de l'employé ramenée à "
            f"l'échelle commune (0 = employé moyen). Rouge : pousse vers le départ ; vert : vers le "
            f"maintien.\n"
            f"- Ce sont des **liens statistiques**, pas des causes. Le score sert à ouvrir une "
            f"discussion, jamais à décider seul.")
