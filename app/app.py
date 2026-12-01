"""Tableau de bord Horizon (tâche DB-01).

Lancement, depuis la racine du projet :
    streamlit run app/app.py

Ce fichier ne fait que de l'affichage. Tous les calculs viennent de
src/horizon.py, à partir des fichiers de data/processed/ et docs/figures/.
"""

import sys
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

# Rendre src/horizon.py importable
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import horizon as hz  # noqa: E402

# ---------------------------------------------------------------------------
# 1. Configuration et couleurs du thème « horizon »
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Horizon · Tableau de bord", page_icon="🌅",
                   layout="wide", initial_sidebar_state="expanded")

CREME, CARTE, BORDURE = "#F1E8DA", "#FFFCF7", "#E4D6C1"
VIOLET, ORANGE, VERT, LAVANDE, TEXTE = "#35255F", "#B44A33", "#0B6646", "#A79CC9", "#24212B"
GRILLE = "#EDE3D3"

PAGES = ["Vue d'ensemble", "Étudiants à risque", "Fiche étudiant", "Effet du tutorat"]
TOUTES = "Toutes"
SEMAINE_MAX_TUTORAT = 30  # fin de l'axe des courbes pondérées (page Effet du tutorat)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Sora:wght@500;600;700;800&display=swap');
/* Une seule police (Inter) et une seule taille de base (16 px) sur les 4 pages :
   sans cela, les blocs HTML maison (cartes, encadrés) prenaient la police par défaut
   de Streamlit, plus étroite, et les pages 1 et 4 paraissaient plus petites.
   Les icônes de Streamlit (stIconMaterial) gardent leur propre police. */
