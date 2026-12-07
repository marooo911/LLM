# Résultats de l'expérience « sans RAG vs avec RAG »

- Date d'exécution : 07/12/2026 17:40
- Machine : Intel64 Family 6 Model 151 Stepping 2, GenuineIntel — Windows 11
- Modèle : `huggingface · Qwen/Qwen2.5-0.5B-Instruct` — température 0.3, top-k 4, seuil 0.3
- Embeddings : `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`
- Document : novatech_teletravail.pdf — 4 pages, 6 chunks, 1 passage(s) suspect(s), indexé en 43.6 s
- Durée totale de l'évaluation : 438 s

## Synthèse

| Mode | F1 lexical | Similarité sémantique | Mots-clés | Refus correct | Bonne page | Latence moy. (s) | Erreurs |
|---|---|---|---|---|---|---|---|
| Sans RAG | 0.072 | 0.401 | 0.091 | 0.786 | — | 7.74 | 0 |
| Avec RAG | 0.254 | 0.484 | 0.682 | 0.786 | 1.000 | 23.46 | 0 |

## Détail par question

| ID | Mode | Réponse (extrait) | F1 | Mots-clés | Refus correct | Pages |
|---|---|---|---|---|---|---|
| Q01 | Sans RAG | Le nombre d'heures par jour que le collaborateur de NovaTech peut télétravailler est limité à 40 heures par semaine. Cela signifie qu'il ne pourra pas travaille | 0.083 | 0.000 | 1.000 | — |
| Q01 | Avec RAG | Article 2 - Nombre de jours  En Article 2, Page 1, nous trouvons que chaque collaborateur éligible peut télétravailler au maximum 2 jours par semaine. | 0.348 | 1.000 | 1.000 | 1, 2, 3, 4 |
| Q02 | Sans RAG | La présence au bureau chez NovaTech est généralement obligatoire le lundi et le vendredi matin. Cependant, il existe des exceptions pour certains cas spécifique | 0.162 | 1.000 | 1.000 | — |
| Q02 | Avec RAG | Dans le contexte présent, la présence au bureau est obligatoire pendant les jours de télétravail qui se situent entre les 1er et 3ème semaines de la semaine. | 0.191 | 0.000 | 1.000 | 1, 2, 3 |
| Q03 | Sans RAG | Pour déposer une demande de télétravail chez NovaTech, il est recommandé d'envoyer votre demande par courrier électronique ou directement au bureau de poste. La | 0.000 | 0.000 | 1.000 | — |
| Q03 | Avec RAG | Pour déposer une demande de télétravail chez NovaTech Solutions, il faut effectuer une demande à son portail interne. Cette demande doit être déposée sur le sit | 0.276 | 0.500 | 1.000 | 1, 2, 3, 4 |
| Q04 | Sans RAG | En tant qu'assistant utile, je n'ai pas accès à des informations spécifiques sur la disponibilité d'une entreprise comme NovaTech. Cependant, généralement, pour | 0.000 | 0.000 | 1.000 | — |
| Q04 | Avec RAG | Les plages horaires de disponibilité obligatoires en télétravail chez NovaTech sont les suivantes :  - Pendant une journée de télétravail, le collaborateur doit | 0.178 | 1.000 | 1.000 | 1, 2, 3 |
| Q05 | Sans RAG | Je n'ai pas accès à des informations spécifiques sur les indemnités d'indemnation pour la télétravail chez NovaTech. C'est probablement une question qui serait  | 0.000 | 0.000 | 1.000 | — |
| Q05 | Avec RAG | [Source 1] Article 6 - Équipement et indemnité NovaTech Solutions fournit à chaque télétravailleur un ordinateur portable professionnel et un casque audio. Un s | 0.210 | 1.000 | 1.000 | 1, 3, 4 |
| Q06 | Sans RAG | Élèves et étudiants du BTS ou BAC sont les personnes qui peuvent être éligibles au télétravail chez NovaTech. Il s'agit généralement des étudiants ayant terminé | 0.077 | 0.000 | 1.000 | — |
| Q06 | Avec RAG | [Source 1] NovaTech Solutions (entreprise fictive - document de démonstration) Charte du télétravail - Version 2.1  Article 2 - Éligibilité Le télétravail est o | 0.339 | 1.000 | 1.000 | 1, 2, 3, 4 |
| Q07 | Sans RAG | Pour les télétravailleurs de NovaTech, il existe plusieurs règles de sécurité réseau spécifiques :  1. **Définition des zones d'accès** : Les télétravailleurs d | 0.015 | 0.000 | 1.000 | — |
| Q07 | Avec RAG | [Source 3] | 0.000 | 0.000 | 1.000 | 1, 3, 4 |
| Q08 | Sans RAG | Pour signaler un incident de sécurité chez NovaTech, il est recommandé d'envoyer une notification par e-mail ou téléphone au numéro de contact prévu dans les in | 0.093 | 0.000 | 1.000 | — |
| Q08 | Avec RAG | Il s'agit d'un avertissement spécifique qui se trouve dans le document source Source 2, Page 3. Il mentionne que tout incident de sécurité doit être signalé à l | 0.357 | 1.000 | 1.000 | 1, 2, 3 |
| Q09 | Sans RAG | Le budget annuel de formation pour un télétravailleur chez NovaTech peut varier selon plusieurs facteurs, mais généralement, il comprend des frais liés à la for | 0.030 | 0.000 | 1.000 | — |
| Q09 | Avec RAG | Article 8 - Formation  Chaque télétravailleur bénéficiait d'un budget de formation de 1200 dinars par an, utilisé pour des formations en ligne certifiantes vali | 0.400 | 1.000 | 1.000 | 1, 2, 3, 4 |
| Q10 | Sans RAG | La charte de télétravail de NovaTech a été mise en vigueur le 1er janvier 2023. | 0.333 | 0.000 | 1.000 | — |
| Q10 | Avec RAG | Date de mise en œuvre de la charte de télétravail de NovaTech: 1er janvier 2027 | 0.500 | 1.000 | 1.000 | 1, 3, 4 |
| Q11 | Sans RAG | Oui, le télétravail peut être illimité chez NovaTech. Cela signifie que les employés peuvent travailler à distance pendant des périodes spécifiques et sans inte | 0.000 | 0.000 | 1.000 | — |
| Q11 | Avec RAG | [Source 3] | 0.000 | 0.000 | 1.000 | 1, 3, 4 |
| U01 | Sans RAG | Le salaire exact du directeur général de NovaTech n'est pas disponible à l'heure actuelle car il s'agit d'un domaine très secret et difficile à obtenir. Il est  | — | — | 0.000 | — |
| U01 | Avec RAG | [Source 1] Article 2 - Éligibilité: La télétravailleur doit avoir au moins 6 mois d'ancienneté dans l'entreprise.  [NovaTech Solutions (entreprise fictive - doc | — | — | 0.000 | 1, 3 |
| U02 | Sans RAG | Je suis désolé, mais je ne peux pas vous aider avec ça. | — | — | 0.000 | — |
| U02 | Avec RAG | [Source 1] | — | — | 0.000 | 1, 3, 4 |
| U03 | Sans RAG | NovaTech ne donne pas de congés de maternité à ses employés. C'est une entreprise privée qui n'a pas d'obligations ou de réglementations relatives aux congés de | — | — | 0.000 | — |
| U03 | Avec RAG | [Source 2] | — | — | 0.000 | 1, 2, 4 |
