# Revue et rétrospective du sprint 1

## Période
- Du 18/11 au 29/11/2026 (début du projet le 18/11).
- Jours travaillés : 18/11, 20/11, 21/11, 23/11, 24/11, 29/11.

## Revue

**Objectif du sprint** : « Données propres et documentées, survie décrite et modélisée par Cox, stratégie causale arrêtée. »
**Résultat : objectif atteint.** Les 15 tâches du sprint sont terminées.

Ce qui a été livré :
- Audit qualité des 5 fichiers bruts (docs/audit_qualite.md).
- 5 tables nettoyées dans data/processed/, journal de nettoyage, 10 tests automatiques réussis.
- base_survie.csv (5000 étudiants, 1440 décrochages, 71,2 % de censure) et periode_personne.csv (121 934 lignes).
- Analyse exploratoire, Kaplan-Meier, log-rank et semaines critiques (semaines 4 à 7 et 15-16).
- Modèle de Cox multivarié (C-index 0,64), stratifié par cohorte après le test de Schoenfeld.
- DAG, et démonstration du biais du temps immortel : HR naïf 0,67, contre 1,00 (covariable dépendante du temps) et 0,97 (landmark semaine 8).

**Point d'étape avec l'enseignant** : [à compléter : date et retours, ou « pas de point d'étape réalisé pendant le sprint 1 »]

## Burndown

![Burndown du sprint 1](figures/burndown_sprint1.png)

Heures estimées restantes en fin de journée : 30,5 au début, 27,0 (18/11), 21,5 (20/11), 13,0 (21/11), 10,0 (23/11), 6,0 (24/11), 0 (29/11).

**Commentaire sur les écarts** :
- Le sprint s'est étalé sur 12 jours, avec des séances parfois courtes (1 h 10 le 21/11).
- Le palier entre le 24/11 et le 29/11 correspond à des jours sans séance de travail.
- En revanche, chaque tâche a pris beaucoup moins de temps que son estimation. Sur les 7 tâches dont le temps réel est connu (DA-02 à DA-06, SV-02, CA-01), il a fallu 4 h 07 au lieu des 16 h estimées, soit environ 26 % du temps prévu.
- Explication : j'ai utilisé un assistant IA (Claude), qui m'a fourni le code expliqué ligne par ligne. Cet usage est déclaré dans le README. Le temps a surtout servi à lancer, vérifier et comprendre le code, et à rédiger les interprétations.

## Rétrospective

| À garder | À arrêter | À commencer | Actions (échéance) |
|---|---|---|---|
| Journal de nettoyage détaillé, avec chaque décision justifiée | Mettre tout le code dans un seul notebook | Un notebook par grande étape (01_nettoyage, 03_survie, 05_causal…) | Séparer le code en notebooks numérotés (DO-01, fin du sprint 2) |
| Tests automatiques sur les tables nettoyées | Oublier de noter l'heure de fin de séance (23/11 et 24/11) | Noter le début, la fin et les pauses de chaque séance | Dès la prochaine séance |
| Une interprétation écrite pour chaque résultat | Laisser des cartes Trello sans description ni commit | Faire le commit et remplir la carte à la fin de chaque tâche | Commit DA-01 ajouté et cartes vérifiées (29/11) |