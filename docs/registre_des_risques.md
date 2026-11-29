# Registre des risques

## R1 : Nettoyage trop long, analyses commencées en retard
- **Probabilité** : élevée
- **Impact** : fort
- **Mesure** : traiter d'abord les anomalies qui faussent T, E et le tutorat
- **Statut** : clos (nettoyage terminé le 23/11, analyses de survie et causales lancées)

## R2 : Désorganisation des nombreux fichiers et dossiers
- **Description** : fichiers mal rangés, noms incohérents, versions qui se mélangent
- **Probabilité** : moyenne
- **Impact** : moyen
- **Mesure** : respecter la structure imposée (data, src, notebooks, tests, docs), numéroter les notebooks, ranger chaque fichier dès sa création, faire des commits réguliers
- **Statut** : en cours de traitement (notebooks 00, 03, 04 et 05 créés le 29/11 ; script de nettoyage dans src/ prévu en DO-01)

## R3 : Limite d'utilisation de l'assistant IA atteinte en cours de séance
- **Description** : l'assistant n'est plus disponible pendant quelques heures, le travail s'arrête
- **Probabilité** : moyenne
- **Impact** : moyen
- **Mesure** : mettre à jour le document de reprise après chaque séance, pour pouvoir reprendre sans rien perdre
- **Statut** : ouvert

## R4 : Bibliothèque incompatible avec Python 3.14
- **Description** : Python 3.14 est très récent, certaines bibliothèques peuvent refuser de s'installer
- **Probabilité** : moyenne
- **Impact** : fort
- **Mesure** : tester l'installation au début de chaque tâche ; solution de secours prévue (xgboost à la place de scikit-survival)
- **Statut** : ouvert (scikit-survival 0.28.0 installé sans problème le 29/11 ; streamlit et statsmodels restent à tester)

## R5 : Traçabilité incomplète entre Trello et GitHub
- **Description** : carte terminée sans description, sans dates ou sans lien de commit
- **Probabilité** : moyenne
- **Impact** : moyen (la gestion de projet compte pour 3 points)
- **Mesure** : à la fin de chaque tâche, faire le commit avec l'ID, puis remplir la carte ; retrouver les dates manquantes dans l'historique Trello
- **Statut** : ouvert (carte DA-01 corrigée le 29/11 ; les autres cartes « Terminé » sont à vérifier)