"""Fonctions de calcul du tableau de bord Horizon (tâche DB-01).

Ce fichier ne fait aucun affichage : il charge les données de data/processed/,
reproduit le modèle de Cox principal de notebooks/03_survie.ipynb (cartes
« Qui ? ») et le modèle de Cox de prédiction validé dans
notebooks/04_ml_survie.ipynb et notebooks/06_llm.ipynb, construit les fiches d'alerte (version v3) et lit les
résultats de l'analyse causale dans docs/figures/.
L'application Streamlit (app/app.py) appelle ces fonctions.
"""

import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from lifelines import CoxPHFitter, KaplanMeierFitter
from lifelines.exceptions import StatisticalWarning

# ---------------------------------------------------------------------------
# Réglages : ce sont des RÈGLES choisies par l'équipe, pas des résultats.
# Tous les résultats (risques, seuil, effectifs, HR...) sont calculés ou lus.
# ---------------------------------------------------------------------------
RACINE = Path(__file__).resolve().parents[1]
DOSSIER_DONNEES = RACINE / "data" / "processed"
DOSSIER_FIGURES = RACINE / "docs" / "figures"

COHORTE_ENTRAINEMENT = "2024"
COHORTE_ALERTE = "2025"
SEMAINE_HORIZON = 20            # risque de décrocher avant la semaine 20
QUANTILE_ALERTE = 0.75          # alerte = les 25 % les plus à risque
SEUIL_RISQUE_ELEVE = 0.45       # niveau « Élevé » si risque >= 45 %
SEMAINE_LANDMARK = 8            # landmark de l'analyse causale
PERIODES_SENSIBLES = [(4, 7), (15, 16)]  # semaines surlignées sur les courbes
NB_FACTEURS = 3
NB_MESSAGES = 3
FILIERE_REFERENCE = "Communication"

MODELE_LLM = "qwen2.5:3b"
OPTIONS_LLM = {"temperature": 0, "seed": 42}
RESUME_INDISPONIBLE = "Résumé indisponible"

# Consigne v3, reprise mot pour mot de notebooks/06_llm.ipynb.
CONSIGNES_V3 = """Tu résumes, pour un conseiller pédagogique, les messages récents d'un étudiant.
Réponds par UNE SEULE phrase en français, à la troisième personne,
qui commence par « L'étudiant(e) ».
Décris seulement ce qui est écrit dans les messages, avec tes propres mots.
N'interprète pas : n'ajoute aucune intention, aucun motif, aucun sentiment
et aucun trait de caractère qui ne sont pas écrits dans les messages.
Garde les informations importantes (travail, fatigue, argent, envie d'arrêter).
Ne recopie pas les messages. N'écris aucun chiffre. N'écris jamais [NOM], [EMAIL] ni [TELEPHONE].
Exemple 1 :
Messages : « Je n'arrive plus à suivre, je pense arrêter. »
Réponse : L'étudiant(e) dit ne plus réussir à suivre et envisage d'arrêter.
Exemple 2 :
Messages : « Quand a lieu l'examen ? »
Réponse : L'étudiant(e) demande la date de l'examen."""

# Colonnes indispensables au modèle (une ligne incomplète est retirée).
COLONNES_MODELE = ["T", "E", "genre", "age", "boursier", "filiere", "note_bac",
                   "distance_campus_km", "emploi_parallele", "cohorte"]

# Variables qui peuvent apparaître comme « points d'attention » sur la fiche
# (ni le genre, ni la filière : ce n'est pas utile au conseiller).
VARIABLES_FICHE = ["emploi_oui", "note_bac", "log_distance", "age", "boursier_oui"]

# Noms courts des facteurs, pour la liste des étudiants à risque.
NOMS_FACTEURS = {"emploi_oui": "Emploi en parallèle", "note_bac": "Note du bac",
                 "log_distance": "Distance au campus", "age": "Âge",
                 "boursier_oui": "Bourse"}


# ---------------------------------------------------------------------------
# 1. Chargement et préparation des données
# ---------------------------------------------------------------------------
def charger_donnees(dossier=DOSSIER_DONNEES):
    """Lit les trois fichiers utiles de data/processed/.

    Renvoie un dictionnaire avec :
    - "base" : base_survie.csv (un étudiant par ligne) ;
    - "messages" : messages.csv (pseudonymisés) ;
    - "landmark" : base_landmark8_iptw.csv (analyse causale, poids w).
    """
    dossier = Path(dossier)
    return {
        "base": pd.read_csv(dossier / "base_survie.csv"),
        "messages": pd.read_csv(dossier / "messages.csv"),
        "landmark": pd.read_csv(dossier / "base_landmark8_iptw.csv"),
    }


