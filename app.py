"""
Application Streamlit « IA for HumanForYou » : point d'entrée.

Ce fichier :
  1. configure la page et applique la charte graphique ;
  2. définit la page d'accueil ;
  3. déclare la navigation entre les 5 pages.

Lancement : streamlit run app.py
"""

import sklearn
import streamlit as st

from src.modele import charger_metriques
from src.style import (DOSSIER_ASSETS, appliquer_style, carte, encadre, fmt, logo_html, pct,
                       pied_de_page)

st.set_page_config(page_title="IA for HumanForYou", page_icon=str(DOSSIER_ASSETS / "cesi_icone.png"),
                   layout="wide", initial_sidebar_state="auto")


def accueil():
    m = charger_metriques()

    # Bandeau jaune CESI : titre, présentation en 3 phrases et logo
    st.markdown(
        "<div class='hero'><div class='texte'>"
        "<div class='titre'>Repérer les risques de départ pour agir à temps</div>"
        "<p>HumanForYou voit partir environ 15 % de ses employés chaque année, ce qui retarde les "
        "projets et mobilise fortement les ressources humaines. "
        "Cette application utilise un modèle d'apprentissage automatique, entraîné sur les données RH "
        "de 2015, pour calculer un <b>score de risque de départ</b> et montrer les facteurs qui pèsent "
        "le plus. Elle aide la DRH à <b>prioriser des échanges et des actions collectives</b> : elle ne "
        "décide jamais à la place d'un humain.</p></div>"
        f"{logo_html('cesi_logo_jaune.png')}</div>", unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    with c1:
        carte(pct(m["donnees"]["taux_depart"]), "des employés sont partis",
              "en 2016 (711 lignes sur 4 410)")
    with c2:
        carte(fmt(m["cv"]["Rappel"], 3), "de rappel",
              "environ 7 départs sur 10 sont repérés (validation croisée)")
    with c3:
        carte(f"{m['donnees']['profils']:,}".replace(",", " "), "profils d'employés",
              "distincts : les 4 410 lignes sont 1 470 profils copiés 3 fois")

    st.subheader("Mode d'emploi en 3 étapes")
    etapes = [
        ("1", "Tester un profil", "Renseignez la situation d'un employé et lisez son score et ses "
         "principaux facteurs de risque.", "app_pages/1_prediction.py", "Prédiction individuelle"),
        ("2", "Analyser un fichier", "Téléversez un CSV de plusieurs employés, choisissez le seuil "
         "d'alerte et exportez les résultats.", "app_pages/2_analyse_fichier.py", "Analyse d'un fichier"),
        ("3", "Comprendre et encadrer", "Consultez la fiabilité du modèle et ses règles d'usage "
         "avant toute action.", "app_pages/3_performance.py", "Performance et méthode"),
    ]
    colonnes = st.columns(3)
    for col, (num, titre, texte, page, lien) in zip(colonnes, etapes):
        with col:
            st.markdown(f"<div class='etape'><div class='num'>{num}</div><h4 style='margin:0'>"
                        f"{titre}</h4><p>{texte}</p></div>", unsafe_allow_html=True)
            st.page_link(page, label=lien, icon=":material/arrow_forward:")

    st.subheader("Ce que montrent les données")
    encadre(
        "Les départs sont surtout liés aux <b>longues journées</b> (présence médiane de 8,2 h par jour "
        "chez ceux qui partent, contre 7,3 h), aux <b>années sans promotion</b>, aux "
        "<b>déplacements fréquents</b>, à une <b>satisfaction plus faible</b> et à un profil "
        "<b>jeune et peu ancien</b>. Le salaire seul ne ressort pas. "
        "Ce sont des liens statistiques, pas des causes prouvées.")


# --- Mise en page commune à toutes les pages ---
appliquer_style()

pages = [
    st.Page(accueil, title="Accueil", icon=":material/home:", default=True),
    st.Page("app_pages/1_prediction.py", title="Prédiction individuelle", icon=":material/person_search:"),
    st.Page("app_pages/2_analyse_fichier.py", title="Analyse d'un fichier", icon=":material/upload_file:"),
    st.Page("app_pages/3_performance.py", title="Performance et méthode", icon=":material/monitoring:"),
    st.Page("app_pages/4_ethique.py", title="Éthique et limites", icon=":material/balance:"),
]
navigation = st.navigation(pages)

with st.sidebar:
    st.caption("Outil d'aide à la décision collective. Le score ne doit jamais servir seul "
               "à prendre une décision sur un employé.")
    if sklearn.__version__ != charger_metriques()["version_sklearn"]:
        st.warning(f"Version de scikit-learn différente de celle de l'entraînement "
                   f"({sklearn.__version__} au lieu de {charger_metriques()['version_sklearn']}).")

navigation.run()
pied_de_page()
