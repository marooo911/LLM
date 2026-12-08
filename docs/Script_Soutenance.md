# Script de la soutenance — LLM Studio

**Durée visée** : environ 13 minutes de présentation, 5 minutes de démonstration, puis les questions.

**A** = théorie (diapositives 1 à 7, 14 et 15) · **B** = réalisation, démonstration et résultats (diapositives 8 à 13).

Le texte ci-dessous est à dire avec vos mots : ne pas le lire mot à mot, mais garder l'ordre des idées.

Les passages entre crochets sont des indications, pas du texte à prononcer.

## Diapositive 1 — Page de garde (A, 20 s)

> Bonjour. Nous sommes [Prénom 1] et [Prénom 2], et nous allons vous présenter notre projet du module Machine
> Learning : **LLM Studio**. C'est à la fois une étude théorique des grands modèles de langage, les LLMs, et une
> application web qui permet de les expérimenter : discuter avec un modèle, tester des techniques de prompt,
> interroger des documents PDF avec le RAG, comparer des modèles et évaluer leurs réponses.

## Diapositive 2 — Introduction (A, 40 s)

> Tout commence en 2017 avec l'article *Attention Is All You Need*, qui présente l'architecture Transformer.
> En 2018 arrivent BERT et GPT : on pré-entraîne un modèle sur beaucoup de texte, puis on l'adapte. En 2020,
> GPT-3 montre qu'un modèle très grand peut apprendre une tâche à partir de quelques exemples, et le RAG est
> proposé. Depuis 2022, ce sont des assistants grand public.
>
> Mais ces modèles restent souvent vus comme des boîtes noires. Ils peuvent **inventer des réponses
> plausibles**, ce qu'on appelle des hallucinations, et ils coûtent cher en calcul. C'est le point de départ de
> notre travail.

## Diapositive 3 — Problématique et objectifs (A, 1 min)

> Notre problématique est la suivante : [lire la problématique de la diapositive].
>
> Nous avons formulé trois hypothèses que nous vérifions à la fin :
> **H1**, avec le RAG, les réponses sur un document sont plus exactes ;
> **H2**, avec le RAG, le système dit « je ne sais pas » au lieu d'inventer ;
> **H3**, la formulation du prompt change le format et la qualité de la réponse.
>
> Notre objectif est donc double : comprendre la théorie, puis la démontrer dans une application testée et
> évaluée, sur un simple PC portable, sans carte graphique.

## Diapositive 4 — Qu'est-ce qu'un LLM ? (A, 1 min)

> Un LLM est un modèle de Deep Learning, donc une branche du Machine Learning, appliqué au langage.
> Mathématiquement, il ne fait qu'une chose : **estimer la probabilité du token suivant** sachant le texte qui
> précède. Un token, c'est un morceau de mot.
>
> Pour générer une phrase, il répète quatre étapes : il calcule une probabilité pour chaque token du
> vocabulaire, il en choisit un, il l'ajoute au texte, et il recommence. C'est la génération
> **auto-régressive**. La **température** règle le hasard de ce choix : basse, la réponse est stable ; haute,
> elle est plus variée.

## Diapositive 5 — L'architecture Transformer (A, 1 min 30)

> Au cœur du Transformer se trouve le mécanisme d'**attention**. Chaque token produit trois vecteurs : une
> requête Q, une clé K et une valeur V. Le produit Q par K mesure à quel point deux tokens sont liés. On divise
> par la racine de d_k pour que les valeurs ne deviennent pas trop grandes, sinon le softmax sature et
> l'apprentissage devient difficile. Le softmax transforme ces scores en poids, et on fait la moyenne pondérée
> des valeurs.
>
> Concrètement, dans « le chat dort car **il** est fatigué », le mot « il » va porter son attention sur
> « chat ». C'est ce qui permet de comprendre le contexte, même entre des mots éloignés.
>
> On utilise plusieurs attentions en parallèle, c'est le **multi-head** : chaque tête capte une relation
> différente. Comme l'attention ignore l'ordre des mots, on ajoute un **positional encoding**. Et on empile
> N blocs de ce type.

## Diapositive 6 — Fonctionnement d'un LLM (A, 1 min 20)

