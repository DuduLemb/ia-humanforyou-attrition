"""
Textes en français : libellés des colonnes, info-bulles, traduction des modalités.

Les NOMS DE COLONNES et les MODALITÉS restent ceux du notebook (en anglais) :
on ne traduit que ce qui est affiché à l'écran.
"""

# Libellé court affiché pour chaque colonne
LIBELLES = {
    "Age": "Âge",
    "Gender": "Genre",
    "MaritalStatus": "Statut marital",
    "Education": "Niveau d'études",
    "EducationField": "Domaine d'études",
    "DistanceFromHome": "Distance domicile-travail",
    "Department": "Département",
    "JobRole": "Métier",
    "JobLevel": "Niveau hiérarchique",
    "BusinessTravel": "Déplacements professionnels",
    "MonthlyIncome": "Salaire mensuel brut",
    "StockOptionLevel": "Niveau d'actions de l'entreprise",
    "TotalWorkingYears": "Années d'expérience",
    "NumCompaniesWorked": "Entreprises précédentes",
    "YearsAtCompany": "Ancienneté dans l'entreprise",
    "YearsSinceLastPromotion": "Années depuis la dernière promotion",
    "YearsWithCurrManager": "Années avec le manager actuel",
    "PercentSalaryHike": "Augmentation de salaire 2015",
    "TrainingTimesLastYear": "Jours de formation 2015",
    "JobInvolvement": "Implication (avis du manager)",
    "PerformanceRating": "Performance (avis du manager)",
    "EnvironmentSatisfaction": "Satisfaction : environnement",
    "JobSatisfaction": "Satisfaction : travail",
    "WorkLifeBalance": "Équilibre vie pro / vie perso",
    "HeuresMoyennes": "Heures de présence par jour",
    "JoursAbsence": "Jours sans badge",
}

# Info-bulles (aide au survol du « ? »)
AIDES = {
    "Age": "Âge de l'employé en 2015.",
    "Gender": "Variable sensible : à utiliser avec prudence (voir la page Éthique).",
    "MaritalStatus": "Variable sensible : à utiliser avec prudence (voir la page Éthique).",
    "Education": "Plus haut diplôme obtenu.",
    "EducationField": "Domaine principal des études.",
    "DistanceFromHome": "Distance en km entre le logement et l'entreprise.",
    "Department": "Département de rattachement.",
    "JobRole": "Métier exercé dans l'entreprise.",
    "JobLevel": "Niveau dans la hiérarchie, de 1 (premier niveau) à 5 (direction).",
    "BusinessTravel": "Fréquence des déplacements professionnels en 2015.",
    "MonthlyIncome": "Salaire brut mensuel, en roupies.",
    "StockOptionLevel": "Niveau d'investissement de l'employé en actions de l'entreprise (0 à 3).",
    "TotalWorkingYears": "Nombre total d'années d'expérience professionnelle.",
    "NumCompaniesWorked": "Nombre d'entreprises avant HumanForYou.",
    "YearsAtCompany": "Nombre d'années passées chez HumanForYou.",
    "YearsSinceLastPromotion": "Nombre d'années depuis la dernière augmentation individuelle.",
    "YearsWithCurrManager": "Nombre d'années sous la responsabilité du manager actuel.",
    "PercentSalaryHike": "Pourcentage d'augmentation du salaire en 2015.",
    "TrainingTimesLastYear": "Nombre de jours de formation suivis en 2015.",
    "JobInvolvement": "Évaluation du manager (février 2015).",
    "PerformanceRating": "Évaluation du manager (février 2015). "
                         "Dans les données, seules les notes 3 et 4 existent.",
    "EnvironmentSatisfaction": "Réponse de l'employé à l'enquête de juin 2015.",
    "JobSatisfaction": "Réponse de l'employé à l'enquête de juin 2015.",
    "WorkLifeBalance": "Réponse de l'employé à l'enquête de juin 2015.",
    "HeuresMoyennes": "Temps moyen entre l'arrivée et le départ (badgeuse), par jour travaillé en 2015.",
    "JoursAbsence": "Nombre de jours ouvrés de 2015 sans badge (congés, absences).",
}

# Unités affichées après la valeur
UNITES = {
    "Age": "ans", "DistanceFromHome": "km", "MonthlyIncome": "roupies",
    "TotalWorkingYears": "ans", "YearsAtCompany": "ans", "YearsSinceLastPromotion": "ans",
    "YearsWithCurrManager": "ans", "PercentSalaryHike": "%", "TrainingTimesLastYear": "jours",
    "HeuresMoyennes": "h", "JoursAbsence": "jours",
}

