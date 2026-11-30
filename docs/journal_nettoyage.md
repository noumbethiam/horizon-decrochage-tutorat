# Journal de nettoyage

## Table etudiants (5085 lignes avant, 5000 après)

1. **Noms de colonnes** : `id_etudiant ` avait un espace final, `Distance campus (km)` était mal formaté. Espaces retirés, colonne renommée `distance_campus_km`, pour des noms utilisables sans erreur.
2. **genre** : 10 écritures pour 2 valeurs, 407 lignes. Recodage en M / F, pour des groupes cohérents.
3. **boursier** : 12 écritures pour 2 valeurs, 513 lignes. Recodage en Oui / Non. Hypothèse : 0 = Non et 1 = Oui (97 lignes), non confirmée par LISEZMOI.md, retenue car c'est la convention courante.
4. **emploi_parallele** : 205 valeurs manquantes. Conservées vides, car inventer une réponse fausserait les analyses.
5. **filiere** : 22 écritures pour 5 filières, 458 lignes. Recodage. Hypothèse : Com, GC et INFO désignent chacune une seule filière.
6. **mention_bac** : 15 écritures pour 4 mentions, 349 lignes recodées. 154 valeurs manquantes conservées vides.
7. **region_origine** : 28 écritures pour 14 régions, 256 lignes recodées. Hypothèse : Zig = Ziguinchor. 91 valeurs manquantes conservées vides.
8. **age** : 46 valeurs avec le texte « ans », converties en nombres. 14 valeurs impossibles (0, 3, 99, 150, 210) mises à vide, car LISEZMOI.md attend 17 à 35 et on ne devine pas l'âge réel. 86 valeurs vides au total.
9. **note_bac** : 250 virgules décimales converties en points. 18 valeurs aberrantes (-2, 0, 25.5, 112, 135) mises à vide, car la plage attendue est 10 à 20.
10. **distance_campus_km** : 238 valeurs avec virgule ou « km » converties. 25 valeurs impossibles mises à vide (15 négatives ou nulles, 10 valeurs codées 9999). Distances élevées (jusqu'à 546,1 km) conservées : plausibles et sans maximum imposé, à surveiller en modélisation.
11. **id_etudiant** : 25 identifiants mal formatés (minuscules, espaces), corrigés au format HZ + 5 chiffres.
12. **Doublons** : 61 doublons exacts supprimés. 24 étudiants en double qui ne différaient que par la distance : première ligne gardée, car aucune date de saisie ne permet de choisir.

## Table inscriptions (5024 lignes avant, 4990 après)

1. **Structure** : séparateur point-virgule, précisé à la lecture.
2. **statut_final** : 12 écritures pour 3 valeurs, 400 lignes recodées. 41 valeurs manquantes conservées vides : elles ressemblent à des « inscrit » (sans date de fin), à trancher avec activite_hebdo.
3. **Dates** : 4 formats mélangés dans date_debut et date_fin, convertis en vraies dates (jj/mm/aaaa confirmé par des dates comme 27/10/2024).
4. **Dates inversées** : 12 lignes avec une fin avant le début, tous des abandons. Dates échangées, car chaque ligne redevient cohérente.
5. **Fins trop tardives** : 6 dates de fin en 2027, au-delà des 30 semaines. Mises à vide, statut abandon conservé.
6. **Abandons sans date de fin** : 22 lignes, conservées, à traiter avec la règle des 4 semaines.
7. **Doublons** : 20 doublons exacts supprimés.
8. **Inscriptions orphelines** : 14 identifiants absents de etudiants, supprimés : HZ96836, HZ99803, HZ97757, HZ98126, HZ96440, HZ92314, HZ95264, HZ92645, HZ98611, HZ92894, HZ95618, HZ97985, HZ94863, HZ96554.
9. **Étudiants sans inscription** : 10 étudiants conservés dans etudiants (HZ26334, HZ59964, HZ98561, HZ48786, HZ57625, HZ92422, HZ55371, HZ20355, HZ10213, HZ64225), à recroiser avec activite_hebdo.


## Table activite_hebdo (130967 lignes avant, 129837 après)

1. **nb_connexions_lms** : 1298 valeurs manquantes conservées vides. 57 valeurs impossibles mises à vide (45 négatives et 12 comprises entre 3604 et 8636, alors que les valeurs normales vont de 0 à 26), car on ne devine pas le vrai nombre.
2. **devoirs_rendus** : 30 valeurs hors de 0 à 2 (3, 4 et 7), mises à vide.
3. **semaine** : 70 lignes avec une semaine hors de 1 à 30 (-1, 0, 31, 32, 99), supprimées. Sans semaine valide, une ligne ne peut pas être placée dans le temps.
4. **note_moyenne** : virgules décimales remplacées par des points et conversion en nombres. 135 notes hors de 0 à 20 mises à vide. Les cases vides d'origine (semaines sans évaluation) sont normales et conservées.
5. **Doublons exacts** : 890 lignes supprimées.
6. **Semaines répétées** : 170 couples (étudiant, semaine) en double. Dans 167 couples, seul le nombre de connexions diffère, et 3 couples diffèrent aussi par les devoirs ou la note. Première ligne gardée, car rien ne permet de choisir.
7. **Cohérence avec etudiants** : aucun identifiant inconnu, et les 5000 étudiants ont de l'activité (y compris les 10 sans inscription).

## Table tutorat (1291 lignes avant, 1255 après)

1. **Nom de colonne** : `ID Etudiant` renommé `id_etudiant`.
2. **type_tuteur** : 9 écritures pour 2 valeurs (pair, enseignant). Hypothèses : « étudiant » désigne un tuteur pair et « Prof » un enseignant.
3. **Doublons exacts** : 30 lignes supprimées.
4. **Identifiants inconnus** : 6 lignes supprimées car absentes de etudiants (HZ81487, HZ82856, HZ84311, HZ84721, HZ88180, HZ88484).
5. **semaine_debut** : 10 valeurs hors de 1 à 30 (0, 45 et 52) mises à vide. Lignes conservées : l'étudiant a bien été tutoré, seule la date est fausse. À traiter dans base_survie.
6. **nb_seances** : 8 valeurs négatives mises à vide, et 8 valeurs manquantes d'origine conservées.

## Table messages (3200 lignes avant, 3200 après)

1. **Encodage** : UTF-8 correct, aucune correction. Aucun doublon, aucune semaine hors plage, aucun identifiant inconnu.
2. **texte** : 7 valeurs manquantes conservées vides.
3. **Données personnelles** : 33 e-mails remplacés par [EMAIL], 45 numéros de téléphone par [TELEPHONE], et 96 noms complets par [NOM] (45 après « Je suis », 51 après « c'est »). Aucune donnée personnelle ne doit atteindre un assistant IA externe.
4. **Limite connue** : un prénom seul, ou un nom écrit en minuscules, ne serait pas détecté par ces règles.

## Hypothèses et points ouverts

- boursier : 0 et 1 recodés en Non et Oui, sans confirmation du dictionnaire des données.
- inscriptions : 41 statuts vides et 22 abandons sans date de fin, à trancher avec la règle des 4 semaines.
- 10 étudiants sans inscription, conservés.
- Distances jusqu'à 546,1 km conservées : plausibles, sans maximum imposé.

## Tableau avant / après

| Table | Lignes avant | Lignes après | Vides avant | Vides après | Doublons avant | Doublons après |
|---|---|---|---|---|---|---|
| etudiants | 5085 | 5000 | 522 | 567 | 60 | 0 |
| inscriptions | 5024 | 4990 | 3931 | 3909 | 20 | 0 |
| activite_hebdo | 130967 | 129837 | 74872 | 74454 | 870 | 0 |
| tutorat | 1291 | 1255 | 8 | 26 | 30 | 0 |
| messages | 3200 | 3200 | 7 | 7 | 0 | 0 |

Les valeurs manquantes augmentent pour etudiants et tutorat car les valeurs impossibles ont été mises à vide. Elles baissent pour inscriptions et activite_hebdo car les lignes supprimées contenaient elles-mêmes des cases vides. Pour inscriptions, les lignes comptées « avant » sont les 5024 lignes brutes (dont 20 doublons exacts).

## Construction de base_survie.csv (5000 lignes, une par étudiant)

1. **T et E** : abandon déclaré, E = 1 et T = semaine de la date de fin. Transfert, E = 0 (censure). Série de 4 semaines sans connexion ni devoir, E = 1 et T = première semaine de la série. Sinon, E = 0 et T = dernière semaine observée.
2. **Règle des 4 semaines** : elle détecte 402 abandons non déclarés parmi les inscrits, plus 5 parmi les statuts vides et 1 parmi les étudiants sans inscription. Une case vide de connexions n'est pas comptée comme une semaine inactive. Version à 3 semaines : 1445 événements, à 5 semaines : 1435, contre 1440 à 4 semaines.
3. **Censure** : 71,2 % des étudiants. Aucun censuré n'est supprimé.
4. **Sources des dates** : pour les abandons, la date de fin déclarée est conservée (écart de 1 à 2 semaines avec la dernière activité dans 34 cas). Les 28 abandons ou transferts sans date de fin utilisent leur dernière semaine d'activité.
5. **Tutorat** : 1255 étudiants tutorés. 15 ont un tutorat qui commence 2 à 4 semaines après T (colonne tutorat_apres_T). Parmi eux, 9 abandons déclarés commencent le tutorat après leur dernière activité : incohérence entre tables, lignes conservées. Les 6 autres sont restés inscrits mais silencieux.
6. **nb_seances** non incluse dans la base : c'est une variable mesurée après le début du tutorat (risque de biais du temps immortel). À traiter dans le DAG (CA-01).
7. **Format période-personne** (periode_personne.csv, 121934 lignes, soit la somme des T) : une ligne par étudiant et par semaine, de 1 à T. La colonne en_tutorat passe à 1 à partir de la semaine de début du tutorat, pour traiter le biais du temps immortel. Sur les 1255 tutorés, 1230 démarrent pendant l'observation, 15 démarrent après T (jamais marqués en tutorat), et 10 n'ont pas de semaine de début (restent à 0).

### Décisions d'analyse : modèle de Cox (SV-02)

| Table | Description | Lignes concernées | Traitement | Justification |
|---|---|---|---|---|
| base_survie | Étudiants avec au moins une valeur manquante parmi age (84), note_bac (18), distance_campus_km (25), emploi_parallele (200) | 321 étudiants (dont 90 événements) | Exclus du modèle de Cox uniquement ; conservés dans base_survie.csv | Le modèle de Cox ne gère pas les valeurs manquantes. Analyse sur 4679 étudiants (93,6 %) et 1350 événements. Aucune valeur n'a été inventée. |
| base_survie | mention_bac non utilisée dans le Cox | 5000 | Variable retirée du modèle | C'est un découpage de note_bac : la mettre en plus ferait compter deux fois la même information. |
| base_survie | Variables de tutorat non utilisées dans le Cox | 5000 | Variables retirées du modèle | Réservées à l'analyse causale (biais de sélection et du temps immortel). |
| base_survie | distance_campus_km très asymétrique (jusqu'à 546 km) | 4679 | Transformée en logarithme (log_distance) | Évite que quelques très grandes distances dominent le modèle. |
| base_survie | Hypothèse de proportionnalité violée pour la cohorte (test de Schoenfeld, p = 0,039) | 4679 | Modèle stratifié par cohorte | Correction exigée par le cahier ; les autres HR sont inchangés et le nouveau test ne montre aucune violation. |
| base_survie | Temps mesuré en semaines entières : beaucoup d'ex aequo | 4679 | Méthode d'Efron (par défaut dans lifelines) | Méthode standard pour gérer les temps égaux ; limite à citer dans le rapport. |

## Décisions d'analyse : DAG et temps immortel (CA-01)

1. **Variables d'ajustement** : d'après le DAG, les caractéristiques de départ et les difficultés précoces (absences, notes, connexions) sont des facteurs de confusion. nb_seances est exclue, car elle est mesurée après le début du tutorat.
2. **Choix du landmark** : semaine 8, car 68,4 % des tutorats ont commencé à cette date (851 sur 1245) et 99,5 % avant la semaine 12.
3. **Population du landmark** : étudiants encore à risque après la semaine 8 (T > 8), soit 4320. Les 8 tutorés sans semaine de début encore à risque sont retirés, car on ne peut pas les classer : il reste 4312 étudiants. Table enregistrée dans data/processed/base_landmark8.csv.
4. **Groupe tutoré du landmark** : tutorat commencé au plus tard en semaine 8, soit 773 étudiants. Les 389 tutorés après la semaine 8 sont comptés comme non tutorés : limite, testée avec un landmark à la semaine 12 (CA-05).
5. **Covariable dépendante du temps** : en_tutorat vaut 0 avant la semaine de début du tutorat et 1 ensuite (format début-fin construit à partir de periode_personne.csv). Les 10 tutorés sans semaine de début restent à 0.
6. **Résultat de contrôle** : HR naïf 0,67, contre 1,00 (dépendant du temps) et 0,97 (landmark). L'analyse naïve est biaisée par le temps immortel et ne doit pas être utilisée.

## Décisions d'analyse : ML de survie et comparaison (SV-03, SV-04)

1. **Données** : mêmes 4679 étudiants et mêmes 10 variables que le modèle de Cox. La cohorte n'est pas une variable du modèle : elle sert à séparer l'entraînement (2024 : 2337 étudiants, 674 événements) et le test (2025 : 2342 étudiants, 676 événements).
2. **Réglage de la forêt** : min_samples_leaf choisi parmi 15, 30, 60 et 100 avec le score out-of-bag calculé sur 2024 uniquement. La cohorte 2025 n'a servi qu'au test final. Les 4 réglages donnent le même score OOB (0,625) ; 60 est retenu. Graine fixée (random_state = 42).
3. **Comparaison équitable** : le modèle de Cox a été réentraîné sur 2024 seulement, et les deux modèles sont évalués sur 2025 avec les mêmes fonctions.
4. **Brier score** : calculé des semaines 2 à 29. La semaine 30 est exclue, car c'est la fin du suivi : la méthode exige des temps strictement inférieurs au dernier temps observé.
5. **Calibration** : 10 groupes de même taille selon le risque prédit à 20 semaines ; le risque observé de chaque groupe est estimé par Kaplan-Meier, pour tenir compte des censurés.
6. **Modèle retenu pour le repérage** : Cox. Il est aussi performant que la forêt (C-index 0,637 contre 0,635), mieux calibré et plus simple à expliquer.

## Décisions d'analyse : effet causal du tutorat (CA-02, CA-03, CA-04)

1. **Difficultés précoces** : connexions (moyenne), devoirs rendus (total) et absences (total) des semaines 1 et 2, choisies car aucun tutorat ne commence avant la semaine 3. Elles sont donc mesurées avant le traitement. Les notes hebdomadaires ne sont pas utilisées, car elles sont souvent vides (semaines sans évaluation).
2. **Valeurs manquantes** : 279 étudiants du landmark retirés (4312 → 4033), avant la création des indicateurs 0/1, pour ne pas transformer un emploi manquant en « pas d'emploi ».
3. **Score de propension** : régression logistique sans pénalisation (scikit-learn, C = infini) sur 14 variables. AUC de 0,677.
4. **Support commun** : scores compris entre 0,037 et 0,616 ; 41 étudiants hors support retirés (4033 → 3992).
5. **Poids** : IPTW stabilisés (p ÷ score pour les tutorés, (1 − p) ÷ (1 − score) pour les autres). Moyenne 1,00, maximum 4,83 : aucune troncature nécessaire.
6. **Équilibre** : toutes les différences standardisées sont sous 0,1 après pondération (maximum 0,054).
7. **Intervalles de confiance** : bootstrap à 200 répétitions, avec le score de propension réestimé à chaque fois (graine 42), car les IC habituels de lifelines sont biaisés avec des poids non entiers.
8. **Horizon du RMST** : 22 semaines après le landmark (de la semaine 8 à la semaine 30).

## Décisions d'analyse : sensibilité (CA-05)

1. **Une seule fonction** refait toute la chaîne (landmark, score de propension, support commun, IPTW, Cox pondéré). Contrôle : elle redonne exactement le HR principal (0,752).
2. **Variantes testées** : landmark à la semaine 12, règles des 3 et 5 semaines (colonnes T_k3/E_k3 et T_k5/E_k5), poids tronqués aux 1er et 99e percentiles, ajustement sur les 14 variables dans le Cox pondéré (doublement robuste).
3. **Intervalles de confiance** des variantes : méthode robuste (sandwich) de lifelines, plus rapide que le bootstrap ; l'IC de référence reste celui du bootstrap (CA-04).
4. **E-value** : formule de VanderWeele et Ding pour un HR avec un événement fréquent (plus de 15 %), en convertissant d'abord le HR en risque relatif. Valeur de 1,73 pour l'estimation, et de 1,33 pour la borne de l'IC la plus proche de 1.

## Décisions d'analyse : équité (SV-05)

1. **Règle d'alerte** : les 25 % d'étudiants de la cohorte 2025 les plus à risque de décrocher avant la semaine 20, selon le Cox entraîné sur 2024 (seuil : 30,7 %). C'est un choix de capacité de suivi, à discuter avec la direction.
2. **Issue réelle à 20 semaines** : décroché au plus tard en semaine 20 (1), encore suivi après la semaine 20 (0). Les 41 étudiants censurés avant la semaine 20 (issue inconnue) sont exclus du calcul des faux positifs et de la sensibilité.
3. **Effet du tutorat par sous-groupe** : même chaîne que CA-04 (landmark 8, score de propension, support commun, IPTW), refaite séparément chez les boursiers et les non-boursiers, sans la variable boursier dans le score (elle est constante dans chaque groupe).
4. **Comparaison des deux HR** : test z sur le logarithme des HR, avec les erreurs types déduites des IC 95 % (p = 0,33).

## Décisions d'analyse : fiches d'alerte LLM (LL-01, LL-02)

1. **Étudiants alertés** : les 25 % les plus à risque de la cohorte 2025 selon le Cox entraîné sur 2024 (586 étudiants, risque à 20 semaines d'au moins 31 %).
2. **Facteurs affichés** : contribution de chaque variable au risque de l'étudiant (coefficient du Cox × écart à la moyenne de 2024) ; les 3 plus fortes qui augmentent le risque. À partir de la version 2, seules 5 variables utiles au conseiller sont gardées (emploi, note du bac, distance, âge, bourse) : le genre et la filière sont exclus, pour ne pas présenter une caractéristique personnelle comme un problème.
3. **Messages** : les 3 derniers messages de l'étudiant, déjà pseudonymisés (DA-05). Le LLM est local (Ollama, qwen2.5:3b) : aucune donnée ne quitte l'ordinateur.
4. **Version finale (v3)** : chiffres, facteurs, tutorat et suggestion écrits par des règles fixes ; le LLM ne résume que les messages, et il n'est pas appelé s'il n'y a pas de message.
5. **Contrôle automatique** : aucun chiffre, aucune étiquette entre crochets, aucun message ni consigne recopiés dans le résumé.