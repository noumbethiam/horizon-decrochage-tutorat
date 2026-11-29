# Planification du sprint 2

## Période
À partir du 29/11/2026, après la fin du sprint 1.

## Objectif du sprint
« Modèle prédictif validé, effet causal du tutorat estimé et testé, outils et dossier livrés. »

## Backlog du sprint 2 (toutes les tâches sont conservées)

| Ordre | ID | Tâche | Estimation (h) | Priorité | Dépend de |
|---|---|---|---|---|---|
| 1 | GP-05 | Planifier le sprint 2 | 0,5 | Must | GP-04 |
| 2 | SV-03 | ML de survie, validation temporelle 2024 → 2025 | 3 | Must | SV-02 |
| 3 | SV-04 | Comparer Cox et ML (C-index, Brier intégré, calibration) | 2 | Must | SV-03 |
| 4 | CA-02 | Score de propension et support commun | 2 | Must | CA-01 |
| 5 | CA-03 | IPTW et tableau d'équilibre (SMD) | 2 | Must | CA-02 |
| 6 | CA-04 | HR pondéré, KM pondérées, RMST, bootstrap | 3 | Must | CA-03 |
| 7 | CA-05 | Sensibilité : E-value, landmark semaine 12, règles 3 et 5 semaines | 2 | Must | CA-04 |
| 8 | SV-05 | Équité (genre, boursier) et effet du tutorat selon boursier | 1,5 | Could | SV-04, CA-04 |
| 9 | LL-01 | Fiches d'alerte LLM à partir des sorties du modèle | 2,5 | Should | SV-04 |
| 10 | LL-02 | Évaluer 20 fiches | 1 | Should | LL-01 |
| 11 | DB-01 | Tableau de bord Streamlit | 3 | Should | SV-04, CA-04, LL-01 |
| 12 | DO-01 | README, reproductibilité (script src/, notebooks numérotés, requirements.txt) | 1,5 | Must | toutes les analyses |
| — | DO-02 | Rapport technique (rédaction continue pendant tout le sprint) | 4 | Must | chaque tâche |
| 13 | DO-03 | Note de synthèse de 2 pages | 1,5 | Must | DO-02 |
| 14 | DO-04 | Support de soutenance et vidéo | 2 | Must | DB-01, DO-02 |
| 15 | GP-06 | Dossier de gestion de projet, revue et rétrospective finales | 1,5 | Must | tout |

**Total estimé : 33 h.**

L'ordre suit les dépendances entre tâches : une tâche passe après celles dont elle utilise les résultats.

## Réestimation
Je garde les estimations initiales pour le burndown, afin de pouvoir comparer les deux sprints. Au sprint 1, les tâches ont pris environ 26 % du temps estimé (4 h 07 au lieu de 16 h, sur les 7 tâches mesurées). Je m'attends à un écart plus faible au sprint 2 : les tâches de rédaction (DO-02 à DO-04) et d'évaluation (LL-02) demandent du travail personnel qu'un assistant ne remplace pas. C'est une hypothèse, que je vérifierai en fin de sprint.

## Points de vigilance
- Installer les nouvelles bibliothèques (scikit-survival, statsmodels, scikit-learn, streamlit) et les noter avec leur version dans requirements.txt.
- Noter le début, la fin et les pauses de chaque séance.
- Faire un commit à la fin de chaque carte, avec l'ID de la tâche.