def preparer_variables(base):
    """Prépare les variables du modèle de Cox, comme dans le notebook 04.

    - retire les lignes où une colonne de COLONNES_MODELE manque ;
    - crée homme, boursier_oui, emploi_oui (0 ou 1) et log_distance ;
    - crée un indicateur par filière (Communication sert de référence).

    Renvoie (df, variables) : la table préparée et la liste des variables.
    """
    df = base.dropna(subset=COLONNES_MODELE).copy()
    df["cohorte"] = df["cohorte"].astype(str)
    df["homme"] = (df["genre"] == "M").astype(int)
    df["boursier_oui"] = (df["boursier"] == "Oui").astype(int)
    df["emploi_oui"] = (df["emploi_parallele"] == "Oui").astype(int)
    df["log_distance"] = np.log(df["distance_campus_km"])
    filieres = pd.get_dummies(df["filiere"], prefix="fil", dtype=int)
    filieres = filieres.drop(columns="fil_" + FILIERE_REFERENCE)
    filieres.columns = [c.replace(" ", "_") for c in filieres.columns]
    df = df.join(filieres)
    variables = (["homme", "age", "boursier_oui", "note_bac", "log_distance", "emploi_oui"]
                 + list(filieres.columns))
    return df, variables


# ---------------------------------------------------------------------------
# 2. Modèle de Cox et risques
# ---------------------------------------------------------------------------
def entrainer_cox(df, variables):
    """Entraîne le modèle de Cox (lifelines) sur la cohorte 2024.

    Renvoie (cox, moyennes) : le modèle entraîné et la moyenne de chaque
    variable en 2024 (utile pour dire si un étudiant est « au-dessus » ou
    « en dessous » de la moyenne).
    """
    train = df[df["cohorte"] == COHORTE_ENTRAINEMENT]
    cox = CoxPHFitter().fit(train[["T", "E"] + variables], duration_col="T", event_col="E")
    return cox, train[variables].mean()


def entrainer_cox_global(df, variables):
    """Modèle de Cox principal du notebook 03 (sert seulement aux cartes « Qui ? »).

    Il utilise les deux cohortes (4679 étudiants aux données complètes) et il
    est stratifié par cohorte (strata=["cohorte_2025"]) : chaque cohorte a son
    propre risque de base, et les effets des variables sont communs.
    Les risques individuels et les alertes, eux, viennent du modèle entraîné
    sur 2024 seulement (entrainer_cox), pour prédire 2025 sans la « voir ».
    """
    d = df.assign(cohorte_2025=(df["cohorte"] == COHORTE_ALERTE).astype(int))
    return CoxPHFitter().fit(d[["T", "E", "cohorte_2025"] + variables], duration_col="T",
                             event_col="E", strata=["cohorte_2025"])


def calculer_risques(cox, df, variables):
    """Calcule le risque de chaque étudiant de la cohorte 2025.

    risque20 = 1 - survie(20) : probabilité estimée de décrocher avant la
    semaine 20. Le seuil d'alerte est le quantile 0,75 des risques : les
    25 % les plus à risque sont « alertés ».

    Renvoie (table_2025, seuil). La table contient en plus les colonnes
    risque20, alerte (0/1) et niveau (« Élevé » ou « Modéré »).
    """
    test = df[df["cohorte"] == COHORTE_ALERTE].copy()
    survie = cox.predict_survival_function(test[variables], times=[SEMAINE_HORIZON])
    test["risque20"] = 1 - survie.T.values[:, 0]
    seuil = test["risque20"].quantile(QUANTILE_ALERTE)
    test["alerte"] = (test["risque20"] >= seuil).astype(int)
    test["niveau"] = np.where(test["risque20"] >= SEUIL_RISQUE_ELEVE, "Élevé", "Modéré")
    return test, seuil


