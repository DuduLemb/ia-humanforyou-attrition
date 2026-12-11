"""
Page 4 : performance du modèle et méthode suivie.
Tous les chiffres viennent du notebook (recalculés par train_model.py).
"""

import pandas as pd
import streamlit as st

from src.explications import traduire_colonne_preparee
from src.graphiques import (coefficients, courbe_roc, courbe_seuils, importance_melange,
                            matrice_confusion)
from src.modele import charger_metriques
from src.style import CONFIG_PLOTLY, carte, encadre, fmt

m = charger_metriques()
cv, test = m["cv"], m["test"]

st.title("Performance et méthode")
st.markdown("Le modèle retenu est une **régression logistique** réglée (`class_weight=\"balanced\"`, "
            "`C = 0,01`). Les chiffres ci-dessous sont mesurés en **validation croisée** sur le "
            "Train_set (5 parties, découpage par profil), comme dans le notebook.")

encadre("<b>Message honnête :</b> la performance du modèle est <b>modeste</b> (F1 = "
        f"{fmt(cv['F1'])}). Il repère environ 7 départs sur 10, mais environ 2 alertes sur 3 sont "
        "de fausses alertes. Il est utile pour <b>prioriser</b> des échanges et des actions "
        "collectives ; il ne doit <b>jamais être utilisé seul</b> pour juger un employé.", alerte=True)

c1, c2, c3, c4 = st.columns(4)
with c1:
    carte(fmt(cv["Rappel"], 3), "Rappel", "Sur 10 départs réels, le modèle en repère environ 7.")
with c2:
    carte(fmt(cv["Précision"], 3), "Précision",
          "Sur 10 alertes, 3 à 4 concernent un employé réellement parti.")
with c3:
    carte(fmt(cv["F1"], 3), "F1", "Compromis entre rappel et précision (0 = nul, 1 = parfait).")
with c4:
    carte(fmt(cv["AUC"], 3), "AUC", "Capacité à classer un partant avant un restant "
          "(0,5 = hasard, 1 = parfait).")

st.write("")
onglets = st.tabs(["Matrice de confusion", "Courbe ROC", "Seuil de décision", "Variables importantes",
                   "Méthode et choix du modèle"])

# --- Matrice de confusion ---
with onglets[0]:
    jeu = st.radio("Données", ["Validation croisée (Train_set, 3 528 lignes)",
                               "Test_set (882 lignes, utilisé une seule fois)"], horizontal=True)
    if jeu.startswith("Validation"):
        matrice, titre = m["matrice_cv"], "Validation croisée, seuil 0,5"
    else:
        matrice, titre = m["matrice_test"], "Test_set, seuil 0,5"
    g, d = st.columns([3, 2], gap="large")
    with g:
        st.plotly_chart(matrice_confusion(matrice, titre), config=CONFIG_PLOTLY, theme=None)
    with d:
        (vn, fp), (fn, vp) = matrice
        st.markdown(
            f"**Comment la lire ?**\n\n"
            f"- **{vp}** départs repérés sur {vp + fn} départs réels ;\n"
            f"- **{fn}** départs manqués ;\n"
            f"- **{fp}** fausses alertes sur {vn + fp} employés restés ;\n"
            f"- **{vn}** employés restés correctement classés.\n\n"
            f"Le modèle préfère une fausse alerte (un entretien de plus) à un départ manqué "
            f"(un projet retardé, un recrutement).")
    st.markdown("**Comparaison validation croisée / Test_set**")
    comparaison = pd.DataFrame({"Validation croisée (Train_set)": cv, "Test_set": test}).loc[
        ["Accuracy", "Précision", "Rappel", "F1", "AUC"]].round(3)
    st.dataframe(comparaison, width="stretch")
    st.caption("Sur le Test_set, le rappel baisse (0,583 contre 0,725) mais l'AUC et la précision "
               "restent stables. Le Test_set ne contient que 48 profils de départ différents "
               "(144 lignes ÷ 3) : cette mesure est peu précise.")

# --- Courbe ROC ---
with onglets[1]:
    g, d = st.columns([3, 2], gap="large")
    with g:
        st.plotly_chart(courbe_roc(m["roc_cv"]), config=CONFIG_PLOTLY, theme=None)
    with d:
        st.markdown(
            "La courbe montre, pour tous les seuils possibles, la part de départs repérés en fonction "
            "de la part de fausses alertes.\n\n"
            "- La **diagonale** correspond au hasard (AUC = 0,5).\n"
            "- Une courbe collée au **coin en haut à gauche** serait parfaite (AUC = 1).\n\n"
            f"Notre courbe (AUC = {fmt(m['roc_cv']['auc'])}) est nettement au-dessus du hasard, "
            "mais loin du coin : le modèle sépare **moyennement bien** les deux groupes.")

