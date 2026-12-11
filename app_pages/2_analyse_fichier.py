"""
Page 3 : analyse d'un fichier CSV de plusieurs employés.
Vérification des colonnes, tableau trié par risque, seuil d'alerte réglable, export.
"""

from pathlib import Path

import pandas as pd
import streamlit as st

from src.explications import facteur_principal_par_ligne
from src.modele import (SEUIL_DEFAUT, charger_metriques, charger_modele, ligne_seuil, niveau,
                        scores)
from src.style import carte, encadre, fmt, pct
from src.textes import AIDES, ECHELLES, MODALITES_FR, VALEURS_ADMISES, libelle
from src.validation import lire_csv, modele_vide, valider

modele = charger_modele()
m = charger_metriques()
EXEMPLE = Path(__file__).resolve().parent.parent / "data" / "exemple.csv"

st.title("Analyse d'un fichier")
st.markdown("Calculez le score de risque de **plusieurs employés à la fois** à partir d'un fichier CSV, "
            "puis choisissez combien de personnes la DRH peut rencontrer.")

# ---------------------------------------------------------------------------
# Étape 1 : préparer le fichier
# ---------------------------------------------------------------------------
st.subheader("1. Préparer le fichier")
c1, c2 = st.columns(2)
with c1:
    st.download_button(
        "Télécharger le modèle de fichier (vide)",
        modele_vide(m).to_csv(index=False).encode("utf-8-sig"),
        file_name="modele_employes.csv", mime="text/csv", icon=":material/download:",
        width="stretch", help="Une ligne d'en-tête avec les 27 colonnes, à remplir dans Excel.")
with c2:
    st.download_button(
        "Télécharger le fichier d'exemple (50 employés)", EXEMPLE.read_bytes(),
        file_name="exemple_employes.csv", mime="text/csv", icon=":material/download:",
        width="stretch")


def description_colonnes():
    """Tableau d'aide : nom exact, signification, valeurs acceptées."""
    lignes = [{"Colonne": "EmployeeID", "Signification": "Identifiant de l'employé (facultatif)",
               "Valeurs acceptées": "texte ou nombre"}]
    for col in m["colonnes_num"] + m["colonnes_cat"]:
        info = m["colonnes"][col]
        if col in MODALITES_FR:
            valeurs = ", ".join(info["modalites"])
        elif col in ECHELLES:
            valeurs = " ; ".join(f"{k} = {v}" for k, v in ECHELLES[col].items())
        elif col in VALEURS_ADMISES:
            valeurs = ", ".join(str(v) for v in VALEURS_ADMISES[col])
        else:
            valeurs = f"nombre (de {info['min']:g} à {info['max']:g} dans les données)".replace(".", ",")
        lignes.append({"Colonne": col, "Signification": f"{libelle(col)} — {AIDES.get(col, '')}",
                       "Valeurs acceptées": valeurs})
    return pd.DataFrame(lignes)


with st.expander("Voir les colonnes attendues et leurs valeurs"):
    st.markdown("Les noms de colonnes doivent être **exactement** ceux-ci (en anglais, comme dans les "
                "fichiers RH d'origine). Séparateur « , » ou « ; » accepté. Les cases vides sont "
                "autorisées : elles sont remplacées par une valeur typique.")
    st.dataframe(description_colonnes(), hide_index=True, width="stretch")

# ---------------------------------------------------------------------------
# Étape 2 : téléverser et vérifier
# ---------------------------------------------------------------------------
st.subheader("2. Téléverser et vérifier")
fichier = st.file_uploader("Fichier CSV des employés", type=["csv"],
                           help="Le fichier est traité en mémoire et n'est pas enregistré.")
utiliser_exemple = st.toggle("Utiliser le fichier d'exemple", key="exemple_actif",
                             disabled=fichier is not None)

if fichier is not None:
    contenu, nom_fichier = fichier.getvalue(), fichier.name
elif utiliser_exemple:
    contenu, nom_fichier = EXEMPLE.read_bytes(), "exemple_employes.csv"
else:
    st.info("Téléversez un fichier, ou activez le fichier d'exemple pour essayer.",
            icon=":material/info:")
    st.stop()

try:
    brut = lire_csv(contenu)
except Exception as erreur:  # fichier illisible : message simple plutôt qu'une trace Python
    st.error(f"Impossible de lire « {nom_fichier} » comme un fichier CSV. Vérifiez qu'il s'agit bien "
             f"d'un CSV (Excel : Fichier > Enregistrer sous > CSV). Détail : {erreur}")
    st.stop()

