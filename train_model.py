"""
Reconstruit le modèle final du projet « IA for HumanForYou » à partir des données brutes.

Ce script reprend EXACTEMENT les étapes du notebook (mêmes colonnes, même découpage,
mêmes réglages), puis :
  1. vérifie que l'on retrouve les chiffres du notebook (sinon il s'arrête) ;
  2. enregistre le modèle dans model/pipeline.joblib ;
  3. enregistre tous les chiffres et graphiques utiles à l'application dans model/metriques.json
     (l'application n'a donc jamais besoin des données complètes) ;
  4. crée un petit fichier d'exemple data/exemple.csv (50 profils, sans la colonne Attrition).

Utilisation :
    python train_model.py                      # données dans data/brut/
    python train_model.py --donnees chemin/    # données ailleurs

Les 5 fichiers attendus : general_data.csv, manager_survey_data.csv,
employee_survey_data.csv, in_time.csv, out_time.csv
"""

import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score, precision_score,
                             recall_score, roc_auc_score, roc_curve)
from sklearn.model_selection import (GridSearchCV, StratifiedGroupKFold, cross_val_predict,
                                     cross_validate)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

DOSSIER = Path(__file__).parent
SENSIBLES = ["Age", "Gender", "MaritalStatus"]

# Chiffres affichés dans le notebook (arrondis à 3 décimales) : le script doit les retrouver.
ATTENDUS = {
    "cv": {"Accuracy": 0.736, "Précision": 0.349, "Rappel": 0.725, "F1": 0.471, "AUC": 0.781},
    "test": {"Accuracy": 0.745, "Précision": 0.337, "Rappel": 0.583, "F1": 0.427, "AUC": 0.778},
    "sans_sensibles": {"Rappel": 0.719, "F1": 0.441, "AUC": 0.769},
}


# ---------------------------------------------------------------------------
# 1. Génération du jeu de données (notebook, partie 1)
# ---------------------------------------------------------------------------
def charger_donnees(dossier):
    """Fusionne les 5 fichiers et renvoie un DataFrame (une ligne par employé)."""
    dossier = Path(dossier)
    general = pd.read_csv(dossier / "general_data.csv")
    manager = pd.read_csv(dossier / "manager_survey_data.csv")
    enquete = pd.read_csv(dossier / "employee_survey_data.csv")
    in_time = pd.read_csv(dossier / "in_time.csv").rename(columns={"Unnamed: 0": "EmployeeID"})
    out_time = pd.read_csv(dossier / "out_time.csv").rename(columns={"Unnamed: 0": "EmployeeID"})

    # Badges : on enlève les jours où personne n'a badgé (jours fériés)
    in_time = in_time.set_index("EmployeeID").dropna(axis=1, how="all")
    out_time = out_time.set_index("EmployeeID").dropna(axis=1, how="all")
    # Durée de chaque journée en heures = sortie - entrée
    duree = out_time.apply(pd.to_datetime) - in_time.apply(pd.to_datetime)
    heures = duree.apply(lambda col: col.dt.total_seconds() / 3600)
    horaires = pd.DataFrame({
        "HeuresMoyennes": heures.mean(axis=1),     # temps de présence moyen par jour
        "JoursAbsence": heures.isna().sum(axis=1),  # jours sans badge
    }).reset_index()

    # Fusion avec EmployeeID, puis suppression des 3 colonnes constantes
    df = (general.merge(manager, on="EmployeeID")
                 .merge(enquete, on="EmployeeID")
                 .merge(horaires, on="EmployeeID"))
    df = df.drop(columns=["EmployeeCount", "Over18", "StandardHours"])
    df["Attrition"] = df["Attrition"].map({"No": 0, "Yes": 1})  # 1 = l'employé est parti
    return df


# ---------------------------------------------------------------------------
# 3. Préparation (pipeline) - identique au notebook
# ---------------------------------------------------------------------------
def faire_preprocessing(colonnes_num, colonnes_cat):
    """Imputation + standardisation des nombres, imputation + one-hot des textes."""
    return ColumnTransformer([
        ("num", Pipeline([("imputation", SimpleImputer(strategy="median")),
                          ("scaling", StandardScaler())]), colonnes_num),
        ("cat", Pipeline([("imputation", SimpleImputer(strategy="most_frequent")),
                          ("encodage", OneHotEncoder(handle_unknown="ignore", sparse_output=False))]),
         colonnes_cat),
    ]).set_output(transform="pandas")