# --- Seuil de décision ---
with onglets[2]:
    st.markdown("Le seuil de décision fixe à partir de quel score on signale un employé. "
                "C'est un **choix de la DRH**, selon le nombre d'entretiens qu'elle peut mener.")
    st.plotly_chart(courbe_seuils(m["seuils"], 0.5), config=CONFIG_PLOTLY, theme=None)
    tableau = pd.DataFrame([s for s in m["seuils"] if s["seuil"] in (0.3, 0.4, 0.5, 0.6, 0.7)])
    tableau = tableau.rename(columns={"seuil": "Seuil", "precision": "Précision", "rappel": "Rappel",
                                      "f1": "F1", "alertes": "Nombre d'alertes"}).round(3)
    st.dataframe(tableau, hide_index=True, width="stretch")
    st.caption("Validation croisée sur le Train_set (3 528 lignes dont 567 départs). Le seuil 0,5 "
               "(retenu) est un bon compromis ; 0,6 donne le meilleur F1 avec moins d'alertes.")

# --- Variables importantes ---
with onglets[3]:
    st.markdown("**Importance par mélange** (Test_set)")
    st.caption("De combien l'AUC baisse si l'on mélange au hasard les valeurs d'une variable : "
               "plus la barre est longue, plus le modèle a besoin de cette variable.")
    st.plotly_chart(importance_melange(m["importance"]), config=CONFIG_PLOTLY, theme=None)
    st.markdown("**Coefficients du modèle** (sens de l'effet)")
    st.caption("Rouge : associé à plus de départs ; vert d'eau : à moins de départs. Les variables "
               "sont standardisées, donc comparables entre elles.")
    st.plotly_chart(coefficients(m["coefficients"], traduire_colonne_preparee),
                    config=CONFIG_PLOTLY, theme=None)
    encadre("<b>À retenir :</b> les heures de présence par jour sont la variable la plus importante "
            "(plus la journée est longue, plus le risque est élevé), suivies des années sans promotion, "
            "du statut marital (célibataire), des déplacements fréquents et de la satisfaction. "
            "Ce sont des <b>liens statistiques, pas des causes</b> ; les variables liées entre elles "
            "(âge, ancienneté, expérience) se partagent l'effet.")

# --- Méthode ---
with onglets[4]:
    st.markdown(
        "**Démarche suivie dans le notebook**\n\n"
        "1. **Données** : fusion de 5 fichiers par `EmployeeID` ; 2 variables créées à partir des "
        "badges (`HeuresMoyennes`, `JoursAbsence`) ; 3 colonnes constantes retirées.\n"
        "2. **Contrôle qualité** : les 4 410 lignes sont 1 470 profils copiés 3 fois. Le découpage "
        "Train / Test et la validation croisée se font donc **par profil** "
        "(`StratifiedGroupKFold`), sinon le modèle « reconnaît » des employés déjà vus "
        "(F1 de 0,97 avec un découpage au hasard, contre 0,14 par profil pour la forêt aléatoire).\n"
        "3. **Préparation** (dans un Pipeline, sans fuite de données) : valeurs manquantes remplacées "
        "par la médiane ou la valeur la plus fréquente, standardisation des nombres, one-hot des "
        "6 variables textes → 46 colonnes.\n"
        "4. **Modèles comparés** à une référence, puis améliorés (poids des classes, réglage des "
        "hyperparamètres avec `GridSearchCV`, choix du seuil).")
    st.markdown("**Résultats en validation croisée (notebook)**")
    modeles = pd.DataFrame(
        [["1. Référence (toujours « reste »)", 0.000, 0.000, 0.000, 0.500],
         ["2. Régression logistique", 0.611, 0.251, 0.349, 0.782],
         ["3. Perceptron", 0.422, 0.404, 0.356, 0.699],
         ["4. Arbre de décision", 0.446, 0.261, 0.328, 0.695],
         ["5. Forêt aléatoire", 0.739, 0.164, 0.266, 0.771],
         ["6. Rég. logistique équilibrée", 0.328, 0.689, 0.444, 0.775],
         ["7. Arbre équilibré", 0.301, 0.503, 0.375, 0.635],
         ["8. Forêt équilibrée", 0.666, 0.187, 0.289, 0.759],
         ["9. Rég. logistique réglée (retenue)", 0.349, 0.725, 0.471, 0.781],
         ["10. Forêt réglée", 0.439, 0.585, 0.500, 0.772]],
        columns=["Modèle", "Précision", "Rappel", "F1", "AUC"])
    st.dataframe(modeles.style.apply(
        lambda l: ["background-color: #E3F2F0; font-weight: 600" if "retenue" in l["Modèle"] else ""
                   for _ in l], axis=1).format(precision=3),
        hide_index=True, width="stretch")
    st.markdown(
        "**Pourquoi la régression logistique réglée ?**\n\n"
        "- **Besoin du client** : repérer un maximum de départs, car un départ coûte cher (projets en "
        "retard, recrutement, formation). Elle a le meilleur **rappel** (0,725).\n"
        "- **Performance** : F1 et AUC équivalents à la forêt réglée (écart de F1 de 0,03, plus petit "
        "que l'écart-type d'environ 0,05 à 0,07).\n"
        "- **Lisibilité** : ses coefficients donnent le sens de l'effet de chaque variable, ce qui "
        "permet d'expliquer chaque score à la DRH.")
