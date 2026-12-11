<img src="assets/cesi_logo_blanc.png" alt="CESI École d'ingénieurs" height="90">

# IA for HumanForYou : anticiper les départs d'employés

Projet I.A. · CESI A3 Informatique · Groupe 3

Application Streamlit d'**aide à la décision pour la DRH** de HumanForYou (entreprise pharmaceutique,
environ 4 000 employés, 15 % de départs par an). Elle calcule un **score de risque de départ** pour un
employé ou pour un fichier d'employés, explique les facteurs qui pèsent le plus, et présente
honnêtement la fiabilité et les limites du modèle.

> Outil d'aide à la décision **collective** : aucun score ne doit servir seul à prendre une décision
> sur un employé.

## Le modèle

| | Valeur |
|---|---|
| Algorithme | Régression logistique (`class_weight="balanced"`, `C = 0,01`) dans un Pipeline scikit-learn |
| Préparation | Imputation (médiane / valeur la plus fréquente), standardisation, one-hot → 46 colonnes |
| Entrées | 26 variables (20 numériques, 6 catégorielles), dont 2 issues des badges : `HeuresMoyennes`, `JoursAbsence` |
| Entraînement | Train_set du notebook (80 % des profils, découpage par profil) |
| Validation croisée | rappel 0,725 · précision 0,349 · F1 0,471 · AUC 0,781 |
| Test_set | rappel 0,583 · précision 0,337 · F1 0,427 · AUC 0,778 |

Les données sont issues du jeu Kaggle *HR Analytics Case Study* (données générées). Les 4 410 lignes
correspondent à 1 470 profils copiés 3 fois.

## Les 5 pages

1. **Accueil** : présentation, chiffres clés, mode d'emploi.
2. **Prédiction individuelle** : formulaire par thèmes, jauge du score, niveau de risque, 5 facteurs principaux.
3. **Analyse d'un fichier** : téléversement d'un CSV vérifié, seuil d'alerte réglable, export des résultats.
4. **Performance et méthode** : métriques expliquées, matrice de confusion, courbe ROC, seuils, variables importantes.
5. **Éthique et limites** : usages prévus et interdits, variables sensibles, RGPD, points de contrôle.

## Structure du dépôt

```
app.py                  # point d'entrée : accueil + navigation
app_pages/              # une page par fichier
src/                    # fonctions : modèle, validation du CSV, explications, graphiques, style
model/pipeline.joblib   # modèle entraîné
model/metriques.json    # chiffres et courbes affichés par l'application
train_model.py          # reconstruit le modèle depuis les données brutes (reproductible)
data/exemple.csv        # 50 employés d'exemple (sans la colonne Attrition)
tests/                  # tests automatiques (pytest)
requirements.txt        # versions fixées
.streamlit/config.toml  # thème (charte du projet + couleurs CESI)
assets/                 # logos CESI
```

> Le dossier des pages s'appelle `app_pages/` et non `pages/` : avec `st.navigation`, un dossier
> nommé `pages/` fait ouvrir les pages sans le style ni le menu quand on arrive directement sur leur
> adresse.

## Installation (Windows, PowerShell)

Python 3.12 est conseillé (version utilisée pour les tests).

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

## Lancement

```powershell
streamlit run app.py
```

L'application s'ouvre sur http://localhost:8501.

## Tests

```powershell
python -m pytest
```

Les tests vérifient le chargement du modèle, les chiffres du notebook, la vérification des fichiers CSV
(colonnes manquantes, valeurs incorrectes, format Excel français), la prédiction sur l'exemple et
l'affichage de chaque page.

## Reconstruire le modèle

Les données complètes ne sont **pas** publiées sur GitHub. Placez les 5 fichiers
(`general_data.csv`, `manager_survey_data.csv`, `employee_survey_data.csv`, `in_time.csv`,
`out_time.csv`) dans `data/brut/` (ignoré par git), puis :

```powershell
python train_model.py
```

Le script refait les étapes du notebook, **vérifie qu'il retrouve ses chiffres** (il s'arrête sinon)
et réécrit `model/pipeline.joblib`, `model/metriques.json` et `data/exemple.csv`.

## Format du fichier CSV à analyser

- Les 26 colonnes du notebook, avec leurs noms exacts en anglais (le modèle de fichier est
  téléchargeable dans l'application), plus `EmployeeID` (facultatif).
- Séparateur `,` ou `;` (export Excel français accepté).
- Les cases vides sont acceptées : elles sont remplacées comme dans le notebook.

## Déploiement sur Streamlit Community Cloud

1. Se connecter sur https://share.streamlit.io avec son compte GitHub.
2. **Create app** → dépôt `ia-humanforyou-attrition`, branche `main`, fichier principal `app.py`.
3. **Advanced settings** → Python **3.12**.
4. **Deploy**.

## Éthique

Données de démonstration uniquement : ne pas téléverser de données réelles d'employés dans la version
en ligne. Voir la page « Éthique et limites » de l'application.
