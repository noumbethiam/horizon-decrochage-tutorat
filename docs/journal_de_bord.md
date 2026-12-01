# Journal de bord

## 18/11/2026

**Fait**
- Dépôt GitHub créé et premier commit (GP-01)
- Trello créé avec les 30 tâches (GP-02)
- Journal de bord et registre des risques créés (GP-03)
- Audit de etudiants.csv : doublons, modalités non harmonisées, valeurs manquantes, colonnes numériques lues comme du texte

**Prévu**
- Lancer value_counts sur les colonnes de catégories
- Nettoyer etudiants.csv (DA-02)

**Blocages**
- Aucun

**Heures** : 6 h

## 20/11/2026

**Fait**
- Nettoyage complet de etudiants.csv (5085 à 5000 lignes), sauvegardé dans data/processed/ (DA-02)
- Nettoyage de inscriptions.csv (5024 à 4990 lignes), sauvegardé dans data/processed/ (DA-03)
- Audit de etudiants.csv et inscriptions.csv (partie de DA-01)

**Prévu**
- Auditer et nettoyer activite_hebdo.csv et tutorat.csv (DA-04)
- Auditer et nettoyer messages.csv (DA-05)
- Terminer DA-01 (audit des 5 fichiers)

**Blocages et erreurs**
- NameError sur df_etudiants : Python oublie les variables quand VS Code est fermé, relancer les cellules de chargement
- KeyError sur id_etudiant : le nom de la colonne contenait un espace à la fin
- Valeurs de boursier codées 0 et 1 non confirmées par LISEZMOI.md : hypothèse notée

**Heures** : environ 1 h 55 (13 h 50 à 14 h 40, 19 h 17 à 20 h 13, 21 h 10 à 21 h 18, pauses déduites)

## 21/11/2026

**Fait**
- Nettoyage de activite_hebdo, tutorat et messages (DA-04, DA-05)
- 10 tests automatiques (pytest) et journal de nettoyage complet (DA-06)
- Construction de base_survie.csv : T, E, tutorat (DA-07, presque fini)

**Prévu**
- Format période-personne pour finir DA-07
- Analyse exploratoire (DA-08), Kaplan-Meier et log-rank (SV-01)

**Blocages et erreurs**
- Mon contrôle des noms ne trouvait que « Je suis », pas « c'est » : règle ajoutée
- 9 étudiants dont le tutorat commence après leur départ : lignes gardées, à traiter dans le DAG (CA-01)

**Heures** : environ 1 h 10 (17 h 08 à 18 h 18)
## 23/11/2026

**Fait**
- Format période-personne (periode_personne.csv, 121934 lignes) : DA-07 terminée

**Prévu**
- Analyse exploratoire (DA-08), Kaplan-Meier et log-rank (SV-01)

**Blocages et erreurs**
- Aucun

**Heures** : [heures du 23/11]

## 24/11/2026

**Fait**
- Analyse exploratoire : profils, taux de censure (71,2 %), deux périodes critiques (DA-08)
- Kaplan-Meier global et par groupe, tests du log-rank, semaines critiques (SV-01)

**Prévu**
- Modèle de Cox et vérification de la proportionnalité (SV-02)
- DAG et choix de la méthode contre le biais du temps immortel (CA-01)

**Blocages et erreurs**
- Aucun

**Heures** : Environ 3h

## 29/11/2026

**Fait**
- SV-02 : modèle de Cox multivarié sur 4679 étudiants (1350 décrochages). Facteurs associés à un risque plus élevé : emploi parallèle (HR 1,77), âge, distance. Associés à un risque plus faible : note du bac (HR 0,84 par point), boursier (HR 0,77), filière Gestion. C-index 0,64. Violation de la proportionnalité pour la cohorte, corrigée par stratification.
- CA-01 : DAG construit. Biais du temps immortel démontré : HR naïf 0,67, contre 1,00 avec covariable dépendante du temps et 0,97 en landmark semaine 8. Table base_landmark8.csv créée.
- GP-04 : burndown du sprint 1, revue et rétrospective (point d'étape avec l'enseignant à compléter).
- GP-05 : planification du sprint 2.
- DA-01 : document d'audit qualité ajouté (docs/audit_qualite.md), commit et carte Trello complétés.
- SV-03 commencée : scikit-survival 0.28.0 installé, notebook 04_ml_survie.ipynb créé.
- Nouveaux notebooks : 00_gestion_projet, 03_survie, 04_ml_survie, 05_causal.

**Prévu**
- Terminer SV-03 : Random Survival Forest, entraînement sur 2024, test sur 2025, C-index.
- Puis SV-04, CA-02, CA-03.

**Blocages et erreurs**
- Je me suis perdue entre plusieurs commits donnés à la suite. Solution : une seule étape à la fois.
- Le fichier audit_qualite.md a été écrasé par une seule ligne, puis corrigé.
- La carte DA-01 n'avait ni description ni commit : les dates ont été retrouvées dans l'historique Trello, puis la carte a été complétée.

**Heures** : de 16 h 15 à 19 h 28, soit 3 h 13 .

30/11 – Début – Fin : 01/12 00:58

Fait : SV-05 (équité), LL-01 et LL-02 (fiches LLM v1 → v3), maquette du tableau de bord,
DB-01 (application Streamlit + Plotly faite avec Claude Code), relecture de l'app sur captures.
Rédaction : document sprint 2, rapport technique, note de synthèse, support de soutenance.
Difficultés : Ollama non reconnu (réglé en redémarrant VS Code), installation de Claude Code (PATH).
Décision : réduire le rôle du LLM au seul résumé des messages (v3) pour éviter les chiffres inventés.
Prochaine fois : corrections de l'app, commit DB-01, DO-01, GP-06, compléter les [__].