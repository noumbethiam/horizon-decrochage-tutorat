# Audit qualité des 5 fichiers bruts (DA-01)

Audit réalisé du 18/11 au 21/11/2026, avant et pendant le nettoyage. Document de synthèse enregistré dans le dépôt le 29/11/2026.
Ce document liste les anomalies détectées dans data/raw/. Les traitements appliqués sont décrits dans docs/journal_nettoyage.md.

## Vue d'ensemble

| Fichier | Séparateur | Lignes brutes | Doublons exacts | Cases vides |
|---|---|---|---|---|
| etudiants.csv | , | 5085 | 60 | 522 |
| inscriptions.csv | ; | 5024 | 20 | 3931 |
| activite_hebdo.csv | , | 130967 | 870 | 74872 |
| tutorat.csv | , | 1291 | 30 | 8 |
| messages.csv | , | 3200 | 0 | 7 |

## etudiants.csv
1. **Noms de colonnes** : `id_etudiant ` avec un espace final, `Distance campus (km)` avec espaces et parenthèses.
2. **Modalités non harmonisées** : genre (10 écritures pour 2 valeurs), boursier (12 écritures, dont 0 et 1), filiere (22 écritures pour 5 filières), mention_bac (15 écritures pour 4 mentions), region_origine (28 écritures pour 14 régions).
3. **Formats de nombres** : âges écrits « 19 ans » (46), virgules décimales dans note_bac (250), distances avec virgule ou « km » (238).
4. **Valeurs impossibles** : âges hors de 17 à 35 (14), notes du bac hors de 10 à 20 (18), distances négatives, nulles ou codées 9999 (25).
5. **Identifiants mal formatés** : 25 (minuscules, espaces).
6. **Doublons** : doublons exacts, et 24 étudiants en double qui ne diffèrent que par la distance.
7. **Valeurs manquantes** : notamment emploi_parallele, mention_bac, region_origine et age.

## inscriptions.csv
1. **Séparateur** : point-virgule au lieu de virgule.
2. **statut_final** : 12 écritures pour 3 valeurs, 41 statuts vides.
3. **Dates** : 4 formats mélangés (2024-10-07, 2024/10/07, 07/10/2024, 7 oct. 2024).
4. **Incohérences de dates** : 12 dates de fin avant la date de début, 6 dates de fin en 2027 (au-delà des 30 semaines).
5. **Abandons sans date de fin** : 22.
6. **Cohérence avec etudiants** : 14 inscriptions d'étudiants inconnus, 10 étudiants sans inscription.
7. **Doublons exacts** : 20.

## activite_hebdo.csv
1. **nb_connexions_lms** : valeurs négatives (45) et valeurs énormes, de 3604 à 8636 (12), alors que les valeurs normales vont de 0 à 26 ; 1298 cases vides.
2. **devoirs_rendus** : valeurs hors de 0 à 2 (30).
3. **semaine** : valeurs hors de 1 à 30 (70 lignes : -1, 0, 31, 32, 99).
4. **note_moyenne** : virgules décimales, 135 notes hors de 0 à 20.
5. **Doublons** : 870 doublons exacts, et 170 couples (étudiant, semaine) répétés avec des valeurs différentes.

## tutorat.csv
1. **Nom de colonne** : `ID Etudiant` mal formaté.
2. **type_tuteur** : 9 écritures pour 2 valeurs (pair, enseignant).
3. **semaine_debut** : valeurs hors de 1 à 30 (10 : 0, 45, 52).
4. **nb_seances** : valeurs négatives (8), 8 cases vides.
5. **Identifiants inconnus** : 6. **Doublons exacts** : 30.

## messages.csv
1. **Encodage** : UTF-8 correct.
2. **Textes vides** : 7.
3. **Données personnelles** dans les textes : adresses e-mail, numéros de téléphone, noms complets. Elles doivent être pseudonymisées avant tout traitement par un LLM.

## Conclusion de l'audit
Les 5 fichiers sont exploitables après nettoyage. Les problèmes principaux sont les modalités non harmonisées, les valeurs impossibles, les doublons, les dates en formats mélangés, les identifiants incohérents entre tables et les données personnelles dans les messages. Aucune liste d'anomalies n'était fournie : toutes ont été détectées par profilage (comptage des modalités, bornes, doublons, jointures entre tables).