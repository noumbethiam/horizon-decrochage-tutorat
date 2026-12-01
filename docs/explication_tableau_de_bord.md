# Le tableau de bord Horizon (DB-01), expliqué simplement

Ce document explique **chaque fichier**, **chaque fonction** de `src/horizon.py` et
**chaque page** de `app/app.py`. Il est écrit pour pouvoir tout redire en soutenance.

---

## 1. L'idée générale en une phrase

Le tableau de bord **ne fait aucune nouvelle analyse** : il **refait les calculs déjà validés**
dans les notebooks (modèle de Cox principal du notebook 03 pour les cartes « Qui ? », modèle de
Cox de prédiction du notebook 04 pour les risques et les alertes, fiches v3 du notebook 06) et **relit les
résultats** de l'analyse causale (notebook 05), puis les affiche de façon claire pour un
conseiller pédagogique.

On a séparé le travail en deux fichiers :

| Fichier | Rôle | Image pour l'oral |
|---|---|---|
| `src/horizon.py` | les **calculs** (aucun affichage) | la cuisine |
| `app/app.py` | l'**affichage** (aucun calcul statistique) | la salle du restaurant |

Pourquoi séparer ? Parce qu'on peut tester les calculs sans lancer l'application, et que
l'application reste lisible.

---

## 2. Les fichiers créés

| Fichier | Contenu |
|---|---|
| `src/horizon.py` | toutes les fonctions de calcul, documentées |
| `app/app.py` | l'application Streamlit (4 pages) |
| `.streamlit/config.toml` | les couleurs de base du thème (fond crème, violet) lues par Streamlit |
| `requirements.txt` | la liste des bibliothèques Python et leurs versions |
| `README.md` | comment installer et lancer le projet |
| `docs/explication_tableau_de_bord.md` | ce document |

**Lancement**, depuis la racine du projet : `streamlit run app/app.py`
(il faut lancer depuis la racine pour que `.streamlit/config.toml` soit lu).

**Règles respectées**
- On n'ouvre jamais `data/raw/` : l'application lit seulement `data/processed/` et `docs/figures/`.
- **Aucun résultat écrit en dur** : tous les chiffres affichés (effectifs, risques, seuil, HR,
  E-value…) sont calculés ou lus dans les fichiers. Les seuls nombres écrits dans le code sont des
  **règles** choisies par l'équipe (semaine 20, 25 % les plus à risque, 45 % pour « Élevé »,
  semaines sensibles 4-7 et 15-16, landmark semaine 8). Ils sont rassemblés et nommés en haut de
  `src/horizon.py`, pour qu'on les voie et qu'on puisse les changer à un seul endroit.

**Vérification faite** : un script de contrôle a retrouvé exactement les chiffres des notebooks :
2342 étudiants en cohorte 2025, seuil d'alerte 0,307, 586 étudiants alertés, risque de 47 %
pour HZ85417 (notebooks 04 et 06) ; et pour le Cox principal du notebook 03 : 4679 étudiants,
emploi HR 1,77, boursier 0,77, note du bac 0,84, log(distance) 1,181.

---

## 3. `src/horizon.py`, fonction par fonction

### 3.0 Le début du fichier : les réglages

- `RACINE`, `DOSSIER_DONNEES`, `DOSSIER_FIGURES` : les chemins des dossiers. On les calcule à
  partir de l'emplacement du fichier (`Path(__file__)`), donc l'application marche quel que soit
  l'ordinateur.
- `COHORTE_ENTRAINEMENT = "2024"`, `COHORTE_ALERTE = "2025"` : on apprend sur 2024, on prédit 2025.
- `SEMAINE_HORIZON = 20` : on calcule le risque de décrocher **avant la semaine 20**.
- `QUANTILE_ALERTE = 0.75` : on alerte les 25 % les plus à risque.
- `SEUIL_RISQUE_ELEVE = 0.45` : « Élevé » si le risque est d'au moins 45 %, sinon « Modéré ».
- `PERIODES_SENSIBLES` : les semaines surlignées sur les courbes.
- `MODELE_LLM = "qwen2.5:3b"`, `OPTIONS_LLM` (température 0, graine 42) : même réglage que dans
  le notebook 06, pour que le résumé soit stable.
