"""
Charte graphique : couleurs, CSS, en-tête, pied de page et mise en forme des graphiques.
"""

import streamlit as st

# Couleurs de la charte
NAVY = "#1F3A5F"        # titres, en-têtes
TEAL = "#2A9D8F"        # accent, boutons
TEAL_LIGHT = "#E3F2F0"  # encadrés
GREY_BG = "#F2F5F8"     # fonds
GREY_LINE = "#BFC9D4"   # traits
GREY_TXT = "#6B7785"    # texte secondaire
# Couleurs « risque », sobres
VERT, ORANGE, ROUGE = "#4E9A6B", "#D9963A", "#C0504D"

POLICE = "Calibri, Carlito, 'Segoe UI', sans-serif"

CSS = f"""
<style>
h1, h2, h3, h4 {{ color: {NAVY}; }}
h1 {{ font-size: 2rem; }}
/* Bandeau d'en-tête */
.bandeau {{
  display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;
  border-bottom: 2px solid {TEAL}; padding: 0 0 .4rem 0; margin-bottom: .6rem;
  color: {NAVY}; font-size: .95rem;
}}
.bandeau b {{ letter-spacing: .02em; }}
.bandeau span {{ color: {GREY_TXT}; font-size: .85rem; }}
/* Pied de page */
.pied {{
  margin-top: 3rem; padding-top: .6rem; border-top: 1px solid {GREY_LINE};
  color: {GREY_TXT}; font-size: .85rem; text-align: center;
}}
/* Cartes et encadrés */
.carte {{
  background: {GREY_BG}; border-radius: .6rem; padding: 1rem 1.1rem; height: 100%;
  border-left: 4px solid {TEAL};
}}
.carte .valeur {{ font-size: 2.1rem; font-weight: 700; color: {NAVY}; line-height: 1.1; }}
.carte .libelle {{ font-weight: 600; color: {NAVY}; margin-top: .2rem; }}
.carte .detail {{ color: {GREY_TXT}; font-size: .9rem; margin-top: .2rem; }}
.encadre {{
  background: {TEAL_LIGHT}; border-radius: .6rem; padding: .9rem 1.1rem; color: {NAVY};
  margin: .4rem 0 1rem 0;
}}
.encadre-alerte {{
  background: #FBF0E0; border-left: 4px solid {ORANGE}; border-radius: .6rem;
  padding: .9rem 1.1rem; color: #5A4520; margin: .4rem 0 1rem 0;
}}
.etape {{
  background: {GREY_BG}; border-radius: .6rem; padding: .9rem 1rem; height: 100%;
}}
.etape .num {{
  display: inline-block; width: 1.8rem; height: 1.8rem; border-radius: 50%;
  background: {TEAL}; color: white; text-align: center; line-height: 1.8rem; font-weight: 700;
  margin-bottom: .4rem;
}}
.badge {{
  display: inline-block; padding: .25rem .8rem; border-radius: 1rem; font-weight: 700;
  font-size: 1.05rem;
}}
.secondaire {{ color: {GREY_TXT}; font-size: .9rem; }}
/* Barres des facteurs (page Prédiction) */
.facteur {{ margin-bottom: .9rem; }}
.facteur-texte {{ font-size: .95rem; margin-bottom: .25rem; }}
.facteur-piste {{ position: relative; height: .7rem; background: {GREY_BG}; border-radius: .35rem; }}
.facteur-piste::after {{
  content: ""; position: absolute; left: 50%; top: -.2rem; bottom: -.2rem; width: 1px;
  background: {GREY_TXT};
}}
.facteur-barre {{ position: absolute; top: 0; bottom: 0; border-radius: .35rem; }}
.facteur-legende {{
  display: flex; justify-content: space-between; color: {GREY_TXT}; font-size: .8rem;
}}
</style>
"""


def appliquer_style():
    """Injecte le CSS commun et affiche le bandeau d'en-tête."""
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown("<div class='bandeau'><b>Projet I.A. · IA for HumanForYou</b>"
                "<span>Outil d'aide à la décision RH</span></div>", unsafe_allow_html=True)


def pied_de_page():
    st.markdown("<div class='pied'>Groupe 3 · CESI A3 Informatique</div>", unsafe_allow_html=True)


def fmt(nombre, decimales=2):
    """Nombre au format français : 0.725 -> '0,73'."""
    return f"{nombre:.{decimales}f}".replace(".", ",")


def pct(nombre, decimales=0):
    """Pourcentage au format français : 0.161 -> '16 %'."""
    return f"{nombre * 100:.{decimales}f} %".replace(".", ",")


def carte(valeur, libelle, detail=""):
    """Petite carte « chiffre clé »."""
    st.markdown(f"<div class='carte'><div class='valeur'>{valeur}</div>"
                f"<div class='libelle'>{libelle}</div><div class='detail'>{detail}</div></div>",
                unsafe_allow_html=True)


def encadre(texte, alerte=False):
    """Encadré coloré (vert d'eau par défaut, orange si alerte=True). Le texte peut contenir du HTML."""
    classe = "encadre-alerte" if alerte else "encadre"
    st.markdown(f"<div class='{classe}'>{texte}</div>", unsafe_allow_html=True)


def badge(texte, couleur, fond):
    return f"<span class='badge' style='color:{couleur}; background:{fond}'>{texte}</span>"


def mise_en_forme(fig, hauteur=360):
    """Style commun des graphiques Plotly : police, couleurs, pas de grille inutile."""
    fig.update_layout(
        height=hauteur, margin=dict(l=10, r=10, t=40, b=10),
        font=dict(family=POLICE, color=NAVY, size=14),
        paper_bgcolor="white", plot_bgcolor="white",
        separators=", ",  # virgule décimale, espace pour les milliers
        hoverlabel=dict(font_family=POLICE),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
    )
    fig.update_xaxes(showgrid=False, linecolor=GREY_LINE, zeroline=False, automargin=True)
    fig.update_yaxes(showgrid=False, linecolor=GREY_LINE, zeroline=False, automargin=True)
    return fig


# Options d'affichage des graphiques (pas de barre d'outils Plotly)
CONFIG_PLOTLY = {"displayModeBar": False}