.stApp { background: #F1E8DA; font-size: 16px; }
.stApp p, .stApp li, .stApp label, .stApp div, .stApp button, .stApp input, .stApp td, .stApp th,
.stApp span:not([data-testid="stIconMaterial"]) { font-family: 'Inter', sans-serif; }
.stApp p, .stApp li { color: #24212B; }
.stApp h1, .stApp h2, .stApp h3, .stApp .titre-section, .stApp .kpi-valeur, .stApp .phrase-reponse,
.stApp .effet .valeur, .stApp .entete .nom { font-family: 'Sora', sans-serif; }
.stApp [data-testid="stCaptionContainer"], .stApp [data-testid="stCaptionContainer"] p { font-size: 0.9rem; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 1.2rem; max-width: 1250px; }

/* En-tête coucher de soleil */
.entete { position: relative; overflow: hidden; border-radius: 22px; height: 250px;
  background: linear-gradient(180deg, #2B1D57 0%, #3F2C78 28%, #9A5A3C 55%, #DC8638 72%, #F2B24F 86%, #FFD889 100%);
  text-align: center; margin-bottom: 0.9rem; }
.entete svg.fond { position: absolute; left: 0; bottom: 0; width: 100%; height: 100%; }
.entete .textes { position: relative; z-index: 2; padding-top: 22px; }
.entete .logo { display: block; margin: 0 auto 6px auto; width: 126px; height: 56px; }
.entete .institut { font-family: 'Inter', sans-serif; letter-spacing: 0.35em; text-transform: uppercase;
  font-size: 0.8rem; color: #F6E7D2; }
.entete .nom { font-family: 'Sora', sans-serif; font-weight: 800; font-size: 3.4rem; letter-spacing: 0.18em;
  color: #FFFCF7; line-height: 1.15; text-shadow: 0 2px 18px rgba(43,29,87,0.45); }

/* Menu dans la barre latérale : fond crème clair, page active en violet foncé
   (texte crème, liseré orange), autres pages en texte violet foncé. Les couleurs
   sont fixées explicitement pour que le texte reste toujours lisible. */
[data-testid="stSidebar"] { background: #FFFCF7; border-right: 1px solid #E4D6C1; }
.menu-titre { font-family: 'Sora', sans-serif; font-weight: 700; font-size: 1.15rem; color: #35255F;
  letter-spacing: 0.12em; text-transform: uppercase; margin: 0.2rem 0 0.2rem 0; }
.menu-titre span { color: #B44A33; }
.menu-trait { height: 4px; width: 56px; border-radius: 4px; margin-bottom: 1rem;
  background: linear-gradient(90deg, #B44A33 0 50%, #0B6646 50% 100%); }
.st-key-menu button { border-radius: 12px; justify-content: flex-start; padding: 0.65rem 0.9rem;
  border: 1px solid #E4D6C1; border-left: 6px solid #E4D6C1; background: #F1E8DA; }
.st-key-menu button p { font-family: 'Sora', sans-serif !important; font-weight: 600; font-size: 1rem;
  color: #35255F !important; text-align: left; }
.st-key-menu button:hover { border-color: #0B6646; border-left-color: #0B6646; background: #E3EFE9; }
.st-key-menu button:hover p { color: #0B6646 !important; }
.st-key-menu button[data-testid="stBaseButton-primary"],
.st-key-menu button[data-testid="stBaseButton-primary"]:hover,
.st-key-menu button[data-testid="stBaseButton-primary"]:focus {
  background: #35255F; border-color: #35255F; border-left-color: #B44A33; }
.st-key-menu button[data-testid="stBaseButton-primary"] p { color: #FFFCF7 !important; }
[data-testid="stBaseButton-primary"] p { color: #FFFCF7 !important; }

/* Cartes */
[class*="st-key-carte"] { background: #FFFCF7; border: 1px solid #E4D6C1; border-radius: 18px;
  padding: 1.1rem 1.2rem 0.9rem 1.2rem; }
.kpi { background: #FFFCF7; border: 1px solid #E4D6C1; border-radius: 18px; padding: 1rem 1.2rem;
  min-height: 9.5rem; }
.kpi-valeur { font-size: 2.1rem; font-weight: 700; line-height: 1.1; }
.kpi-libelle { font-weight: 600; font-size: 1rem; margin-top: 0.3rem; }
.kpi-detail { color: #6B6475; font-size: 0.9rem; line-height: 1.4; margin-top: 0.2rem; }
.effet { background: #FFFCF7; border: 1px solid #E4D6C1; border-radius: 18px; padding: 0.9rem 1rem;
  border-left-width: 6px; min-height: 10.5rem; }
.effet .titre { font-weight: 600; font-size: 1rem; }
.effet .valeur { font-size: 1.6rem; font-weight: 700; margin: 0.2rem 0; }
.effet .detail { color: #6B6475; font-size: 0.9rem; line-height: 1.4; }

.titre-section { font-size: 1.35rem; font-weight: 700; color: #35255F; margin: 1.4rem 0 0.4rem 0; }
.titre-section .num { color: #B44A33; }
.ouverture { font-size: 1.1rem; line-height: 1.6; margin: 0.4rem 0 1rem 0; }
.phrase-reponse { font-size: 1.5rem; font-weight: 700; color: #35255F; line-height: 1.35; margin-bottom: 0.3rem; }
.bandeau { background: #35255F; color: #FFFCF7; border-radius: 14px; padding: 0.8rem 1.1rem; font-size: 1rem; }
.bandeau b { color: #FFFCF7; }
.etiquette { display: inline-block; border-radius: 999px; padding: 0.15rem 0.7rem; font-size: 0.85rem;
  font-weight: 600; }
.etiquette-ia { background: #ECE8F5; color: #35255F; }
.etiquette-alerte { background: #F6E0D9; color: #8E3A28; }
.etiquette-ok { background: #E3EFE9; color: #0B6646; }
.encadre { background: #FFFCF7; border: 1px solid #E4D6C1; border-left: 6px solid #35255F;
  border-radius: 14px; padding: 1rem 1.2rem; font-size: 1rem; line-height: 1.6; }
.mention { color: #6B6475; font-size: 0.9rem; font-style: italic; }
.bandeau-bas { text-align: center; color: #6B6475; font-size: 0.85rem; border-top: 1px solid #E4D6C1;
  margin-top: 2.2rem; padding-top: 0.8rem; }
</style>
"""

# Logo : une toque de diplômé posée sur un soleil levant (avec des rayons),
# au-dessus d'un arc qui évoque l'horizon. Deux couleurs : crème et or.
LOGO = """
<svg class="logo" viewBox="8 32 104 46" role="img" aria-label="Logo de l'Institut Horizon">
  <defs><clipPath id="logo-ciel"><path d="M0 0 H120 V75 Q60 63 0 75 Z"/></clipPath></defs>
  <g stroke="#FFD889" stroke-width="2.6" stroke-linecap="round">
    <line x1="34.9" y1="65.3" x2="28.1" y2="63.5"/><line x1="38.5" y1="57.5" x2="32.6" y2="53.6"/>
    <line x1="44.4" y1="51.2" x2="40.1" y2="45.7"/><line x1="75.6" y1="51.2" x2="79.9" y2="45.7"/>
    <line x1="81.5" y1="57.5" x2="87.4" y2="53.6"/><line x1="85.1" y1="65.3" x2="91.9" y2="63.5"/>
  </g>
  <circle cx="60" cy="72" r="20" fill="#FFD889" clip-path="url(#logo-ciel)"/>
  <path d="M10 75 Q60 63 110 75" fill="none" stroke="#FBF3E4" stroke-width="2.6" stroke-linecap="round"/>
  <path d="M51 47 L51 55 Q60 59.5 69 55 L69 47 Z" fill="#FBF3E4"/>
  <polygon points="60,36.5 79,44 60,51.5 41,44" fill="#FBF3E4" stroke="#FFD889" stroke-width="1.2"
           stroke-linejoin="round"/>
  <polyline points="60,44 66,46.5 66,54" fill="none" stroke="#FFD889" stroke-width="1.3"/>
  <rect x="64.8" y="53.5" width="2.4" height="4" rx="1" fill="#FFD889"/>
</svg>
"""

ENTETE = """
<div class="entete">
  <svg class="fond" viewBox="0 0 1200 210" preserveAspectRatio="none" aria-hidden="true">
    <defs>
      <radialGradient id="soleil" cx="50%" cy="50%" r="50%">
        <stop offset="0%" stop-color="#FFF3C4"/><stop offset="60%" stop-color="#FFD889"/>
        <stop offset="100%" stop-color="#F2B24F" stop-opacity="0"/>
      </radialGradient>
    </defs>
    <circle cx="600" cy="185" r="95" fill="url(#soleil)"/>
    <circle cx="600" cy="185" r="52" fill="#FFE7A6"/>
    <path d="M0 175 C 180 140, 330 150, 480 172 C 620 192, 760 150, 900 160 C 1020 168, 1110 150, 1200 158 L1200 210 L0 210 Z" fill="#1E4636"/>
    <path d="M0 192 C 160 170, 300 178, 450 192 C 600 206, 760 176, 920 186 C 1050 194, 1130 182, 1200 186 L1200 210 L0 210 Z" fill="#0F5A40"/>
  </svg>
  <div class="textes">LOGO_ICI<div class="institut">Institut supérieur</div><div class="nom">HORIZON</div></div>
</div>
""".replace("LOGO_ICI", LOGO)


# ---------------------------------------------------------------------------
# 2. Calculs mis en cache (faits une seule fois)
# ---------------------------------------------------------------------------
@st.cache_resource(show_spinner="Calcul du modèle de Cox…")
def modele():
    """Données + Cox + risques 2025 : calculés une seule fois pour toute l'application."""
    return hz.preparer_tout()


@st.cache_data(show_spinner=False)
def resultats_tutorat():
    """Résultats de l'analyse causale lus dans docs/figures/."""
    return hz.lire_resultats_tutorat()


@st.cache_data(show_spinner=False)
def courbes_ponderees(_landmark):
    """Kaplan-Meier pondérées (tutorés / non tutorés)."""
    return hz.km_ponderees(_landmark)


@st.cache_data(show_spinner=False)
def courbe_moyenne(_m):
    """Courbe de survie moyenne prédite pour la cohorte 2025."""
    return hz.courbe_survie_moyenne(_m["cox"], _m["risques"], _m["variables"])


# ---------------------------------------------------------------------------
# 3. Petites fonctions d'affichage
# ---------------------------------------------------------------------------
def fr(x, d=2):
    """Nombre à la française : virgule décimale."""
    return f"{x:,.{d}f}".replace(",", " ").replace(".", ",")


def pct(x, d=0):
    """Proportion (0-1) en pourcentage à la française."""
    return f"{fr(x * 100, d)} %"


def texte_periodes():
    """« 4 à 7 et 15 à 16 », à partir des réglages de horizon.py."""
    return " et ".join(f"{a} à {b}" for a, b in hz.PERIODES_SENSIBLES)


def mise_en_forme(fig, hauteur=360, titre_x=None, titre_y=None):
    """Style commun à tous les graphiques Plotly."""
    fig.update_layout(height=hauteur, margin=dict(l=10, r=20, t=30, b=10),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Inter, sans-serif", color=TEXTE, size=14),
                      hoverlabel=dict(bgcolor=CARTE, bordercolor=BORDURE,
                                      font=dict(family="Inter, sans-serif", color=TEXTE)),
                      legend=dict(orientation="h", y=1.1, x=0), separators=", ")
    fig.update_xaxes(showgrid=False, linecolor=BORDURE, title=titre_x)
    fig.update_yaxes(gridcolor=GRILLE, zeroline=False, title=titre_y)
    return fig


def surligner_periodes(fig, legende=True):
    """Surligne les périodes sensibles (semaines 4-7 et 15-16)."""
    for i, (a, b) in enumerate(hz.PERIODES_SENSIBLES):
        fig.add_vrect(x0=a - 0.5, x1=b + 0.5, fillcolor=ORANGE, opacity=0.10, line_width=0,
                      annotation_text="Période sensible" if (i == 0 and legende) else "",
                      annotation_position="top left",
                      annotation_font=dict(size=11, color=ORANGE))
    return fig


def afficher_graphique(fig):
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def chiffre_cle(colonne, valeur, libelle, detail="", couleur=VIOLET):
    colonne.markdown(f'<div class="kpi"><div class="kpi-valeur" style="color:{couleur}">{valeur}</div>'
                     f'<div class="kpi-libelle">{libelle}</div><div class="kpi-detail">{detail}</div></div>',
                     unsafe_allow_html=True)


def titre_section(numero, texte):
    st.markdown(f'<div class="titre-section"><span class="num">{numero}</span> · {texte}</div>',
                unsafe_allow_html=True)


def aller_a(page, id_etudiant=None):
    """Change de page (et, si besoin, choisit l'étudiant de la fiche)."""
    st.session_state.page = page
    if id_etudiant is not None:
        st.session_state.id_fiche = id_etudiant


def bandeau_bas():
    st.markdown('<div class="bandeau-bas">Outil d\'aide à la décision, pas un verdict sur un étudiant'
                ' · identifiants pseudonymisés</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# 4. Page 1 : Vue d'ensemble
# ---------------------------------------------------------------------------
def carte_effet(colonne, titre, hr, explication, decimales=2):
    """Carte « Qui ? » : effet d'une variable dans le Cox (▲ plus de risque, ▼ moins)."""
    plus = hr > 1
    couleur = ORANGE if plus else VERT
    sens = "▲ associé à plus de risque" if plus else "▼ associé à moins de risque"
    colonne.markdown(f'<div class="effet" style="border-left-color:{couleur}">'
                     f'<div class="titre">{titre}</div>'
                     f'<div class="valeur" style="color:{couleur}">risque × {fr(hr, decimales)}</div>'
                     f'<div class="detail"><b>{sens}</b><br>{explication}</div></div>',
                     unsafe_allow_html=True)


def page_vue_ensemble(m):
    filieres = sorted(m["base"]["filiere"].dropna().unique())
    choix = st.selectbox("Filière", [TOUTES] + filieres, key="filiere_vue")
    base, risques = m["base"], m["risques"]
    if choix != TOUTES:
        base = base[base["filiere"] == choix]
        risques = risques[risques["filiere"] == choix]

    # Phrase d'ouverture, calculée
    # (décrochages dont la semaine T est dans 4-7 ou 15-16) / (tous les décrochages)
    n = len(base)
    dans_periodes, nb_decroch = hz.part_dans_periodes(base)
    part_periodes = dans_periodes / nb_decroch if nb_decroch else 0
    pic = hz.semaine_pic_risque(base)
    lieu = "" if choix == TOUTES else f" en {choix}"
    st.markdown(f'<div class="ouverture">Sur les <b>{fr(n, 0)}</b> étudiants suivis{lieu}, '
                f'<b>{fr(nb_decroch, 0)}</b> ont décroché. <b>{pct(part_periodes)}</b> des décrochages '
                f'sont constatés pendant les semaines {texte_periodes()} : c\'est là que l\'attention '
                f'compte le plus.</div>', unsafe_allow_html=True)

    # 4 chiffres clés
    c1, c2, c3, c4 = st.columns(4)
    chiffre_cle(c1, fr(n, 0), "étudiants suivis", "cohortes " + " et ".join(sorted(base["cohorte"].astype(str).unique())))
    chiffre_cle(c2, fr(nb_decroch, 0), "décrochages", f"soit {pct(nb_decroch / n, 1)} des étudiants", ORANGE)
    chiffre_cle(c3, fr(int(risques["alerte"].sum()), 0), f"étudiants alertés ({hz.COHORTE_ALERTE})",
                f"sur {fr(len(risques), 0)} · seuil de risque {pct(m['seuil'])}", ORANGE)
    chiffre_cle(c4, f"S{pic}", "semaine du pic de risque", "plus forte part de décrochages parmi les présents")

    # 01 · Quand ?
    titre_section("01", "Quand ?")
    with st.container(key="carte_km"):
        km = hz.kaplan_meier(base)
        fig = go.Figure(go.Scatter(x=km.index, y=km.values, mode="lines", line=dict(color=VIOLET, width=2.5),
                                   line_shape="hv", name="Encore inscrits",
                                   hovertemplate="Semaine %{x} : %{y:.1%} encore inscrits<extra></extra>"))
        surligner_periodes(fig)
        fig.update_yaxes(tickformat=".0%")
        afficher_graphique(mise_en_forme(fig, 360, "Semaine de l'année", "Part d'étudiants encore inscrits"))
        st.caption("Courbe de Kaplan-Meier : part d'étudiants encore inscrits au fil des semaines. "
                   f"Zones orangées : semaines {texte_periodes()}.")

    # 02 · Qui ?
    titre_section("02", "Qui ?")
    e = hz.effets_cox(m["cox_global"])
    hausse_double = e["distance"]["hr_double"] - 1
    k1, k2, k3, k4 = st.columns(4)
    carte_effet(k1, "Emploi en parallèle", e["emploi"]["hr"], "avec emploi, comparé à sans emploi")
    carte_effet(k2, "Distance au campus", e["distance"]["hr"],
                f"par unité de log de la distance, soit environ +{pct(hausse_double)} quand la distance "
                "double", decimales=3)
    carte_effet(k3, "Note du bac", e["note_bac"]["hr"], "pour chaque point de plus au bac")
    carte_effet(k4, "Bourse", e["bourse"]["hr"], "boursier, comparé à non boursier")
    st.caption(f"Rapports de risque du modèle de Cox principal (notebook 03) : les deux cohortes "
               f"({fr(len(m['df']), 0)} étudiants aux données complètes), stratifié par "
               "cohorte, toutes filières, à autres caractéristiques égales. Ce sont des associations, pas des "
               "causes. Ces cartes ne changent pas avec le filtre « Filière ». Les risques individuels et les "
               f"alertes viennent d'un autre Cox, entraîné sur la cohorte {hz.COHORTE_ENTRAINEMENT} seulement "
               f"pour prédire {hz.COHORTE_ALERTE}.")

    with st.container(key="carte_filieres"):
        parts = hz.part_decrochage_par_filiere(m["base"]).sort_values()
        couleurs = [VIOLET if (choix == TOUTES or f == choix) else LAVANDE for f in parts.index]
        fig = go.Figure(go.Bar(x=parts.values, y=parts.index, orientation="h", marker_color=couleurs,
                               marker_cornerradius=4, text=[pct(v, 1) for v in parts.values],
                               textposition="outside",
                               hovertemplate="%{y} : %{x:.1%} ont décroché<extra></extra>"))
        fig.update_xaxes(tickformat=".0%", range=[0, parts.max() * 1.2])
        afficher_graphique(mise_en_forme(fig, 300, "Part d'étudiants qui ont décroché"))
        st.caption("Part qui décroche par filière (toutes cohortes)."
                   + ("" if choix == TOUTES else f" La filière choisie ({choix}) est en violet foncé."))

    # 03 · Que faire ?
    titre_section("03", "Que faire ?")
    b1, b2 = st.columns(2)
    b1.button("→ Voir les étudiants à risque", type="primary", width="stretch",
              on_click=aller_a, args=("Étudiants à risque",))
    b2.button("→ Voir l'effet du tutorat", type="primary", width="stretch",
              on_click=aller_a, args=("Effet du tutorat",))


# ---------------------------------------------------------------------------
# 5. Page 2 : Étudiants à risque
# ---------------------------------------------------------------------------
def page_etudiants_risque(m):
    alertes = m["risques"][m["risques"]["alerte"] == 1]
    st.markdown(f'<div class="bandeau">Les <b>{fr(len(alertes), 0)}</b> étudiants alertés de la cohorte '
                f'{hz.COHORTE_ALERTE} : les {pct(1 - hz.QUANTILE_ALERTE)} les plus à risque de décrocher avant '
                f'la semaine {hz.SEMAINE_HORIZON} (risque ≥ {pct(m["seuil"])}).</div>', unsafe_allow_html=True)
    st.write("")

    f1, f2, f3, f4 = st.columns(4)
    filiere = f1.selectbox("Filière", [TOUTES] + sorted(alertes["filiere"].unique()))
    tutorat = f2.selectbox("Tutorat", ["Tous", "Tutorés", "Non tutorés"])
    boursier = f3.selectbox("Boursier", ["Tous", "Oui", "Non"])
    niveau = f4.selectbox("Niveau de risque", ["Tous", "Élevé", "Modéré"],
                          help=f"Élevé si le risque est d'au moins {pct(hz.SEUIL_RISQUE_ELEVE)}, Modéré sinon.")

    t = alertes
    if filiere != TOUTES:
        t = t[t["filiere"] == filiere]
    if tutorat != "Tous":
        t = t[t["tutore"] == (1 if tutorat == "Tutorés" else 0)]
    if boursier != "Tous":
        t = t[t["boursier"] == boursier]
    if niveau != "Tous":
        t = t[t["niveau"] == niveau]

    tableau = t.assign(
        Risque=(t["risque20"] * 100).round().astype(int),
        Tutorat=[f"Oui (S{int(l['semaine_debut_tutorat'])})" if hz.est_tutore(l) else "Non"
                 for _, l in t.iterrows()],
    ).rename(columns={"id_etudiant": "Identifiant", "facteur_principal": "Principal facteur",
                      "filiere": "Filière", "niveau": "Niveau"})
    tableau = tableau[["Identifiant", "Risque", "Niveau", "Principal facteur", "Tutorat", "Filière"]]

    st.caption(f"{fr(len(tableau), 0)} étudiant(s) affiché(s), du plus au moins à risque. "
               "Cliquez sur une ligne pour choisir un étudiant.")
    choix = st.dataframe(
        tableau, hide_index=True, width="stretch", height=430, on_select="rerun",
        selection_mode="single-row",
        column_config={"Risque": st.column_config.ProgressColumn(
            f"Risque avant S{hz.SEMAINE_HORIZON}", format="%d %%", min_value=0, max_value=100, color=ORANGE)})

    lignes = choix.selection.rows
    if lignes:
        id_choisi = tableau.iloc[lignes[0]]["Identifiant"]
        st.button(f"Ouvrir la fiche de {id_choisi}", type="primary",
                  on_click=aller_a, args=("Fiche étudiant", id_choisi))
    else:
        st.info("Sélectionnez un étudiant dans la liste pour ouvrir sa fiche.")


# ---------------------------------------------------------------------------
# 6. Page 3 : Fiche étudiant
# ---------------------------------------------------------------------------
def jauge(risque, seuil, alerte):
    """Jauge en arc du risque, avec le seuil d'alerte."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=risque * 100,
        number=dict(suffix=" %", valueformat=".0f", font=dict(family="Sora, sans-serif", size=44,
                                                              color=ORANGE if alerte else VIOLET)),
        gauge=dict(shape="angular", axis=dict(range=[0, 100], ticksuffix=" %", tickcolor=BORDURE),
                   bar=dict(color=ORANGE if alerte else VIOLET, thickness=0.28),
                   bgcolor=CREME, borderwidth=0,
                   steps=[dict(range=[0, seuil * 100], color="#EFE6D8"),
                          dict(range=[seuil * 100, 100], color="#F5DED6")],
                   threshold=dict(line=dict(color=TEXTE, width=3), thickness=0.9, value=seuil * 100))))
    fig.update_layout(height=250, margin=dict(l=45, r=45, t=20, b=0), paper_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Inter, sans-serif", color=TEXTE), separators=", ")
    return fig


def page_fiche(m):
    risques = m["risques"]
    ids = sorted(risques["id_etudiant"])
    if st.session_state.get("id_fiche") not in ids:
        st.session_state.id_fiche = risques.iloc[0]["id_etudiant"]
    id_et = st.selectbox(f"Rechercher un étudiant (cohorte {hz.COHORTE_ALERTE}) par identifiant",
                         ids, key="id_fiche")
    ligne = risques[risques["id_etudiant"] == id_et].iloc[0]
    fiche = hz.construire_fiche(ligne, m["cox"], m["moyennes"], m["seuil"], m["messages"])

    badge = ('<span class="etiquette etiquette-alerte">▲ Alerté</span>' if fiche["alerte"]
             else '<span class="etiquette etiquette-ok">Non alerté</span>')
    st.markdown(f'<h3 style="margin-bottom:0">{fiche["identifiant"]} {badge}</h3>'
                f'<div class="mention">{fiche["filiere"]} · niveau de risque : {fiche["niveau"]}</div>',
                unsafe_allow_html=True)

    g, d = st.columns([1, 1.6])
    with g, st.container(key="carte_jauge"):
        st.markdown(f"**Risque estimé de décrocher avant la semaine {hz.SEMAINE_HORIZON}**")
        afficher_graphique(jauge(ligne["risque20"], m["seuil"], fiche["alerte"]))
        st.caption(f"Trait noir : seuil d'alerte ({fiche['seuil_pourcent']} %), "
                   f"au-delà duquel se trouvent les {pct(1 - hz.QUANTILE_ALERTE)} les plus à risque.")
    with d, st.container(key="carte_courbe"):
        st.markdown("**Sa courbe de survie comparée à la moyenne de la cohorte**")
        perso = hz.courbe_survie_etudiant(m["cox"], ligne, m["variables"])
        moy = courbe_moyenne(m)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=moy.index, y=moy.values, mode="lines", line_shape="hv",
                                 name=f"Moyenne cohorte {hz.COHORTE_ALERTE}",
                                 line=dict(color=LAVANDE, width=2, dash="dash"),
                                 hovertemplate="Semaine %{x} : %{y:.1%}<extra>Moyenne</extra>"))
        fig.add_trace(go.Scatter(x=perso.index, y=perso.values, mode="lines", line_shape="hv",
                                 name=fiche["identifiant"], line=dict(color=ORANGE, width=2.5),
                                 hovertemplate="Semaine %{x} : %{y:.1%}<extra>" + fiche["identifiant"] + "</extra>"))
        surligner_periodes(fig, legende=False)
        fig.add_vline(x=hz.SEMAINE_HORIZON, line=dict(color=TEXTE, width=1, dash="dot"),
                      annotation_text=f"S{hz.SEMAINE_HORIZON}", annotation_position="bottom right")
        fig.update_yaxes(tickformat=".0%")
        afficher_graphique(mise_en_forme(fig, 270, "Semaine", "Probabilité d'être encore inscrit"))
        st.caption(f"Zones orangées : semaines sensibles ({texte_periodes()}). Pointillés : semaine {hz.SEMAINE_HORIZON}.")

    a, b = st.columns(2)
    with a, st.container(key="carte_points"):
        st.markdown("**Points d'attention** (facteurs associés au risque)")
        if fiche["facteurs"]:
            st.markdown("\n".join(f"- {f[0].upper() + f[1:]}." for f in fiche["facteurs"]))
        else:
            st.markdown("Aucun des facteurs suivis n'augmente son risque par rapport à la moyenne.")
        st.markdown(f"**Tutorat :** {fiche['tutorat']}.")
        st.markdown(f"**Suggestion :** {fiche['suggestion']}")

    with b, st.container(key="carte_resume"):
        st.markdown('**Messages récents** <span class="etiquette etiquette-ia">Résumé par l\'IA</span>',
                    unsafe_allow_html=True)
        textes = [x["texte"] for x in fiche["messages"]]
        resumes = st.session_state.setdefault("resumes", {})
        # Le bouton n'apparaît que s'il y a au moins un message à résumer.
        regenerer = st.button("Régénérer le résumé") if textes else False
        if id_et not in resumes or regenerer:
            with st.spinner(f"Le modèle local ({hz.MODELE_LLM}) résume les messages…"):
                resumes[id_et] = hz.resumer_messages(textes)
        st.markdown(resumes[id_et])
        if textes:
            st.caption(f"Résumé des {len(textes)} dernier(s) message(s), fait par un modèle de langage local "
                       f"({hz.MODELE_LLM}) qui ne voit que le texte des messages.")
            with st.expander("Voir les messages (pseudonymisés)"):
                for x in fiche["messages"]:
                    st.markdown(f"- *Semaine {x['semaine']} · {x['canal']}* : {x['texte']}")

    st.markdown('<p class="mention">Les chiffres viennent du modèle statistique, pas de l\'IA.</p>',
                unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# 7. Page 4 : Effet du tutorat
# ---------------------------------------------------------------------------
def page_tutorat(m):
    r = resultats_tutorat()
    baisse = 1 - r["hr"]
    st.markdown(f'<div class="phrase-reponse">Être tutoré avant la semaine {hz.SEMAINE_LANDMARK} est associé '
                f'à un risque de décrochage environ {pct(baisse)} plus faible.</div>'
                f'<p>Rapport de risque pondéré : <b>{fr(r["hr"])}</b> '
                f'(intervalle de confiance à 95 % : {fr(r["hr_bas"])} – {fr(r["hr_haut"])}).</p>',
                unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    chiffre_cle(c1, fr(r["hr"]), "HR pondéré (IPTW)", f"IC 95 % : {fr(r['hr_bas'])} – {fr(r['hr_haut'])}", VERT)
    chiffre_cle(c2, f"+{fr(r['rmst'])} sem.", "différence de RMST",
                f"temps moyen en plus avant décrochage · IC 95 % : {fr(r['rmst_bas'])} – {fr(r['rmst_haut'])}", VERT)
    chiffre_cle(c3, fr(r["e_value"]), "E-value",
                f"{fr(r['e_value_borne'])} pour la borne de l'IC la plus proche de 1")
    st.write("")

    a, b = st.columns(2)
    with a, st.container(key="carte_etapes"):
        st.markdown("**De l'analyse naïve à l'estimation corrigée, en 3 étapes**")
        etapes = r["etapes"].iloc[::-1]
        couleurs = [VERT if i == len(r["etapes"]) - 1 else LAVANDE for i in etapes.index]
        fig = go.Figure(go.Scatter(
            x=etapes["HR"], y=etapes["Étape"], mode="markers+text", text=[fr(v) for v in etapes["HR"]],
            textposition="top center", marker=dict(size=13, color=couleurs, line=dict(color=CARTE, width=2)),
            error_x=dict(type="data", symmetric=False, array=etapes["IC95_haut"] - etapes["HR"],
                         arrayminus=etapes["HR"] - etapes["IC95_bas"], color=TEXTE, thickness=1.5, width=5),
            hovertemplate="%{y} : HR %{x:.2f}<extra></extra>"))
        fig.add_vline(x=1, line=dict(color=TEXTE, width=1, dash="dash"),
                      annotation_text="1 = pas de différence", annotation_position="top")
        afficher_graphique(mise_en_forme(fig, 320, "Rapport de risque du tutorat (HR, IC 95 %)"))
        st.caption("La comparaison naïve est trop optimiste (temps immortel : un tutoré doit déjà être "
                   "resté inscrit pour être tutoré). Le landmark corrige ce biais, puis la pondération IPTW "
                   "corrige les différences de profil entre tutorés et non tutorés.")

    with b, st.container(key="carte_km_ponderees"):
        st.markdown("**Kaplan-Meier pondérées (IPTW)**")
        courbes = courbes_ponderees(m["landmark"])
        fig = go.Figure()
        for g, nom, couleur in [(0, "Non tutorés", LAVANDE), (1, "Tutorés", VERT)]:
            c = courbes[g]
            c = c[c.index + hz.SEMAINE_LANDMARK <= SEMAINE_MAX_TUTORAT]  # semaines 8 à 30
            semaines = c.index + hz.SEMAINE_LANDMARK
            fig.add_trace(go.Scatter(x=semaines, y=c.values, mode="lines", line_shape="hv", name=nom,
                                     line=dict(color=couleur, width=2.5),
                                     hovertemplate="Semaine %{x} : %{y:.1%}<extra>" + nom + "</extra>"))
        fig.update_xaxes(range=[hz.SEMAINE_LANDMARK, SEMAINE_MAX_TUTORAT], dtick=2)
        fig.update_yaxes(tickformat=".0%")
        fig.update_layout(showlegend=True)
        afficher_graphique(mise_en_forme(fig, 320, "Semaine de l'année", "Part d'étudiants encore inscrits"))
        st.caption(f"Étudiants encore inscrits à la semaine {hz.SEMAINE_LANDMARK}, pondérés pour que les deux "
                   "groupes aient des profils comparables.")

    with st.container(key="carte_sensibilite"):
        st.markdown("**Analyses de sensibilité** : l'estimation change-t-elle si on modifie les choix ?")
        s = r["sensibilite"]
        tableau = s[["Analyse", "Étudiants", "Tutorés"]].assign(
            **{"HR (IC 95 %)": [f"{fr(h)} ({fr(lo)} – {fr(hi)})"
                                for h, lo, hi in zip(s["HR"], s["IC95_bas"], s["IC95_haut"])]})
        st.dataframe(tableau, hide_index=True, width="stretch")
        st.caption(f"Dans toutes les analyses, le HR reste entre {fr(s['HR'].min())} et {fr(s['HR'].max())}, "
                   "et l'intervalle de confiance reste sous 1." if (s["IC95_haut"] < 1).all() else
                   f"Le HR varie entre {fr(s['HR'].min())} et {fr(s['HR'].max())} selon les analyses.")

    st.write("")
    st.markdown(f"""<div class="encadre"><b>Hypothèses et limites</b>
<ul>
<li><b>Pas d'expérience contrôlée</b> : le tutorat n'a pas été attribué au hasard. La pondération (IPTW) équilibre
seulement les caractéristiques observées ; un facteur non mesuré (motivation, situation familiale…) pourrait
biaiser l'estimation.</li>
<li><b>E-value de {fr(r['e_value'])}</b> : pour annuler l'effet observé, un facteur caché devrait être associé à la
fois au tutorat et au décrochage avec un risque relatif d'au moins {fr(r['e_value'])}
({fr(r['e_value_borne'])} pour que l'intervalle de confiance touche 1).</li>
<li><b>Landmark à la semaine {hz.SEMAINE_LANDMARK}</b> : on compare les étudiants tutorés avant la semaine
{hz.SEMAINE_LANDMARK} aux non tutorés, parmi ceux encore inscrits à cette date. Le résultat vaut pour cette
population, pas pour un tutorat commencé plus tard.</li>
<li><b>Hypothèses du modèle</b> : risques proportionnels (modèle de Cox), support commun des scores de propension,
définition du décrochage par une règle d'inactivité (testée avec 3 et 5 semaines ci-dessus).</li>
<li><b>Vocabulaire</b> : le tutorat est <i>associé à</i> moins de décrochage ; ces résultats aident à décider,
ils ne prouvent pas une cause à l'échelle d'un étudiant.</li>
</ul></div>""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# 8. Programme principal : en-tête, menu, page choisie, bandeau du bas
# ---------------------------------------------------------------------------
def main():
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(ENTETE, unsafe_allow_html=True)
    st.session_state.setdefault("page", PAGES[0])

    # Menu de navigation dans la barre latérale (mêmes 4 pages, même ordre)
    with st.sidebar:
        st.markdown('<div class="menu-titre">Horizon <span>·</span> Menu</div><div class="menu-trait"></div>',
                    unsafe_allow_html=True)
        with st.container(key="menu"):
            for nom in PAGES:
                st.button(nom, width="stretch", on_click=aller_a, args=(nom,),
                          type="primary" if st.session_state.page == nom else "secondary")

    m = modele()
    page = st.session_state.page
    if page == "Vue d'ensemble":
        page_vue_ensemble(m)
    elif page == "Étudiants à risque":
        page_etudiants_risque(m)
    elif page == "Fiche étudiant":
        page_fiche(m)
    else:
        page_tutorat(m)
    bandeau_bas()


main()