- `CONSIGNES_V3` : la consigne du LLM, **copiée mot pour mot** du notebook 06.
- `VARIABLES_FICHE` : les 5 variables qui peuvent devenir des « points d'attention » (emploi,
  note du bac, distance, âge, bourse). On ne cite **ni le genre ni la filière** sur une fiche,
  car ce n'est pas utile au conseiller et cela pourrait stigmatiser.

### 3.1 Charger et préparer les données

**`charger_donnees()`** : lit les 3 fichiers CSV utiles (`base_survie.csv`, `messages.csv`,
`base_landmark8_iptw.csv`) et les renvoie dans un dictionnaire.

**`preparer_variables(base)`** : prépare les variables **exactement comme le notebook 04**.
1. Elle retire les lignes où une information du modèle manque (`dropna`).
2. Elle transforme le texte en 0/1 : `homme` (genre = M), `boursier_oui`, `emploi_oui`.
3. Elle calcule `log_distance` = logarithme de la distance. Le log « écrase » les très grandes
   distances : passer de 5 à 10 km compte autant que passer de 50 à 100 km.
4. Elle crée un indicateur par filière (`get_dummies`) et retire Communication, qui sert de
   **référence** : les effets des autres filières se lisent « par rapport à Communication ».

### 3.2 Le modèle de Cox et les risques

L'application utilise **deux modèles de Cox**, chacun pour un usage précis :

| Modèle | Données | Sert à |
|---|---|---|
| `cox_global` (notebook 03) | les deux cohortes, 4679 étudiants, stratifié par cohorte | les 4 cartes « Qui ? » (décrire les facteurs) |
| `cox` (notebooks 04 et 06) | cohorte 2024 seulement | les risques individuels, les alertes et les fiches de 2025 |