def effets_cox(cox):
    """Effets du Cox principal (notebook 03) pour les 4 cartes « Qui ? ».

    Chaque HR vaut exp(coefficient), comme dans le tableau du notebook 03 :
    - emploi, bourse : avec / sans ;
    - note du bac : pour un point de plus au bac ;
    - distance : pour une unité de plus de log(distance). On donne aussi
      l'effet quand la distance double : 2 ** coefficient (= HR ** ln 2).

    Renvoie un dictionnaire {clé: {"hr": ..., "p": ...}} ; la distance a en
    plus "hr_double".
    """
    coef, p = cox.params_, cox.summary["p"]
    effets = {cle: {"hr": float(np.exp(coef[v])), "p": float(p[v])}
              for cle, v in [("emploi", "emploi_oui"), ("distance", "log_distance"),
                             ("note_bac", "note_bac"), ("bourse", "boursier_oui")]}
    effets["distance"]["hr_double"] = float(2 ** coef["log_distance"])
    return effets


def part_dans_periodes(table, periodes=PERIODES_SENSIBLES):
    """Part des décrochages (E = 1) dont la semaine T tombe dans les périodes sensibles.

    Bornes comprises : (4, 7) compte les semaines 4, 5, 6 et 7.
    Renvoie (nombre dans les périodes, nombre total de décrochages).
    """
    decroch = table[table["E"] == 1]
    dans = sum(int(decroch["T"].between(a, b).sum()) for a, b in periodes)
    return dans, len(decroch)


def courbe_survie_etudiant(cox, ligne, variables):
    """Courbe de survie prédite par le Cox pour un étudiant.

    Renvoie une Series : index = semaine, valeur = probabilité d'être
    encore inscrit à cette semaine.
    """
    x = pd.DataFrame([ligne[variables].astype(float)])
    return cox.predict_survival_function(x).iloc[:, 0]


def courbe_survie_moyenne(cox, table, variables):
    """Moyenne des courbes de survie prédites pour tous les étudiants d'une table."""
    return cox.predict_survival_function(table[variables]).mean(axis=1)


# ---------------------------------------------------------------------------
# 3. Fiche d'alerte (version v3)
# ---------------------------------------------------------------------------
def contributions(ligne, cox, moyennes):
    """Contribution de chaque variable de la fiche au risque de l'étudiant.

    contribution = coefficient du Cox × (valeur de l'étudiant - moyenne 2024).
    Une contribution positive veut dire que cette variable augmente le risque
    de cet étudiant par rapport à un étudiant moyen.
    """
    return {v: cox.params_[v] * (ligne[v] - moyennes[v]) for v in VARIABLES_FICHE}


def facteurs_principaux(ligne, cox, moyennes, n=NB_FACTEURS):
    """Les n variables qui augmentent le plus le risque (contribution > 0)."""
    contrib = contributions(ligne, cox, moyennes)
    tri = sorted(contrib, key=contrib.get, reverse=True)
    return [v for v in tri if contrib[v] > 0][:n]


def phrase_facteur(variable, ligne, moyennes):
    """Traduit une variable en phrase, avec les vraies valeurs de l'étudiant.

    Même texte que dans le notebook 06, avec la virgule décimale française.
    """
    if variable == "emploi_oui":
        return "exerce un emploi en parallèle" if ligne[variable] == 1 else "n'exerce pas d'emploi en parallèle"
    if variable == "note_bac":
        note, moyenne = f"{ligne['note_bac']:.1f}", f"{moyennes['note_bac']:.1f}"
        return (f"note au bac de {note.replace('.', ',')}/20 "
                f"(moyenne des étudiants : {moyenne.replace('.', ',')})")
    if variable == "log_distance":
        return f"habite à {ligne['distance_campus_km']:.0f} km du campus"
    if variable == "age":
        return f"a {ligne['age']:.0f} ans (moyenne des étudiants : {moyennes['age']:.0f})"
    if variable == "boursier_oui":
        return "est boursier" if ligne[variable] == 1 else "n'est pas boursier"
    return variable


def est_tutore(ligne):
    """Vrai si l'étudiant est tutoré et que la semaine de début est connue."""
    return ligne["tutore"] == 1 and pd.notna(ligne["semaine_debut_tutorat"])


def texte_tutorat(ligne):
    """« oui, depuis la semaine X » ou « non »."""
    if est_tutore(ligne):
        return f"oui, depuis la semaine {int(ligne['semaine_debut_tutorat'])}"
    return "non"


def suggestion(ligne):
    """Suggestion fixe de la fiche v3, selon le statut de tutorat."""
    if est_tutore(ligne):
        return ("Proposer un entretien de suivi pour faire le point sur le tutorat "
                "et les difficultés éventuelles.")
    return "Proposer un entretien et présenter le dispositif de tutorat."


