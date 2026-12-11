"""
Graphiques Plotly de l'application, tous aux couleurs de la charte.
"""

import plotly.graph_objects as go

from src.modele import NIVEAUX, SEUIL_DEFAUT
from src.style import GREY_LINE, GREY_TXT, NAVY, ROUGE, TEAL, mise_en_forme
from src.textes import libelle


def jauge(score):
    """Jauge du score de risque (0 à 1) avec les 3 zones de couleur."""
    bornes = [n[0] for n in NIVEAUX] + [1.0]
    zones = [dict(range=[bornes[i], bornes[i + 1]], color=NIVEAUX[i][3]) for i in range(len(NIVEAUX))]
    couleur = next(c for b, _, c, _ in reversed(NIVEAUX) if score >= b)
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=score,
        number=dict(valueformat=".2f", font=dict(size=32, color=couleur)),
        gauge=dict(
            axis=dict(range=[0, 1], tickvals=[0, 0.5, 0.7, 1], tickformat=".1f",
                      tickcolor=GREY_LINE, tickfont=dict(color=GREY_TXT)),
            bar=dict(color=couleur, thickness=0.3),
            bgcolor="white", borderwidth=0, steps=zones,
            threshold=dict(line=dict(color=NAVY, width=3), thickness=0.9, value=SEUIL_DEFAUT),
        ),
    ))
    fig = mise_en_forme(fig, hauteur=230)
    fig.update_layout(margin=dict(l=40, r=40, t=20, b=0))
    return fig


def barres_facteurs(facteurs):
    """
    Facteurs d'un score en barres horizontales HTML (lisibles sur ordinateur et téléphone).
    Chaque ligne : explication en clair, puis une barre partant du centre
    (vers la droite en rouge : augmente le risque ; vers la gauche en vert d'eau : le diminue).
    """
    plus_grand = facteurs["contribution"].abs().max() or 1
    html = ["<div class='facteurs'>"]
    for _, f in facteurs.iterrows():
        largeur = 48 * abs(f["contribution"]) / plus_grand  # en % de la largeur totale
        hausse = f["contribution"] > 0
        couleur = ROUGE if hausse else TEAL
        gauche = 50 if hausse else 50 - largeur
        effet = "▲ augmente le risque" if hausse else "▼ diminue le risque"
        html.append(
            f"<div class='facteur'><div class='facteur-texte'><b>{f['libelle']}</b> : {f['valeur']}"
            f"{f['position']} <span style='color:{couleur}; white-space:nowrap'>{effet}</span></div>"
            f"<div class='facteur-piste'><div class='facteur-barre' style='left:{gauche:.1f}%; "
            f"width:{largeur:.1f}%; background:{couleur}'></div></div></div>")
    html.append("<div class='facteur-legende'><span>◀ diminue le risque</span>"
                "<span>augmente le risque ▶</span></div></div>")
    return "".join(html)


def matrice_confusion(matrice, titre):
    """Matrice de confusion 2 × 2 avec des libellés en clair."""
    (vn, fp), (fn, vp) = matrice
    textes = [[f"<b>{vn}</b><br>restés<br>bien classés", f"<b>{fp}</b><br>fausses<br>alertes"],
              [f"<b>{fn}</b><br>départs<br>manqués", f"<b>{vp}</b><br>départs<br>repérés"]]
    fig = go.Figure(go.Heatmap(
        z=[[vn, fp], [fn, vp]], x=["Prédit : reste", "Prédit : part"],
        y=["Réel : reste", "Réel : part"], text=textes, texttemplate="%{text}",
        textfont=dict(size=14), colorscale=[[0, "#F2F5F8"], [1, "#9FD3CC"]], showscale=False,
        hoverinfo="skip", xgap=4, ygap=4,
    ))
    fig = mise_en_forme(fig, hauteur=330)
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(title=dict(text=titre, font=dict(size=15)))
    return fig


def courbe_roc(roc):
    """Courbe ROC (validation croisée) et diagonale du hasard."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode="lines", name="Hasard (AUC = 0,5)",
                             line=dict(color=GREY_LINE, dash="dash")))
    fig.add_trace(go.Scatter(x=roc["fpr"], y=roc["tpr"], mode="lines",
                             name=f"Modèle retenu (AUC = {roc['auc']:.2f})".replace(".", ","),
                             line=dict(color=TEAL, width=3)))
    fig = mise_en_forme(fig, hauteur=380)
    fig.update_xaxes(title="Taux de fausses alertes", range=[0, 1], tickformat=".0%")
    fig.update_yaxes(title="Taux de départs repérés", range=[0, 1.02], tickformat=".0%")
    return fig


def courbe_seuils(seuils, seuil_choisi=None):
    """Précision, rappel et F1 selon le seuil de décision."""
    x = [s["seuil"] for s in seuils]
    fig = go.Figure()
    for cle, nom, couleur in [("rappel", "Rappel (départs repérés)", TEAL),
                              ("precision", "Précision (alertes justes)", NAVY),
                              ("f1", "F1 (compromis)", "#D9963A")]:
        fig.add_trace(go.Scatter(x=x, y=[s[cle] for s in seuils], mode="lines+markers", name=nom,
                                 line=dict(color=couleur, width=2.5), marker=dict(size=5)))
    if seuil_choisi is not None:
        fig.add_vline(x=seuil_choisi, line_color=GREY_TXT, line_dash="dot")
    fig = mise_en_forme(fig, hauteur=360)
    fig.update_xaxes(title="Seuil de décision", range=[0, 1])
    fig.update_yaxes(range=[0, 1.02], tickformat=".0%")
    return fig


def importance_melange(importance, nombre=10):
    """Importance par mélange : baisse de l'AUC quand on mélange une variable (Test_set)."""
    lignes = sorted(importance.items(), key=lambda kv: kv[1]["moyenne"], reverse=True)[:nombre][::-1]
    fig = go.Figure(go.Bar(
        x=[v["moyenne"] for _, v in lignes], y=[libelle(k) for k, _ in lignes], orientation="h",
        marker_color=NAVY,
        error_x=dict(type="data", array=[v["ecart_type"] for _, v in lignes], color=GREY_TXT),
        hovertemplate="%{y}<br>baisse de l'AUC : %{x:.3f}<extra></extra>",
    ))
    fig = mise_en_forme(fig, hauteur=80 + 36 * len(lignes))
    fig.update_xaxes(title="Baisse de l'AUC quand on mélange la variable")
    fig.update_layout(margin=dict(l=10, r=10, t=10, b=10))
    return fig


def coefficients(coefs, traduire, nombre=8):
    """Les coefficients les plus négatifs et les plus positifs de la régression logistique."""
    tries = sorted(coefs.items(), key=lambda kv: kv[1])
    extremes = tries[:nombre] + tries[-nombre:]
    fig = go.Figure(go.Bar(
        x=[v for _, v in extremes], y=[traduire(k) for k, _ in extremes], orientation="h",
        marker_color=[ROUGE if v > 0 else TEAL for _, v in extremes],
        hovertemplate="%{y}<br>coefficient : %{x:.2f}<extra></extra>",
    ))
    fig = mise_en_forme(fig, hauteur=80 + 28 * len(extremes))
    fig.add_vline(x=0, line_color=GREY_TXT, line_width=1)
    fig.update_xaxes(title="← moins de départs · plus de départs →")
    fig.update_layout(margin=dict(l=10, r=10, t=10, b=10))
    return fig
