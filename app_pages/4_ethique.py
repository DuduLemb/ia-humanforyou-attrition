"""
Page 5 : éthique, limites et règles d'usage de l'outil.
"""

import pandas as pd
import streamlit as st

from src.modele import charger_metriques
from src.style import encadre, fmt

m = charger_metriques()
cv, sans = m["cv"], m["sans_sensibles"]

st.title("Éthique et limites")
encadre("<b>Principe :</b> cet outil est une <b>aide à la décision collective</b>. Il sert à repérer "
        "des situations à examiner et à orienter des actions pour tous (charge de travail, "
        "promotions, déplacements). <b>Aucune décision individuelle ne doit être prise "
        "automatiquement</b> à partir d'un score.")

g, d = st.columns(2, gap="large")
with g:
    with st.container(border=True):
        st.markdown("#### Usages prévus")
        st.markdown("- Proposer un **entretien de suivi**, sur la base du volontariat.\n"
                    "- Piloter des **actions collectives** : équilibrer la charge de travail, "
                    "planifier des points de carrière, limiter les déplacements.\n"
                    "- Suivre l'évolution globale du risque d'une année sur l'autre.")
with d:
    with st.container(border=True):
        st.markdown("#### Usages interdits")
        st.markdown("- Licencier, sanctionner, refuser une promotion ou une augmentation à cause "
                    "d'un score.\n"
                    "- Surveiller individuellement un employé ou diffuser son score à son manager "
                    "sans cadre.\n"
                    "- Utiliser le score seul, sans relecture humaine ni échange avec la personne.")

st.subheader("Variables sensibles : test sans elles")
st.markdown("L'âge, le genre et le statut marital peuvent conduire à des discriminations. Nous avons "
            "réentraîné le même modèle **sans ces 3 variables** :")
comparaison = pd.DataFrame({
    "Avec les 26 variables (modèle en ligne)": [cv["Rappel"], cv["F1"], cv["AUC"]],
    "Sans Age, Gender, MaritalStatus": [sans["Rappel"], sans["F1"], sans["AUC"]],
}, index=["Rappel", "F1", "AUC"]).round(3)
st.dataframe(comparaison, width="stretch")
st.markdown(
    f"La perte est **faible** (F1 de {fmt(cv['F1'], 3)} à {fmt(sans['F1'], 3)}) : on peut se passer "
    "de ces variables pour limiter le risque de discrimination. Le modèle en ligne les garde pour "
    "rester identique au notebook ; dans un usage réel, la version sans variables sensibles est "
    "recommandée. À noter : aucun lien entre le genre et les départs n'a été démontré "
    "(test du chi-deux, p = 0,53).")

st.subheader("Données de badge : le strict nécessaire")
st.markdown("Les horaires d'entrée et de sortie de toute l'année 2015 sont résumés en **2 variables "
            "seulement** : les heures de présence moyennes par jour et le nombre de jours sans badge. "
            "Aucun horaire journalier n'est conservé ni affiché. C'est le principe de "
            "**minimisation** : n'utiliser que ce qui est utile à l'objectif.")

st.subheader("Limites à garder en tête")
st.markdown(
    "- **Données générées** (issues d'un jeu Kaggle) : les résultats doivent être confirmés sur des "
    "données réelles.\n"
    "- **Peu de données** : 1 470 profils différents (chacun copié 3 fois), dont 237 départs.\n"
    "- **Une seule année** (départs de 2016) : les causes de départ peuvent changer.\n"
    "- **Corrélations, pas causes** : on ne prouve pas que les longues journées *provoquent* les "
    "départs.\n"
    "- **Performance modeste** : F1 de 0,471 ; sur le Test_set, le rappel descend à 0,583.\n"
    "- **Score non calibré** : il surestime le risque réel (effet du poids donné aux départs).\n"
    "- **Enquête facultative** : certaines réponses de satisfaction manquent.")

st.subheader("Protection des données (RGPD)")
st.markdown(
    "- **Finalité précise** : réduire les départs par des actions de prévention, et rien d'autre.\n"
    "- **Information des salariés** et des représentants du personnel avant toute mise en service.\n"
    "- **Pas de décision fondée uniquement sur un traitement automatisé** (article 22 du RGPD) : "
    "un humain relit et décide toujours.\n"
    "- **Analyse d'impact (AIPD)** à mener avant un usage réel : profilage de salariés.\n"
    "- **Accès restreint** aux scores (DRH uniquement), **durée de conservation** limitée, droits "
    "d'accès, de rectification et d'opposition des salariés.\n"
    "- L'application **n'enregistre aucun fichier** : les données téléversées sont traitées en "
    "mémoire, le temps de la session.\n"
    "- Cette version en ligne est une **démonstration** : n'y téléversez pas de données réelles "
    "d'employés. Un usage réel demanderait un hébergement interne sécurisé.\n"
    "- Le règlement européen sur l'IA (AI Act) classe les systèmes d'IA utilisés pour la gestion "
    "des travailleurs parmi les systèmes **à haut risque** (annexe III) : un tel outil devrait "
    "respecter ses exigences (supervision humaine, documentation, qualité des données).")

st.subheader("Points de contrôle proposés")
st.markdown(
    "1. **Relecture humaine** de chaque alerte avant tout contact.\n"
    "2. **Contrôle des écarts** entre groupes (genre, âge) à chaque nouvelle version du modèle.\n"
    "3. **Réentraînement annuel** avec les nouvelles données, et comparaison aux chiffres actuels.\n"
    "4. **Bilan d'usage** : nombre d'alertes, actions menées, retours des salariés.")