def derniers_messages(messages, id_etudiant, n=NB_MESSAGES):
    """Les n derniers messages non vides d'un étudiant (du plus ancien au plus récent)."""
    m = messages[(messages["id_etudiant"] == id_etudiant) & messages["texte"].notna()]
    return m.sort_values("semaine").tail(n)


def resumer_messages(textes, modele=MODELE_LLM, timeout=120):
    """Demande au LLM local (Ollama) de résumer les messages en une phrase.

    - aucun message : renvoie « Aucun message récent. » sans appeler le LLM ;
    - Ollama absent, éteint ou en erreur : renvoie RESUME_INDISPONIBLE
      au lieu de planter.
    Le LLM ne voit QUE les textes des messages (pas les chiffres du modèle).
    """
    if not textes:
        return "Aucun message récent."
    contenu = "Messages : " + " / ".join(f"« {t} »" for t in textes)
    try:
        import ollama
        client = ollama.Client(timeout=timeout)
        reponse = client.chat(model=modele,
                              messages=[{"role": "system", "content": CONSIGNES_V3},
                                        {"role": "user", "content": contenu}],
                              options=OPTIONS_LLM)
        texte = reponse["message"]["content"].strip()
        return texte or RESUME_INDISPONIBLE
    except Exception:
        return RESUME_INDISPONIBLE


def construire_fiche(ligne, cox, moyennes, seuil, messages):
    """Rassemble toutes les informations chiffrées d'une fiche d'alerte.

    Tout est calculé par des règles fixes ; le résumé des messages (fait par
    le LLM) est demandé à part, avec resumer_messages().
    """
    facteurs = facteurs_principaux(ligne, cox, moyennes)
    msgs = derniers_messages(messages, ligne["id_etudiant"])
    return {
        "identifiant": ligne["id_etudiant"],
        "filiere": ligne["filiere"],
        "risque_pourcent": int(round(ligne["risque20"] * 100)),
        "seuil_pourcent": int(round(seuil * 100)),
        "niveau": ligne["niveau"],
        "alerte": bool(ligne["alerte"]),
        "facteurs": [phrase_facteur(v, ligne, moyennes) for v in facteurs],
        "tutorat": texte_tutorat(ligne),
        "suggestion": suggestion(ligne),
        "messages": [{"semaine": int(r["semaine"]), "canal": r["canal"], "texte": r["texte"]}
                     for _, r in msgs.iterrows()],
    }


def facteur_principal(ligne, cox, moyennes):
    """Nom court du facteur qui augmente le plus le risque (ou « — »)."""
    f = facteurs_principaux(ligne, cox, moyennes, n=1)
    return NOMS_FACTEURS[f[0]] if f else "—"


# ---------------------------------------------------------------------------
# 4. Description de la survie (Kaplan-Meier)
# ---------------------------------------------------------------------------
def kaplan_meier(table, duree="T", evenement="E", poids=None):
    """Courbe de Kaplan-Meier (part d'étudiants encore inscrits au fil des semaines).

    poids : nom d'une colonne de poids (IPTW), ou None.
    Renvoie une Series : index = semaine, valeur = survie.
    """
    km = KaplanMeierFitter()
    w = table[poids] if poids else None
    km.fit(table[duree], table[evenement], weights=w)
    return km.survival_function_.iloc[:, 0]


def risque_par_semaine(table, duree="T", evenement="E"):
    """Risque instantané de chaque semaine : décrochages / étudiants encore présents."""
    km = KaplanMeierFitter().fit(table[duree], table[evenement])
    t = km.event_table
    t = t[t.index > 0]
    return t["observed"] / t["at_risk"]


def semaine_pic_risque(table):
    """Semaine où le risque instantané de décrocher est le plus élevé."""
    return int(risque_par_semaine(table).idxmax())


def part_decrochage_par_filiere(table):
    """Part d'étudiants qui ont décroché (E = 1), par filière, triée."""
    return table.groupby("filiere")["E"].mean().sort_values(ascending=False)


def km_ponderees(landmark):
    """Kaplan-Meier pondérées par les poids IPTW (w), comme dans le notebook 05.

    Renvoie {0: courbe des non tutorés, 1: courbe des tutorés}, en semaines
    après le landmark. lifelines prévient que les poids ne sont pas entiers :
    c'est normal avec l'IPTW, et on n'utilise ici que les courbes (pas leur
    variance), donc on masque cet avertissement.
    """
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", StatisticalWarning)
        return {g: kaplan_meier(landmark[landmark["tutore_L8"] == g], "T_L8", "E", poids="w")
                for g in [0, 1]}