Pourquoi deux ? Pour **décrire** qui décroche, on veut l'estimation la plus précise, donc on
utilise toutes les données (c'est le modèle principal du rapport). Pour **prédire** 2025, le
modèle ne doit pas avoir vu 2025 : on l'entraîne sur 2024 seulement.

**`entrainer_cox(df, variables)`** : entraîne un modèle de Cox (bibliothèque *lifelines*) sur la
cohorte 2024. Elle renvoie aussi les **moyennes de 2024**, qui servent de point de comparaison
pour les fiches.

**`entrainer_cox_global(df, variables)`** : refait le modèle de Cox principal du notebook 03 :
les deux cohortes (4679 étudiants aux données complètes, après le `dropna`) et
`strata=["cohorte_2025"]`. La stratification donne à chaque cohorte son propre risque de base
(elles n'ont pas exactement le même calendrier de décrochage), tandis que les effets des
variables (emploi, bourse…) sont communs aux deux cohortes.

**`calculer_risques(cox, df, variables)`** : pour chaque étudiant de 2025 :
- le modèle donne sa courbe de survie (probabilité d'être encore inscrit à chaque semaine) ;
- `risque20 = 1 - survie(20)` : la probabilité estimée d'avoir décroché avant la semaine 20 ;
- `seuil` = le quantile 0,75 des risques. Les étudiants au-dessus sont « alertés » (25 %) ;
- `niveau` = « Élevé » si risque ≥ 45 %, sinon « Modéré ».

**`effets_cox(cox)`** : prépare les 4 chiffres des cartes « Qui ? » à partir de `cox_global`.
Le Cox donne des coefficients ; on les transforme en **rapports de risque** (HR = exp(coefficient)),
exactement comme dans le tableau du notebook 03 :
- emploi : **1,77**, soit un risque instantané 1,77 fois plus élevé chez ceux qui travaillent,
  à autres caractéristiques égales ;
- bourse : **0,77**, soit un risque environ 23 % plus faible chez les boursiers ;
- note du bac : **0,84 par point** : chaque point de plus au bac multiplie le risque par 0,84 ;
- distance : **1,181 par unité de log(distance)**. Une unité de log est difficile à imaginer,
  donc on traduit : doubler la distance ajoute ln(2) ≈ 0,693 au log, d'où un risque multiplié par
  `1,181 ** 0,693 = 2 ** coefficient ≈ 1,12`, soit **environ +12 % quand la distance double**
  (valeur `hr_double`).

**`courbe_survie_etudiant(cox, ligne, variables)`** : la courbe de survie prédite pour un seul
étudiant (utilisée sur sa fiche).

**`courbe_survie_moyenne(cox, table, variables)`** : la moyenne des courbes prédites pour toute
la cohorte 2025, pour comparer l'étudiant à « un étudiant moyen ».

### 3.3 La fiche d'alerte (version v3)

Principe de la v3 (décidé en LL-02) : **les chiffres et les facteurs viennent de règles fixes**,
le LLM ne fait **que** résumer les messages. Ainsi, le LLM ne peut pas inventer de chiffre.

**`contributions(ligne, cox, moyennes)`** : pour chaque variable de la fiche,
`contribution = coefficient × (valeur de l'étudiant − moyenne 2024)`.
Positive = cette caractéristique **augmente** son risque par rapport à un étudiant moyen.

**`facteurs_principaux(...)`** : trie les contributions et garde les 3 plus grandes **positives**.

**`phrase_facteur(variable, ligne, moyennes)`** : transforme une variable en phrase lisible avec
les vraies valeurs (« habite à 107 km du campus », « note au bac de 12,0/20 (moyenne : 12,7) »).

**`est_tutore(ligne)`**, **`texte_tutorat(ligne)`** : disent si l'étudiant est tutoré et depuis
quelle semaine.

**`suggestion(ligne)`** : règle fixe. Tutoré → « entretien de suivi » ; non tutoré →
« entretien + présentation du tutorat ».

**`derniers_messages(messages, id_etudiant)`** : les 3 derniers messages non vides de l'étudiant.

**`resumer_messages(textes)`** : envoie les messages au LLM local (Ollama, qwen2.5:3b) avec la
consigne v3, et renvoie une phrase.
- Pas de message → « Aucun message récent. » (on n'appelle même pas le LLM).
- Ollama éteint, absent ou en erreur → le `try / except` attrape l'erreur et renvoie
  « Résumé indisponible » : **l'application ne plante pas**.
- Le LLM ne reçoit **que le texte des messages**, déjà pseudonymisés.

**`construire_fiche(...)`** : rassemble tout (identifiant, risque en %, seuil, niveau, facteurs,
tutorat, suggestion, messages) dans un dictionnaire, prêt à afficher.

**`facteur_principal(...)`** : le nom court du facteur n° 1 (pour la liste de la page 2).

### 3.4 Décrire la survie (Kaplan-Meier)

**`kaplan_meier(table, ...)`** : la courbe de Kaplan-Meier, c'est-à-dire la part d'étudiants
encore inscrits au fil des semaines. Elle accepte des **poids** (pour l'IPTW).

**`risque_par_semaine(table)`** : pour chaque semaine, nombre de décrochages ÷ nombre
d'étudiants encore présents (le « risque instantané »).

**`part_dans_periodes(table)`** : compte les décrochages (E = 1) dont la semaine `T` tombe dans les
périodes sensibles (bornes comprises), ainsi que le nombre total de décrochages. Elle sert à la
phrase d'ouverture (voir la page 1 plus bas).

**`semaine_pic_risque(table)`** : la semaine où ce risque est le plus grand (avec toutes les
filières, c'est la semaine 16).

**`part_decrochage_par_filiere(table)`** : part d'étudiants avec E = 1 dans chaque filière.

**`km_ponderees(landmark)`** : deux courbes de Kaplan-Meier (tutorés / non tutorés) pondérées par
les poids IPTW `w`, comme dans le notebook 05. lifelines affiche un avertissement quand les poids
ne sont pas entiers. C'est normal avec l'IPTW et on n'utilise pas la variance de ces courbes,
donc on masque cet avertissement.

### 3.5 Les résultats de l'analyse causale

**`e_value(hr)`** : l'E-value (VanderWeele et Ding), même formule que le notebook 05. Elle répond
à la question : « Quelle force devrait avoir un facteur caché pour annuler l'effet observé ? »
On convertit d'abord le HR en risque relatif approché (formule pour un événement fréquent), puis
`E = RR + racine(RR × (RR − 1))`. Avec HR = 0,7522, on retrouve **1,73**. Ce chiffre est donc
**recalculé**, pas recopié.

**`lire_resultats_tutorat()`** : lit les fichiers de `docs/figures/` :
- `ca04_effet_tutorat.csv` : HR pondéré et différence de RMST, avec leurs intervalles ;
- `ca01_temps_immortel.csv` : HR naïf (0,67) et HR après correction du temps immortel par le
  landmark (0,97) ;
- `ca05_sensibilite.csv` : le tableau des analyses de sensibilité.

Elle fabrique aussi le petit tableau des **3 étapes** (naïve → temps immortel corrigé → IPTW).

### 3.6 Tout préparer d'un coup

**`preparer_tout()`** : enchaîne tout (charger → préparer → entraîner → calculer les risques →
facteur principal → trier) et renvoie un seul dictionnaire. C'est la seule fonction de calcul que
l'application appelle au démarrage.

---

## 4. `app/app.py`, partie par partie

### 4.1 Le début : configuration, couleurs, style

- `sys.path.insert(...)` puis `import horizon as hz` : on dit à Python où trouver `src/horizon.py`.
- `st.set_page_config(...)` : titre de l'onglet, page large, pas de barre latérale.
- Les constantes de couleur (`CREME`, `VIOLET`, `ORANGE`, `VERT`, `LAVANDE`…) : le thème « horizon ».
  **Orangé = risque**, **vert = tutorat / ce qui protège**, **lavande = non tutorés**.
- `CSS` : du style (polices Sora et Inter, cartes arrondies, couleurs). Streamlit permet d'ajouter
  du CSS avec `st.markdown(..., unsafe_allow_html=True)`.
  **Même mise en page sur les 4 pages** : au départ, les blocs HTML écrits à la main (cartes de
  chiffres, cartes « Qui ? », encadrés) prenaient la police par défaut de Streamlit, plus étroite,
  en 13-14 px, alors que les pages 2 et 3 utilisent surtout des composants Streamlit en 16 px. Les
  pages 1 et 4 paraissaient donc beaucoup plus petites. Le CSS impose maintenant **une seule
  police (Inter)** à tout le texte de l'application (sauf les icônes de Streamlit), une taille de
  base de **16 px**, et 0,9 rem pour les détails et les légendes, sur toutes les pages. Les cartes
  d'une même rangée ont une hauteur minimale commune, et les graphiques ont des hauteurs
  harmonisées (360 px en pleine largeur, 320 px en demi-largeur, texte en 14 px).
- `LOGO` : le logo en SVG, au-dessus de « Institut supérieur » : une **toque de diplômé posée sur
  un soleil levant** avec six rayons, et un **arc qui évoque l'horizon**. Deux couleurs seulement :
  crème `#FBF3E4` et or `#FFD889`. Le soleil est « coupé » par l'arc grâce à un `clipPath`.
- `ENTETE` : l'en-tête en HTML : un **dégradé de coucher de soleil** en fond, un **soleil**
  (cercles en SVG) et deux **collines vertes** (formes SVG), avec le logo, « Institut supérieur »
  et « HORIZON ».

### 4.2 Les calculs mis en cache

Sans cache, Streamlit **relance tout le script à chaque clic**, donc il réentraînerait le Cox à
chaque fois. Les décorateurs évitent cela :
- `@st.cache_resource` sur `modele()` : le Cox et les risques ne sont calculés **qu'une fois**,
  puis partagés ;
- `@st.cache_data` sur `resultats_tutorat()`, `courbes_ponderees()`, `courbe_moyenne()` : les
  résultats sont gardés en mémoire.
  (Le `_` devant un argument, comme `_landmark`, dit à Streamlit de ne pas essayer de
  « hacher » cet objet.)
- Le résumé de l'IA est gardé dans `st.session_state["resumes"]` : il n'est demandé qu'une fois
  par étudiant, sauf si on clique sur « Régénérer le résumé ».

### 4.3 Les petites fonctions d'affichage

- `fr(x, d)` et `pct(x)` : écrivent les nombres à la française (virgule décimale, « 28,8 % »).
- `texte_periodes()` : « 4 à 7 et 15 à 16 », construit à partir des réglages.
- `mise_en_forme(fig)` : le même style pour tous les graphiques Plotly (fond transparent, police,
  grille discrète, virgule décimale).
- `surligner_periodes(fig)` : ajoute les bandes orangées des semaines sensibles.
- `chiffre_cle(...)` : une carte avec un grand chiffre et sa légende.
- `titre_section(...)` : les titres « 01 · Quand ? », etc.
- `aller_a(page, id)` : change de page en modifiant `st.session_state.page`. Utilisée par le menu,
  par les boutons de la page 1 et par le bouton « Ouvrir la fiche ».
- `bandeau_bas()` : le bandeau « Outil d'aide à la décision, pas un verdict sur un étudiant ·
  identifiants pseudonymisés ».

### 4.4 Le programme principal : `main()`

1. Il affiche le CSS et l'en-tête.
2. Il affiche le **menu** : 4 boutons, et celui de la page active est en violet (`type="primary"`).
3. Il récupère le modèle (depuis le cache).
4. Il affiche la page choisie, puis le bandeau du bas.

---

## 5. Les 4 pages

### Page 1 : Vue d'ensemble (`page_vue_ensemble`)

- **Sélecteur « Filière »** (Toutes par défaut) : il filtre toute la page (phrase, chiffres,
  courbe).
- **Phrase d'ouverture** : nombre d'étudiants suivis, nombre de décrochages, et part des
  décrochages constatés pendant les semaines sensibles, le tout calculé.

  **Comment est calculé le « 41 % »** (toutes filières) :
  1. On prend les 5000 étudiants de `base_survie.csv` (les deux cohortes) et on garde ceux qui ont
     décroché (E = 1) : **1440** décrochages.
  2. Pour chacun, `T` est la semaine du décrochage. On compte ceux dont `T` est entre 4 et 7
     (94 + 106 + 110 + 81 = **391**) ou entre 15 et 16 (77 + 123 = **200**), bornes comprises,
     soit **591** décrochages.
  3. 591 / 1440 = 0,4104, soit **41 %**.

  Pour l'interpréter : ces 6 semaines ne font que 20 % des 30 semaines suivies, mais elles
  rassemblent 41 % des décrochages, environ deux fois plus que si les décrochages étaient répartis
  uniformément. Attention : les semaines 4-7 et 15-16 sont une règle choisie par l'équipe après
  avoir regardé la courbe ; ce chiffre est donc descriptif, ce n'est pas un test. Avec un filtre de
  filière, le même calcul est fait sur les étudiants de cette filière seulement.
- **4 chiffres clés** : étudiants suivis ; décrochages et pourcentage ; étudiants alertés de la
  cohorte 2025 (avec le seuil) ; semaine du pic de risque.
- **01 · Quand ?** : courbe de Kaplan-Meier, avec les semaines 4-7 et 15-16 surlignées. On voit
  que la courbe descend surtout pendant ces périodes.
- **02 · Qui ?** : 4 cartes avec le rapport de risque du **Cox principal du notebook 03** (deux
  cohortes, 4679 étudiants, stratifié par cohorte) : emploi **× 1,77** ; distance **× 1,181** par
  unité de log, soit environ **+12 % quand la distance double** ; note du bac **× 0,84** pour
  chaque point de plus ; bourse **× 0,77**. ▲ orangé = associé à plus de risque, ▼ vert = associé
  à moins de risque. Ces cartes ne changent pas avec le filtre « Filière » (le modèle porte sur
  toutes les filières). Le texte sous les cartes rappelle que les risques individuels et les
  alertes viennent d'un autre Cox, entraîné sur 2024 seulement. On met une flèche
  **et** un mot, pas seulement une couleur, pour les personnes daltoniennes. En dessous, un
  graphique en barres montre la part qui décroche par filière (la filière choisie est en violet
  foncé).
- **03 · Que faire ?** : deux boutons qui mènent aux pages « Étudiants à risque » et « Effet du
  tutorat ».

### Page 2 : Étudiants à risque (`page_etudiants_risque`)

- Un bandeau rappelle la règle : les 586 alertés = les 25 % les plus à risque de 2025.
- **4 filtres** : filière, tutorat, boursier, niveau de risque (Élevé ≥ 45 %, Modéré sinon).
- **Liste triée** du plus au moins à risque : identifiant, barre de risque avec le %, niveau,
  principal facteur, tutorat (« Oui (S8) » = depuis la semaine 8), filière.
- On **clique sur une ligne**, puis sur « Ouvrir la fiche de … » pour aller à la page 3.

### Page 3 : Fiche étudiant (`page_fiche`)

- **Recherche par identifiant** (liste déroulante où l'on peut taper, cohorte 2025).
- Une étiquette « ▲ Alerté » ou « Non alerté ».
- **Jauge en arc** (`jauge()`, un `go.Indicator` de Plotly) : le risque en %, avec un **trait noir
  au seuil d'alerte**.
- **Sa courbe de survie** (orangé) comparée à la **moyenne de la cohorte** (lavande en pointillés),
  avec la semaine 20 marquée.
- **Points d'attention** : les 3 facteurs qui augmentent le plus son risque, puis le **tutorat** et
  la **suggestion** (règles fixes).
- **Messages récents**, avec l'étiquette **« Résumé par l'IA »** et le bouton **« Régénérer le
  résumé »**, affiché **seulement si l'étudiant a au moins un message** (sinon il n'y a rien à
  résumer, et la carte indique « Aucun message récent. »). Les messages d'origine (pseudonymisés) sont dans un volet « Voir les messages ».
  La température est à 0 : régénérer redonne normalement la même phrase. Le bouton sert surtout
  à **réessayer** si Ollama n'était pas lancé.
- Mention : **« Les chiffres viennent du modèle statistique, pas de l'IA. »**

### Page 4 : Effet du tutorat (`page_tutorat`)

- **La phrase-réponse en grand** : « Être tutoré avant la semaine 8 est associé à un risque de
  décrochage environ 25 % plus faible » (25 % = 1 − 0,75), avec le HR pondéré et son intervalle,
  lus dans `ca04_effet_tutorat.csv`.
- **3 chiffres** : HR pondéré (0,75) ; différence de RMST (+0,77 semaine en moyenne avant
  décrochage pour les tutorés) ; E-value (1,73, recalculée).
- **Graphique des 3 étapes** :
  1. *Analyse naïve* (0,67) : trop optimiste à cause du **temps immortel** (pour être tutoré à la
     semaine 10, il faut être encore inscrit à la semaine 10 : les tutorés sont « avantagés »
     d'office) ;
  2. *Temps immortel corrigé* par le landmark de la semaine 8 (0,97) : plus d'effet visible, car
     les tutorés avaient au départ des profils plus fragiles ;
  3. *IPTW* (0,75) : on corrige aussi ces différences de profil en pondérant.
- **Courbes de Kaplan-Meier pondérées** : tutorés (vert) contre non tutorés (lavande). L'axe
  des semaines va **de 8 (le landmark) à 30** (réglage `SEMAINE_MAX_TUTORAT` dans `app.py`) :
  la comparaison commence au landmark, et on s'arrête à 30, la dernière semaine de la courbe
  de Kaplan-Meier de la page 1. La légende en haut du graphique nomme les deux courbes.
- **Tableau de sensibilité** (`ca05_sensibilite.csv`) : le HR reste entre 0,68 et 0,78 quels que
  soient les choix, et l'intervalle de confiance reste sous 1.
- **Encadré « Hypothèses et limites »** : pas d'expérience contrôlée ; E-value ; population du
  landmark ; hypothèses du Cox ; vocabulaire prudent (« associé à », pas « cause »).

---

## 6. Questions probables en soutenance

- **« Pourquoi un Cox et pas la forêt aléatoire ? »** Le Cox a été retenu en SV-04 : sur la cohorte
  2025, il fait aussi bien que la forêt, et même un peu mieux (voir `docs/figures/sv04_comparaison.csv` :
  C-index et score de Brier). En plus, ses coefficients sont interprétables, ce qui permet
  d'expliquer les facteurs d'une fiche.
- **« L'IA décide-t-elle quelque chose ? »** Non. Le risque, le seuil, les facteurs et la
  suggestion viennent du modèle statistique et de règles fixes. Le LLM ne fait que résumer des
  messages, et l'application fonctionne sans lui.
- **« Pourquoi le seuil vaut 0,307 ? »** Ce n'est pas un choix à la main : c'est le quantile 0,75
  des risques prédits de 2025, donc la limite des 25 % les plus à risque.
- **« Les données sont-elles protégées ? »** L'application n'utilise que des identifiants
  pseudonymisés et des messages où noms, e-mails et téléphones sont remplacés par [NOM],
  [EMAIL], [TELEPHONE]. Le LLM tourne en local (rien n'est envoyé sur Internet).
- **« Pourquoi l'application est-elle rapide ? »** Grâce au cache : le Cox est entraîné une seule
  fois au démarrage.