resultat = valider(brut, m)
if not resultat.valide:
    st.error(f"Le fichier « {nom_fichier} » ne peut pas être analysé. "
             "Corrigez les points suivants puis téléversez-le à nouveau :", icon=":material/error:")
    for e in resultat.erreurs:
        st.markdown(f"- {e}")
    st.stop()

st.success(f"Fichier « {nom_fichier} » vérifié : {len(resultat.donnees)} employé(s), "
           "26 colonnes reconnues.", icon=":material/check_circle:")
for a in resultat.avertissements:
    st.warning(a, icon=":material/warning:")

# ---------------------------------------------------------------------------
# Étape 3 : résultats
# ---------------------------------------------------------------------------
X = resultat.donnees
s = scores(modele, X)
tableau = pd.DataFrame({
    "Employé": resultat.identifiants.values,
    "Score": s,
    "Niveau": [niveau(v)[0] for v in s],
    "Facteur principal": facteur_principal_par_ligne(modele, X).values,
    "Métier": X["JobRole"].map(MODALITES_FR["JobRole"]).fillna("—").values,
    "Département": X["Department"].map(MODALITES_FR["Department"]).fillna("—").values,
}).sort_values("Score", ascending=False).reset_index(drop=True)

st.subheader("3. Choisir le seuil d'alerte")
seuil = st.slider("Seuil de décision : un employé est signalé si son score est supérieur ou égal à",
                  min_value=0.05, max_value=0.95, value=SEUIL_DEFAUT, step=0.05, format="%.2f",
                  help="Plus le seuil est bas, plus on repère de départs, mais plus il y a de fausses "
                       "alertes. 0,5 est le seuil du modèle.")
tableau["Alerte"] = tableau["Score"] >= seuil
n_alertes, total = int(tableau["Alerte"].sum()), len(tableau)
ref = ligne_seuil(m, round(seuil, 2))

c1, c2, c3 = st.columns(3)
with c1:
    carte(f"{n_alertes}", "personne(s) à rencontrer", f"sur {total} employés ({pct(n_alertes / total)})")
with c2:
    carte(pct(ref["rappel"]), "des départs repérés", "à ce seuil, sur les données d'entraînement")
with c3:
    carte(pct(ref["precision"]), "des alertes justifiées",
          "à ce seuil : part des alertes qui étaient de vrais départs")

encadre(f"Au seuil <b>{fmt(seuil)}</b>, la DRH peut contacter <b>{n_alertes} personne(s)</b>. "
        f"D'après les tests du modèle, environ {round(ref['precision'] * 10)} alerte(s) sur 10 "
        f"correspondent à un vrai départ : ces échanges doivent rester bienveillants et sans "
        f"conséquence négative pour l'employé.")

st.subheader("4. Résultats")
seulement_alertes = st.toggle("Afficher uniquement les alertes", value=False)
affichage = tableau[tableau["Alerte"]] if seulement_alertes else tableau


def colorer(niveau_texte):
    couleurs = {"Faible": "#E6F2EA", "Moyen": "#FBF0E0", "Élevé": "#F6E3E2"}
    return f"background-color: {couleurs.get(niveau_texte, 'white')}"


st.dataframe(
    affichage.style.map(colorer, subset=["Niveau"]),
    hide_index=True, width="stretch",
    column_order=["Employé", "Score", "Niveau", "Alerte", "Facteur principal", "Métier", "Département"],
    column_config={
        "Score": st.column_config.ProgressColumn("Score de risque", min_value=0, max_value=1,
                                                 format="%.2f"),
        "Alerte": st.column_config.CheckboxColumn("Alerte"),
        "Facteur principal": st.column_config.TextColumn(
            "Facteur principal", help="La variable qui augmente le plus le score de cet employé."),
    },
)

# Export : données d'origine + résultats, trié par risque (format Excel français)
export = brut.loc[X.index].copy()
export.insert(0, "Score", s.round(3))
export.insert(1, "Niveau", [niveau(v)[0] for v in s])
export.insert(2, "Alerte", ["Oui" if v >= seuil else "Non" for v in s])
export.insert(3, "Facteur principal", facteur_principal_par_ligne(modele, X).values)
export = export.sort_values("Score", ascending=False)
st.download_button(
    "Exporter les résultats (CSV compatible Excel)",
    export.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
    file_name=f"resultats_risque_seuil_{seuil:.2f}.csv".replace("0.", "0_"), mime="text/csv",
    icon=":material/file_download:", type="primary")
st.caption("Fichier confidentiel : à conserver dans un espace RH à accès restreint et à supprimer "
           "après usage.")