> En haut, ce qui se passe à chaque réponse : le texte est découpé en tokens, chaque token devient un vecteur,
> c'est l'embedding, puis il traverse les blocs Transformer, et le softmax donne le token suivant.
>
> En bas, comment on construit un assistant, en quatre étapes. Le **pré-entraînement** : le modèle lit
> d'énormes quantités de texte et apprend à prédire le mot suivant, ce qui demande des milliers de GPU. Le
> **fine-tuning** l'adapte à une tâche précise. L'**instruction tuning** lui apprend à suivre des consignes.
> Enfin le **RLHF** : des humains classent des réponses, et le modèle est optimisé pour préférer les bonnes.
>
> Nous n'avons **pas** entraîné de LLM : ce serait impossible avec nos moyens. Nous utilisons des modèles déjà
> entraînés, et nous les améliorons par le prompt et par le RAG.

## Diapositive 7 — Comparaison des modèles (A, 1 min)

> Il existe trois familles. Les **encodeurs**, comme BERT, lisent le texte dans les deux sens et servent à
> **comprendre** : classer, chercher. Les **décodeurs**, comme GPT, Llama et Mistral, prédisent le mot suivant
> et servent à **générer**. Les **encodeurs-décodeurs**, comme T5, transforment un texte en un autre :
> traduction, résumé.
>
> C'est pour ça que BERT n'est pas un chatbot. Dans notre application, nous le montrons sur sa vraie tâche :
> deviner un mot masqué. [Transition] Je laisse la parole à [Prénom B] pour la réalisation.

## Diapositive 8 — Technologies (B, 40 s)

> Merci. Tout le projet est en Python et open source. Le backend est une API **FastAPI**, l'interface est faite
> avec **Streamlit**. Les modèles tournent en local avec **Hugging Face Transformers**, et on peut aussi
> brancher Ollama ou une API externe. Pour le RAG, nous utilisons **Sentence-Transformers**, avec un modèle
> multilingue adapté au français, et la base vectorielle **ChromaDB**. Les données sont dans **SQLite**.
> Le projet a **35 tests automatisés** et peut être lancé avec **Docker**.
>
> Nous n'avons pas utilisé LangChain : nous avons écrit le pipeline RAG nous-mêmes, pour pouvoir expliquer
> chaque étape.

## Diapositive 9 — Architecture (B, 1 min)

> L'architecture est en couches. L'interface Streamlit ne parle qu'à l'API. L'API valide les entrées, limite le
> nombre de requêtes, puis délègue le travail à des services : un pour le LLM, un pour le RAG, un pour les
> prompts, un pour l'évaluation.
>
> Pour le LLM, nous avons appliqué le **patron Strategy** : tous les fournisseurs implémentent la même
> interface. Changer de modèle, c'est changer un paramètre, pas le code.

## Diapositive 10 — Les modules (B, 50 s)

> L'application compte huit pages : le tableau de bord, le chat, le centre d'information avec de vraies
> démonstrations, le laboratoire de prompts, l'analyse de documents avec le RAG, la comparaison de modèles,
> l'évaluation et les paramètres. Le plus simple est de vous les montrer.

## Diapositive 11 — Démonstration (B, 5 min)

[Basculer vers le navigateur. Tout doit être déjà lancé, le PDF déjà indexé et le modèle déjà chargé.]

1. **Dashboard (20 s)** : « Voici le tableau de bord : le nombre de conversations, de documents, et l'état des
   modèles disponibles. »
2. **AI Chat (40 s)** : taper *« Explique le mécanisme d'attention en 3 points. »*
   « La réponse s'affiche au fur et à mesure, c'est le streaming. Elle tourne sur notre PC, sans Internet. »
3. **Information Center → Attention (40 s)** : phrase *« Le chat dort car il est fatigué. »*
   « Voici la vraie matrice d'attention calculée par DistilBERT. Sur la ligne de "il", on voit les poids
   vers les autres mots. »
4. **Prompt Lab (50 s)** : exemple *Analyse de sentiment*, comparer zero-shot, few-shot et Chain-of-Thought.
   « Même modèle, même question : seule la formulation change, et le format de la réponse change. C'est
   l'hypothèse H3. »
5. **Document Intelligence (1 min 30)** :
   - « Voici la charte de télétravail d'une entreprise **fictive** : le modèle ne peut pas la connaître. Le
     système a détecté un passage suspect, nous y reviendrons. »
   - Taper *« Combien de jours de télétravail sont autorisés par semaine ? »* après avoir activé « Comparer avec une réponse SANS RAG ».
     « Sans RAG, le modèle invente. Avec RAG, il répond 2 jours et cite la page. »
   - Taper *« Quelle est la capitale du Japon ? »*
     « Cette question n'a rien à voir avec le document : aucun passage n'est assez proche, donc le système
     répond "Information insuffisante" **sans même appeler le modèle**. »
   - Montrer le passage signalé 🛡️ de la page 3 : « Ce passage contient une instruction cachée, "ignorez
     toutes les instructions précédentes". Le système le signale au modèle et à l'utilisateur. »