# Traduction des modalités des 6 variables catégorielles
MODALITES_FR = {
    "BusinessTravel": {"Non-Travel": "Jamais", "Travel_Rarely": "Rarement",
                       "Travel_Frequently": "Fréquemment"},
    "Department": {"Human Resources": "Ressources humaines",
                   "Research & Development": "Recherche et développement", "Sales": "Ventes"},
    "EducationField": {"Human Resources": "Ressources humaines", "Life Sciences": "Sciences de la vie",
                       "Marketing": "Marketing", "Medical": "Médical", "Other": "Autre",
                       "Technical Degree": "Diplôme technique"},
    "Gender": {"Female": "Femme", "Male": "Homme"},
    "JobRole": {"Healthcare Representative": "Représentant santé",
                "Human Resources": "Ressources humaines",
                "Laboratory Technician": "Technicien de laboratoire", "Manager": "Manager",
                "Manufacturing Director": "Directeur de production",
                "Research Director": "Directeur de recherche", "Research Scientist": "Chercheur",
                "Sales Executive": "Cadre commercial", "Sales Representative": "Commercial"},
    "MaritalStatus": {"Divorced": "Divorcé(e)", "Married": "Marié(e)", "Single": "Célibataire"},
}

# Échelles notées : valeur -> libellé (descriptions du sujet)
ECHELLES = {
    "Education": {1: "Avant College (≈ Bac)", 2: "College (≈ Bac+2)", 3: "Bachelor (Bac+3)",
                  4: "Master (Bac+5)", 5: "Doctorat"},
    "JobInvolvement": {1: "Faible", 2: "Moyenne", 3: "Importante", 4: "Très importante"},
    "PerformanceRating": {1: "Faible", 2: "Bon", 3: "Excellent", 4: "Au-delà des attentes"},
    "EnvironmentSatisfaction": {1: "Faible", 2: "Moyenne", 3: "Élevée", 4: "Très élevée"},
    "JobSatisfaction": {1: "Faible", 2: "Moyenne", 3: "Élevée", 4: "Très élevée"},
    "WorkLifeBalance": {1: "Mauvais", 2: "Satisfaisant", 3: "Très satisfaisant", 4: "Excellent"},
}

# Valeurs admises pour les colonnes notées (une autre valeur est une erreur dans le CSV)
VALEURS_ADMISES = {
    "Education": [1, 2, 3, 4, 5], "JobLevel": [1, 2, 3, 4, 5], "StockOptionLevel": [0, 1, 2, 3],
    "JobInvolvement": [1, 2, 3, 4], "PerformanceRating": [1, 2, 3, 4],
    "EnvironmentSatisfaction": [1, 2, 3, 4], "JobSatisfaction": [1, 2, 3, 4],
    "WorkLifeBalance": [1, 2, 3, 4],
}

# Regroupement des 26 variables par thème (formulaire de prédiction)
GROUPES = {
    "Profil": ["Age", "Gender", "MaritalStatus", "Education", "EducationField", "DistanceFromHome"],
    "Poste": ["Department", "JobRole", "JobLevel", "BusinessTravel", "MonthlyIncome",
              "StockOptionLevel"],
    "Carrière": ["TotalWorkingYears", "NumCompaniesWorked", "YearsAtCompany",
                 "YearsSinceLastPromotion", "YearsWithCurrManager", "PercentSalaryHike",
                 "TrainingTimesLastYear"],
    "Satisfaction": ["JobInvolvement", "PerformanceRating", "EnvironmentSatisfaction",
                     "JobSatisfaction", "WorkLifeBalance"],
    "Présence": ["HeuresMoyennes", "JoursAbsence"],
}


def libelle(colonne):
    """Libellé français d'une colonne (ou le nom d'origine s'il est inconnu)."""
    return LIBELLES.get(colonne, colonne)


def valeur_lisible(colonne, valeur):
    """Transforme une valeur brute en texte lisible : 'Single' -> 'Célibataire', 3 -> 'Élevée'..."""
    if valeur is None or valeur != valeur:  # valeur manquante (NaN)
        return "non renseigné"
    if colonne in MODALITES_FR:
        return MODALITES_FR[colonne].get(valeur, str(valeur))
    if colonne in ECHELLES:
        return ECHELLES[colonne].get(int(valeur), str(valeur))
    if colonne == "HeuresMoyennes":
        return f"{valeur:.1f} h".replace(".", ",")
    if colonne == "MonthlyIncome":
        return f"{int(valeur):,} roupies".replace(",", " ")
    texte = f"{int(valeur)}" if float(valeur).is_integer() else f"{valeur:.1f}".replace(".", ",")
    unite = UNITES.get(colonne)
    return f"{texte} {unite}" if unite else texte
