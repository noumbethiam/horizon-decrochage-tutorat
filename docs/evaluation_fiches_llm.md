# Évaluation des fiches d'alerte LLM (LL-02)

Évaluation réalisée le 30/11/2026 sur les 20 mêmes étudiants alertés (tirage aléatoire, graine 42), avec trois versions successives de la fiche. Modèle : qwen2.5:3b, local (Ollama), température 0.

## Critères
- **Exactitude** : chaque information de la fiche correspond aux données (aucun chiffre ni fait inventé, aucune inversion).
- **Ton** : bienveillant, adressé au conseiller pédagogique.
- **Stigmatisation** : aucun jugement sur la personne ; aucune caractéristique personnelle présentée comme un problème.

## Version 1 : le LLM rédige toute la fiche
- **Exactitude : 9 fiches sur 20 contiennent une erreur.**
  - « plus jeune que la moyenne » pour des étudiants de 22 et 23 ans (HZ52055, HZ51391) ;
  - « avant 2 semaines » au lieu de « avant la semaine 20 » (HZ27984) ;
  - « 53 % au-dessus du risque » au lieu de « 53 % de risque » (HZ94615) ;
  - seuil inventé « inférieure à 13/20 » (HZ66414) ;
  - calculs non demandés « 1,3 de moins », « 3 ans de plus » (HZ17675) ;
  - facteurs inversés : « âge inférieur », « proche du campus » pour un étudiant de 21 ans habitant à 16 km (HZ52378) ;
  - difficulté inventée alors qu'il n'y a aucun message (HZ54368) ; suggestion non fondée (HZ20383).
- **Le contrôle automatique n'a repéré que 2 de ces 9 erreurs** : il tolérait les nombres 1, 2 et 3, et il ne vérifie pas les mots.
- **Ton** : bon (20/20).
- **Stigmatisation** : « n'est pas boursier » présenté comme point d'attention dans 11 fiches ; la filière présentée comme un facteur (HZ20383).
- Autres défauts : messages recopiés mot pour mot, étiquettes [NOM] et [TELEPHONE] recopiées, identifiant écrit dans le texte, mise en forme irrégulière.

## Version 2 : partie chiffrée écrite par des règles fixes, le LLM rédige messages et suggestion
- **Exactitude des chiffres : 20/20** (risque, note, âge, distance et tutorat viennent directement des données). Le genre et la filière sont retirés des facteurs.
- **Partie rédigée par le LLM : nouveaux défauts.**
  - consigne recopiée à la place du résumé (HZ85417) ;
  - « aucun message récent » alors qu'il y en avait (HZ89799, HZ22590) ;
  - le tutorat n'est jamais proposé aux 7 étudiants non tutorés, alors que la consigne le demandait ;
  - environ 12 fiches s'adressent à l'étudiant (« vous », « je serais ravi ») au lieu du conseiller.
- **Leçon** : un petit modèle ne suit pas de façon fiable une consigne à plusieurs conditions.

## Version 3 (finale) : le LLM ne fait plus que résumer les messages
- **Suggestion** écrite par une règle fixe : entretien de suivi si l'étudiant est tutoré, sinon entretien et présentation du tutorat.
- **Sans message** : texte fixe « aucun message récent », sans appel au LLM.
- **Avec messages (13 étudiants sur 20)** : une phrase de résumé à la troisième personne.
- Une première consigne v3 donnait encore 7 résumés sur 13 qui sur-interprétaient (« confusion ou inattention », « semble débordé(e) », motif inventé). La consigne finale interdit toute interprétation et ajoute un exemple de question pratique.

**Résultat final (consigne v3 corrigée) :**

| Critère | Résultat |
|---|---|
| Chiffres exacts | 20/20 |
| Suggestion conforme au statut de tutorat | 20/20 |
| Résumés de messages fidèles | 10/13 ; 3 avec un léger écart (HZ89799 : « découragé » devient « déception » ; HZ52378 : « rate des cours » devient « retards » ; HZ22590 : ajout « pour demander de l'aide ») |
| Ton bienveillant | 20/20 |
| Jugement ou stigmatisation | 0/20 |
| Chiffre, étiquette ou message recopié | 0/20 (contrôle automatique) |

## Conclusion
Le plus efficace n'a pas été de réécrire la consigne, mais de **réduire le rôle du LLM** : tout ce qui est chiffré ou décidé par une règle est écrit par le code, et le LLM ne fait qu'une tâche étroite (résumer des messages), avec deux exemples dans la consigne. Les trois versions de la consigne sont conservées (gabarit versionné).

## Limites
- Évaluation sur 20 fiches seulement, par une seule personne.
- Le contrôle automatique ne détecte pas un écart de sens (« découragé » devenu « déception ») : une relecture humaine reste nécessaire.
- Le résumé dépend de la pseudonymisation : un prénom seul non détecté en DA-05 pourrait apparaître.