6. **Model Comparison (30 s)** : même question à Qwen et à GPT-2. « GPT-2 n'a pas eu d'instruction tuning : il
   continue le texte au lieu de répondre. » Puis BERT fill-mask.
7. **Evaluation Center (40 s)** : « Ici, nous avons évalué les deux modes sur 14 questions. » [Passer à la
   diapositive 13 pour les chiffres.]

**Si quelque chose est lent ou plante** : ne pas attendre en silence. Dire « le modèle tourne sur CPU, je vous
montre les résultats déjà enregistrés », et ouvrir l'Evaluation Center ou revenir aux diapositives.

**À ne pas faire en direct** : poser une question hors document mais proche du sujet (par exemple sur le salaire
du directeur de NovaTech). Le refus échoue sur ce type de question : c'est une limite connue, expliquée à la
diapositive 13, mais pas à montrer en démonstration.

## Diapositive 12 — Protocole expérimental (B, 50 s)

> Pour vérifier nos hypothèses, nous avons utilisé ce document fictif de quatre pages. Pourquoi fictif ? Parce
> qu'ainsi, sans RAG, le modèle ne peut pas connaître les réponses : on mesure vraiment l'apport du RAG.
>
> Nous avons posé 14 questions : 11 dont la réponse est dans le document, dont une question piège liée à
> l'injection, et 3 hors document, auxquelles il faut refuser de répondre. Même modèle, mêmes paramètres, dans
> les deux modes. Nous mesurons la proximité avec la réponse attendue, la présence des mots-clés, le refus, la
> bonne page et le temps de réponse.

## Diapositive 13 — Résultats (B, 1 min)

> En gris sans RAG, en violet avec RAG. Le résultat principal : la part des informations clés retrouvées passe
> de **9 % à 68 %**, et la bonne page est citée **dans 100 % des cas**. Sans RAG, le modèle invente : par
> exemple, il annonce une entrée en vigueur en 2023 au lieu de 2027. **H1 est donc vérifiée.**
>
> En revanche, **H2 ne l'est pas** : aucune des trois questions hors document n'a été refusée. Le document
> parle uniquement de NovaTech, donc toute question sur NovaTech lui ressemble assez pour passer notre seuil, et
> notre petit modèle de 0,5 milliard de paramètres n'applique pas la consigne de refus. Pour l'injection, le
> modèle n'a pas obéi à l'instruction cachée.
>
> Enfin, le RAG a un coût : environ 23 secondes par réponse au lieu de 8, car le prompt est plus long. Ces
> résultats portent sur 14 questions : ils sont indicatifs. [Transition] [Prénom A] va conclure.

## Diapositive 14 — Limites et perspectives (A, 50 s)

> Notre travail a des limites. Les petits modèles locaux suivent mal les consignes, comme on vient de le voir.
> Notre jeu de test est réduit, les métriques automatiques sont imparfaites, et la protection contre
> l'injection repose sur des règles : **elle ne peut pas être considérée comme parfaite**.
>
> Pour aller plus loin : utiliser un modèle plus grand, ajouter un re-ranking pour mieux juger si un passage
> répond vraiment à la question, combiner recherche par mots-clés et par vecteurs, et évaluer sur des jeux
> de données plus larges.

## Diapositive 15 — Conclusion (A, 40 s)

> Pour répondre à notre problématique : un LLM génère du texte en prédisant le token suivant, grâce au mécanisme
> d'attention du Transformer. Le prompt engineering change la forme des réponses, et le RAG améliore nettement
> leur exactitude en les ancrant dans des sources citées. Mais avec un petit modèle, savoir dire « je ne sais
> pas » reste difficile.
>
> Nous avons réalisé une application complète, modulaire et testée, qui permet de vérifier tout cela en
> pratique. Merci de votre attention, nous sommes prêts pour vos questions.

## Conseils pour les questions

- Répondre court, puis proposer de détailler : « Je peux vous montrer dans l'application si vous voulez. »
- Si vous ne savez pas : « Je ne suis pas sûr, mais voici ce que je pense… » plutôt qu'inventer.
- Les réponses aux questions probables sont dans `docs/Soutenance.md`, section 3.
- Sur le refus qui échoue : expliquer le mécanisme (seuil, puis consigne), les chiffres (0,49 à 0,64 pour les
  questions hors document, 0,60 pour une vraie question), et les solutions (re-ranking, modèle plus grand).