# ---------------------------------------------------------------------------
# 5. Résultats de l'analyse causale (docs/figures/)
# ---------------------------------------------------------------------------
def e_value(hr):
    """E-value (VanderWeele et Ding) d'un HR, événement fréquent.

    Même formule que dans notebooks/05_causal.ipynb : on convertit le HR en
    risque relatif approché, puis E = RR + racine(RR × (RR - 1)).
    C'est la force qu'un facteur de confusion caché devrait avoir pour
    annuler l'effet observé.
    """
    rr = (1 - 0.5 ** np.sqrt(hr)) / (1 - 0.5 ** np.sqrt(1 / hr))
    rr = 1 / rr if rr < 1 else rr
    return float(rr + np.sqrt(rr * (rr - 1)))


def lire_resultats_tutorat(dossier=DOSSIER_FIGURES):
    """Lit les résultats causaux enregistrés par le notebook 05.

    Renvoie un dictionnaire avec :
    - "hr", "hr_bas", "hr_haut" : HR pondéré (IPTW) et son IC 95 % ;
    - "rmst", "rmst_bas", "rmst_haut" : différence de RMST (semaines) ;
    - "e_value", "e_value_borne" : E-value de l'estimation et de la borne
      de l'IC la plus proche de 1 ;
    - "etapes" : tableau des 3 étapes (naïve, temps immortel corrigé, IPTW) ;
    - "sensibilite" : tableau ca05_sensibilite.csv.
    """
    dossier = Path(dossier)
    effet = pd.read_csv(dossier / "ca04_effet_tutorat.csv").set_index("Mesure")
    temps_immortel = pd.read_csv(dossier / "ca01_temps_immortel.csv", index_col=0)
    sensibilite = pd.read_csv(dossier / "ca05_sensibilite.csv")

    hr = effet.loc["HR pondéré"]
    rmst = effet.loc["Différence de RMST (semaines)"]
    borne = hr["IC95_haut"] if hr["Estimation"] < 1 else hr["IC95_bas"]

    ligne_landmark = [i for i in temps_immortel.index if i.lower().startswith("landmark")][0]
    etapes = pd.DataFrame({
        "Étape": ["Analyse naïve", "Temps immortel corrigé", "IPTW (confusion corrigée)"],
        "HR": [temps_immortel.loc["Naïve", "HR"], temps_immortel.loc[ligne_landmark, "HR"],
               hr["Estimation"]],
        "IC95_bas": [temps_immortel.loc["Naïve", "IC95_bas"],
                     temps_immortel.loc[ligne_landmark, "IC95_bas"], hr["IC95_bas"]],
        "IC95_haut": [temps_immortel.loc["Naïve", "IC95_haut"],
                      temps_immortel.loc[ligne_landmark, "IC95_haut"], hr["IC95_haut"]],
    })
    return {
        "hr": float(hr["Estimation"]), "hr_bas": float(hr["IC95_bas"]),
        "hr_haut": float(hr["IC95_haut"]),
        "rmst": float(rmst["Estimation"]), "rmst_bas": float(rmst["IC95_bas"]),
        "rmst_haut": float(rmst["IC95_haut"]),
        "e_value": e_value(hr["Estimation"]), "e_value_borne": e_value(borne),
        "etapes": etapes, "sensibilite": sensibilite,
    }


# ---------------------------------------------------------------------------
# 6. Tout préparer d'un coup (utilisé par l'application)
# ---------------------------------------------------------------------------
def preparer_tout():
    """Charge les données, entraîne le Cox et calcule les risques 2025.

    Renvoie un dictionnaire avec : base, messages, landmark, df, variables,
    cox (entraîné sur 2024), cox_global (notebook 03, deux cohortes,
    stratifié), moyennes, risques (table 2025 + facteur principal), seuil.
    """
    donnees = charger_donnees()
    df, variables = preparer_variables(donnees["base"])
    cox, moyennes = entrainer_cox(df, variables)
    cox_global = entrainer_cox_global(df, variables)
    risques, seuil = calculer_risques(cox, df, variables)
    risques["facteur_principal"] = [facteur_principal(l, cox, moyennes)
                                    for _, l in risques.iterrows()]
    risques = risques.sort_values("risque20", ascending=False)
    return {**donnees, "df": df, "variables": variables, "cox": cox, "cox_global": cox_global,
            "moyennes": moyennes, "risques": risques, "seuil": seuil}
