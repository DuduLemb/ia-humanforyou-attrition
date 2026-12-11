"""
Charte graphique : couleurs, CSS, logos, en-tête, pied de page et mise en forme des graphiques.

Deux familles de couleurs :
  - identité CESI (jaune, noir, blanc) : en-tête, menu, pied de page, accents ;
  - charte du projet (bleu marine, vert d'eau) : textes, données et graphiques.
"""

import base64
from functools import lru_cache
from pathlib import Path

import streamlit as st

DOSSIER_ASSETS = Path(__file__).resolve().parent.parent / "assets"

# Couleurs de la charte
NAVY = "#1F3A5F"        # titres, en-têtes
TEAL = "#2A9D8F"        # accent, boutons
TEAL_LIGHT = "#E3F2F0"  # encadrés
GREY_BG = "#F2F5F8"     # fonds
GREY_LINE = "#BFC9D4"   # traits
GREY_TXT = "#6B7785"    # texte secondaire
# Couleurs CESI
CESI_JAUNE = "#FEE231"
CESI_NOIR = "#000000"
CESI_BLANC = "#FFFFFF"
# Couleurs « risque », sobres
VERT, ORANGE, ROUGE = "#4E9A6B", "#D9963A", "#C0504D"

POLICE = "Calibri, Carlito, 'Segoe UI', sans-serif"

CSS = f"""
<style>
h2, h3, h4 {{ color: {NAVY}; }}
/* Titre de page en noir, avec le « _ » jaune de la signature CESI */
h1 {{ font-size: 2rem; color: {CESI_NOIR}; }}
h1 [data-heading-text]::after {{
  content: ""; display: inline-block; width: .55em; height: .13em; margin-left: .12em;
  background: {CESI_JAUNE}; vertical-align: baseline;
}}
/* Bandeau d'en-tête : noir, logo CESI, trait jaune */
.bandeau {{
  display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: .4rem 1rem;
  background: {CESI_NOIR}; color: {CESI_BLANC}; border-radius: .6rem;
  border-bottom: 4px solid {CESI_JAUNE}; padding: .55rem 1rem; margin-bottom: 1rem;
}}
.bandeau .gauche {{ display: flex; align-items: center; gap: .8rem; }}
.bandeau img {{ height: 34px; }}
.bandeau .separateur {{ width: 1px; height: 28px; background: #555; }}
.bandeau b {{ letter-spacing: .02em; font-size: .95rem; }}
.bandeau span {{ color: #C9CED6; font-size: .85rem; }}
/* Pied de page : noir, logo CESI */
.pied {{
  margin-top: 3rem; background: {CESI_NOIR}; color: {CESI_BLANC}; border-radius: .6rem;
  border-top: 4px solid {CESI_JAUNE}; padding: .8rem 1rem; font-size: .9rem;
  display: flex; align-items: center; justify-content: center; gap: .9rem; flex-wrap: wrap;
}}
.pied img {{ height: 30px; }}
/* Bandeau d'accueil jaune */
.hero {{
  background: {CESI_JAUNE}; color: {CESI_NOIR}; border-radius: .8rem; padding: 1.4rem 1.6rem;
  display: flex; align-items: center; justify-content: space-between; gap: 1.5rem; flex-wrap: wrap;
  margin-bottom: 1.2rem;
}}
.hero .texte {{ flex: 1 1 22rem; }}
.hero .titre {{ font-size: 2.1rem; font-weight: 700; line-height: 1.15; margin-bottom: .6rem; }}
.hero .titre::after {{
  content: ""; display: inline-block; width: .55em; height: .13em; margin-left: .12em;
  background: {CESI_NOIR};
}}
.hero p {{ margin: 0; font-size: 1.02rem; }}
.hero img {{ height: 110px; }}
/* Petits écrans : bandeau d'accueil plus compact (le logo reste visible dans l'en-tête) */
@media (max-width: 640px) {{
  .hero {{ padding: 1.1rem 1.2rem; }}
  .hero .titre {{ font-size: 1.6rem; }}
  .hero img {{ display: none; }}
}}
/* Cartes et encadrés */
.carte {{
  background: {CESI_BLANC}; border: 1px solid {GREY_LINE}; border-left: 6px solid {CESI_JAUNE};
  border-radius: .6rem; padding: 1rem 1.1rem; height: 100%;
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
  background: {CESI_JAUNE}; color: {CESI_NOIR}; text-align: center; line-height: 1.8rem;
  font-weight: 700;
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


@lru_cache
def image_base64(nom):
    """Image du dossier assets/ encodée pour être insérée directement dans du HTML."""
    contenu = (DOSSIER_ASSETS / nom).read_bytes()
    return "data:image/png;base64," + base64.b64encode(contenu).decode()


def logo_html(nom, alt="Logo CESI École d'ingénieurs"):
    return f"<img src='{image_base64(nom)}' alt=\"{alt}\">"


def appliquer_style():
    """Injecte le CSS commun, place le logo du menu et affiche le bandeau d'en-tête."""
    st.markdown(CSS, unsafe_allow_html=True)
    st.logo(DOSSIER_ASSETS / "cesi_logo_noir.png", size="large",
            icon_image=DOSSIER_ASSETS / "cesi_icone.png")
    st.markdown(f"<div class='bandeau'><div class='gauche'>{logo_html('cesi_logo_noir.png')}"
                "<div class='separateur'></div><b>Projet I.A. · IA for HumanForYou</b></div>"
                "<span>Outil d'aide à la décision RH</span></div>", unsafe_allow_html=True)


def pied_de_page():
    st.markdown(f"<div class='pied'>{logo_html('cesi_logo_noir.png')}"
                "<span>Groupe 3 · CESI A3 Informatique</span></div>", unsafe_allow_html=True)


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