def moyenne_cv(pipe, X, y, cv, groupes):
    """Moyenne des indicateurs sur les 5 parties de la validation croisée."""
    res = cross_validate(pipe, X, y, cv=cv, groups=groupes,
                         scoring=["accuracy", "precision", "recall", "f1", "roc_auc"])
    return {"Accuracy": res["test_accuracy"].mean(), "Précision": res["test_precision"].mean(),
            "Rappel": res["test_recall"].mean(), "F1": res["test_f1"].mean(),
            "AUC": res["test_roc_auc"].mean(), "F1 écart-type": res["test_f1"].std()}


def verifier(nom, obtenus, attendus):
    """Compare aux chiffres du notebook (3 décimales). Renvoie True si tout correspond."""
    ok = True
    for cle, valeur in attendus.items():
        egal = round(obtenus[cle], 3) == valeur
        ok = ok and egal
        print(f"  {nom:16s} {cle:10s} notebook={valeur:.3f}  obtenu={obtenus[cle]:.3f}  "
              f"{'OK' if egal else 'DIFFÉRENT'}")
    return ok


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--donnees", default=DOSSIER / "data" / "brut",
                        help="dossier contenant les 5 fichiers CSV")
    args = parser.parse_args()

    print("Chargement des données...")
    df = charger_donnees(args.donnees)
    print("  ", df.shape, "(attendu : 4410 lignes, 28 colonnes)")

    # 1 470 profils copiés 3 fois : employés 1, 1471, 2941 -> même profil
    profil = (df["EmployeeID"] - 1) % 1470

    X = df.drop(columns=["Attrition", "EmployeeID"])
    y = df["Attrition"]
    colonnes_num = list(X.select_dtypes("number").columns)
    colonnes_cat = list(X.select_dtypes(exclude="number").columns)
    print(f"   {len(colonnes_num)} variables numériques, {len(colonnes_cat)} catégorielles")

    # Découpage Train / Test : 20 % des profils en test, stratifié et par profil
    decoupage = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    idx_train, idx_test = next(decoupage.split(X, y, groups=profil))
    X_train, X_test = X.iloc[idx_train], X.iloc[idx_test]
    y_train, y_test = y.iloc[idx_train], y.iloc[idx_test]
    g_train = profil.iloc[idx_train]
    print("   Train :", X_train.shape, "| Test :", X_test.shape)

    validation = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    preprocessing = faire_preprocessing(colonnes_num, colonnes_cat)

    # Réglage de C (piste 2 du notebook) : on vérifie que C = 0,01 est bien choisi
    print("Recherche du meilleur C (GridSearchCV)...")
    grille = GridSearchCV(
        Pipeline([("prep", preprocessing),
                  ("modele", LogisticRegression(max_iter=1000, class_weight="balanced"))]),
        {"modele__C": [0.01, 0.1, 1, 10]}, cv=validation, scoring="f1")
    grille.fit(X_train, y_train, groups=g_train)
    meilleur_c = grille.best_params_["modele__C"]
    print("   meilleur C :", meilleur_c, "(notebook : 0.01)")
    modele = grille.best_estimator_

    # Validation croisée du modèle retenu
    print("Vérification des chiffres du notebook :")
    cv = moyenne_cv(modele, X_train, y_train, validation, g_train)
    ok = verifier("validation croisée", cv, ATTENDUS["cv"])

    # Prédictions en validation croisée : matrice de confusion, ROC, seuils
    proba_cv = cross_val_predict(modele, X_train, y_train, cv=validation, groups=g_train,
                                 method="predict_proba")[:, 1]
    pred_cv = (proba_cv >= 0.5).astype(int)
    fpr, tpr, _ = roc_curve(y_train, proba_cv)
    seuils = []
    for s in np.round(np.arange(0.05, 0.96, 0.05), 2):
        p = (proba_cv >= s).astype(int)
        seuils.append({"seuil": float(s), "precision": precision_score(y_train, p, zero_division=0),
                       "rappel": recall_score(y_train, p), "f1": f1_score(y_train, p),
                       "alertes": int(p.sum())})

    # Évaluation finale sur le Test_set (une seule fois), modèle entraîné sur le Train_set
    modele.fit(X_train, y_train)
    pred_test = modele.predict(X_test)
    proba_test = modele.predict_proba(X_test)[:, 1]
    test = {"Accuracy": accuracy_score(y_test, pred_test),
            "Précision": precision_score(y_test, pred_test),
            "Rappel": recall_score(y_test, pred_test), "F1": f1_score(y_test, pred_test),
            "AUC": roc_auc_score(y_test, proba_test)}
    ok = verifier("Test_set", test, ATTENDUS["test"]) and ok

    # Test éthique : même modèle sans Age, Gender, MaritalStatus
    num_sans = [c for c in colonnes_num if c not in SENSIBLES]
    cat_sans = [c for c in colonnes_cat if c not in SENSIBLES]
    pipe_sans = Pipeline([("prep", faire_preprocessing(num_sans, cat_sans)),
                          ("modele", LogisticRegression(max_iter=1000, class_weight="balanced",
                                                        C=meilleur_c))])
    sans = moyenne_cv(pipe_sans, X_train, y_train, validation, g_train)
    ok = verifier("sans sensibles", sans, ATTENDUS["sans_sensibles"]) and ok

    if not ok or meilleur_c != 0.01:
        raise SystemExit("ERREUR : les chiffres ne correspondent pas au notebook. "
                         "Vérifiez la version de scikit-learn (1.9.1 attendue) et les données.")
    print("=> Tous les chiffres correspondent au notebook.")

    # Coefficients (sens de l'effet de chaque colonne préparée)
    noms = modele.named_steps["prep"].get_feature_names_out()
    coefs = pd.Series(modele.named_steps["modele"].coef_[0], index=noms)
    coefs.index = coefs.index.str.replace("num__", "").str.replace("cat__", "")

    # Importance par mélange (sur le Test_set, comme le notebook)
    perm = permutation_importance(modele, X_test, y_test, scoring="roc_auc", n_repeats=10,
                                  random_state=42)
    importance = (pd.DataFrame({"moyenne": perm.importances_mean, "ecart_type": perm.importances_std},
                               index=X_test.columns).sort_values("moyenne", ascending=False))

    # Informations sur les colonnes (valeurs par défaut et bornes du formulaire)
    colonnes = {}
    for c in colonnes_num:
        serie = X_train[c].dropna()
        entier = bool((serie == serie.round()).all())
        colonnes[c] = {"type": "numerique", "entier": entier, "min": float(serie.min()),
                       "max": float(serie.max()), "mediane": float(serie.median())}
    for c in colonnes_cat:
        colonnes[c] = {"type": "categorielle",
                       "modalites": sorted(X_train[c].dropna().unique().tolist()),
                       "plus_frequente": X_train[c].mode()[0]}

    metriques = {
        "version_sklearn": sklearn.__version__,
        "C": meilleur_c,
        "colonnes_num": colonnes_num,
        "colonnes_cat": colonnes_cat,
        "colonnes": colonnes,
        "donnees": {"lignes": len(df), "profils": int(profil.nunique()),
                    "taux_depart": float(y.mean()),
                    "profils_depart": int(df.loc[df["EmployeeID"] <= 1470, "Attrition"].sum()),
                    "train_lignes": len(X_train), "test_lignes": len(X_test)},
        "cv": cv,
        "test": test,
        "sans_sensibles": sans,
        "matrice_cv": confusion_matrix(y_train, pred_cv).tolist(),
        "matrice_test": confusion_matrix(y_test, pred_test).tolist(),
        "roc_cv": {"fpr": np.round(fpr, 4).tolist(), "tpr": np.round(tpr, 4).tolist(),
                   "auc": roc_auc_score(y_train, proba_cv)},
        "seuils": seuils,
        "coefficients": coefs.round(4).to_dict(),
        "importance": importance.round(4).to_dict(orient="index"),
    }

    (DOSSIER / "model").mkdir(exist_ok=True)
    joblib.dump(modele, DOSSIER / "model" / "pipeline.joblib")
    with open(DOSSIER / "model" / "metriques.json", "w", encoding="utf-8") as f:
        json.dump(metriques, f, ensure_ascii=False, indent=1)
    print("Modèle enregistré : model/pipeline.joblib et model/metriques.json")

    # Petit fichier d'exemple : 50 profils différents du Test_set, sans la colonne Attrition
    test_df = df.iloc[idx_test]
    test_df = test_df[test_df["EmployeeID"] <= 1470]  # une seule copie de chaque profil
    exemple = test_df.sample(50, random_state=42).drop(columns=["Attrition"])
    exemple["HeuresMoyennes"] = exemple["HeuresMoyennes"].round(2)
    (DOSSIER / "data").mkdir(exist_ok=True)
    exemple.to_csv(DOSSIER / "data" / "exemple.csv", index=False)
    print("Fichier d'exemple : data/exemple.csv (50 lignes)")


if __name__ == "__main__":
    main()
