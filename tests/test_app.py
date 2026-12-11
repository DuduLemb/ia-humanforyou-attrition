"""
Tests simples de l'application. Lancement : python -m pytest
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from src.explications import facteurs_principaux
from src.modele import (charger_metriques, charger_modele, colonnes_entree, contributions, niveau,
                        scores, taux_reel_par_niveau)
from src.validation import lire_csv, valider

RACINE = Path(__file__).resolve().parent.parent
EXEMPLE = RACINE / "data" / "exemple.csv"


@pytest.fixture(scope="module")
def modele():
    return charger_modele()


@pytest.fixture(scope="module")
def metriques():
    return charger_metriques()


# --- Modèle ---------------------------------------------------------------
def test_chargement_modele(modele, metriques):
    assert len(colonnes_entree(modele)) == 26
    assert modele.named_steps["modele"].C == 0.01
    assert modele.named_steps["modele"].class_weight == "balanced"
    assert modele.named_steps["prep"].transform(pd.read_csv(EXEMPLE)).shape[1] == 46


def test_chiffres_du_notebook(metriques):
    assert round(metriques["cv"]["Rappel"], 3) == 0.725
    assert round(metriques["cv"]["F1"], 3) == 0.471
    assert round(metriques["cv"]["AUC"], 3) == 0.781
    assert metriques["donnees"]["profils"] == 1470


# --- Validation du CSV ----------------------------------------------------
def test_exemple_valide(metriques):
    res = valider(lire_csv(EXEMPLE.read_bytes()), metriques)
    assert res.valide, res.erreurs
    assert len(res.donnees) == 50


def test_colonne_manquante(metriques):
    df = pd.read_csv(EXEMPLE).drop(columns=["HeuresMoyennes", "Age"])
    res = valider(df, metriques)
    assert not res.valide
    assert "2 colonne(s) manquante(s)" in res.erreurs[0]


def test_valeurs_incorrectes(metriques):
    df = pd.read_csv(EXEMPLE)
    df["Age"] = df["Age"].astype(object)
    df.loc[0, "Age"] = "trente"
    df["JobSatisfaction"] = df["JobSatisfaction"].astype(object)
    df.loc[1, "JobSatisfaction"] = 7
    df.loc[2, "MaritalStatus"] = "Pacsé"
    res = valider(df, metriques)
    texte = " ".join(res.erreurs)
    assert "doit contenir des nombres" in texte and "ligne(s) 2" in texte
    assert "accepte seulement 1, 2, 3, 4" in texte
    assert "Pacsé" in texte


def test_point_virgule_et_casse(metriques):
    """Export Excel français (« ; » et virgule décimale) et modalités en minuscules acceptés."""
    df = pd.read_csv(EXEMPLE)
    df["Gender"] = df["Gender"].str.lower()
    contenu = df.to_csv(index=False, sep=";", decimal=",").encode("cp1252")
    res = valider(lire_csv(contenu), metriques)
    assert res.valide, res.erreurs
    assert set(res.donnees["Gender"]) <= {"Female", "Male"}


def test_valeurs_manquantes_acceptees(metriques, modele):
    df = pd.read_csv(EXEMPLE)
    df.loc[0, ["JobSatisfaction", "BusinessTravel"]] = np.nan
    res = valider(df, metriques)
    assert res.valide and res.avertissements
    assert np.isfinite(scores(modele, res.donnees)).all()


# --- Prédiction -----------------------------------------------------------
def test_prediction_exemple(modele, metriques):
    res = valider(lire_csv(EXEMPLE.read_bytes()), metriques)
    s = scores(modele, res.donnees)
    assert len(s) == 50 and ((s >= 0) & (s <= 1)).all()
    assert niveau(0.49)[0] == "Faible" and niveau(0.5)[0] == "Moyen" and niveau(0.7)[0] == "Élevé"


def test_contributions_coherentes(modele, metriques):
    """Somme des contributions + constante = score du modèle avant la transformation 0-1."""
    X = valider(pd.read_csv(EXEMPLE), metriques).donnees
    total = contributions(modele, X).sum(axis=1) + modele.named_steps["modele"].intercept_[0]
    assert np.allclose(total, modele.decision_function(X[colonnes_entree(modele)]))
    assert len(facteurs_principaux(modele, X.iloc[[0]])) == 5


def test_taux_par_niveau(metriques):
    lignes = taux_reel_par_niveau(metriques)
    assert sum(l["effectif"] for l in lignes) == 3528
    assert sum(l["departs"] for l in lignes) == 567


# --- Pages (s'affichent sans erreur) --------------------------------------
@pytest.mark.parametrize("page", [None, "app_pages/1_prediction.py", "app_pages/2_analyse_fichier.py",
                                  "app_pages/3_performance.py", "app_pages/4_ethique.py"])
def test_pages_sans_erreur(page):
    app = AppTest.from_file(str(RACINE / "app.py"), default_timeout=60)
    app.run()
    if page:
        app.switch_page(page).run()
    assert not app.exception, app.exception


def test_analyse_du_fichier_exemple():
    """La page d'analyse affiche le tableau et le nombre d'alertes avec le fichier d'exemple."""
    app = AppTest.from_file(str(RACINE / "app.py"), default_timeout=60)
    app.run()
    app.switch_page("app_pages/2_analyse_fichier.py").run()
    app.toggle(key="exemple_actif").set_value(True).run()
    assert not app.exception, app.exception
    assert len(app.dataframe) >= 2  # aide sur les colonnes + résultats
    textes = " ".join(str(md.value) for md in app.markdown)
    assert "la DRH peut contacter" in textes
