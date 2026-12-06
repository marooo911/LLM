"""Prompt Engineering Lab : construction des messages selon la technique choisie."""
from __future__ import annotations

import re
import string

TECHNIQUES = {
    "zero_shot": {
        "label": "Zero-shot",
        "description": "On donne la tâche sans aucun exemple. Le modèle s'appuie uniquement sur son pré-entraînement.",
        "limits": "Le format de sortie est peu contrôlé ; résultats variables sur les tâches spécifiques.",
    },
    "few_shot": {
        "label": "Few-shot",
        "description": "On fournit quelques exemples entrée → sortie avant la vraie question "
                       "(apprentissage « en contexte », Brown et al., 2020).",
        "limits": "Consomme des tokens ; le modèle peut copier des biais des exemples.",
    },
    "role": {
        "label": "Role prompting",
        "description": "On attribue un rôle (persona) au modèle via le message système : "
                       "« Tu es un professeur de statistiques... ».",
        "limits": "Change le ton et le niveau de détail, mais n'ajoute aucune connaissance réelle.",
    },
    "instruction": {
        "label": "Instruction prompting",
        "description": "Consignes explicites et structurées : objectif, contraintes, format de sortie attendu.",
        "limits": "Les petits modèles respectent mal les contraintes complexes.",
    },
    "chain_of_thought": {
        "label": "Chain-of-Thought",
        "description": "On demande au modèle de détailler les étapes principales avant la réponse finale "
                       "(Wei et al., 2022). Utile pour les problèmes à plusieurs étapes.",
        "limits": "Les étapes affichées sont un texte généré, pas une trace fidèle du calcul interne du "
                  "réseau : elles peuvent être plausibles mais fausses. Gain surtout observé sur les grands "
                  "modèles ; plus de tokens donc plus lent.",
    },
    "template": {
        "label": "Prompt template",
        "description": "Un modèle de prompt réutilisable avec des variables {comme_ceci} remplacées à l'exécution.",
        "limits": "Un template mal conçu reproduit ses défauts à chaque appel.",
    },
}

DEFAULT_FEW_SHOT = """Texte : Le service était rapide et le personnel aimable.
Sentiment : positif

Texte : La livraison a pris trois semaines et le colis était abîmé.
Sentiment : négatif

Texte : Le produit correspond à la description, sans plus.
Sentiment : neutre"""

EXAMPLES = [
    {
        "name": "Analyse de sentiment",
        "task": "Classe le sentiment du texte en positif, négatif ou neutre. Réponds par un seul mot.",
        "input": "L'application plante souvent mais le support m'a répondu en une heure.",
        "few_shot": DEFAULT_FEW_SHOT,
        "role": "Tu es un analyste de la relation client.",
    },
    {
        "name": "Problème de raisonnement",
        "task": "Résous le problème et donne le résultat final.",
        "input": "Une salle contient 3 rangées de 8 chaises. On retire 5 chaises puis on ajoute 2 rangées "
                 "de 6 chaises. Combien y a-t-il de chaises ?",
        "few_shot": "Problème : J'ai 4 boîtes de 5 stylos et j'en donne 3. Combien m'en reste-t-il ?\n"
                    "Réponse : 4 × 5 = 20 ; 20 − 3 = 17. Résultat : 17",
        "role": "Tu es un professeur de mathématiques rigoureux.",
    },
    {
        "name": "Extraction d'informations",
        "task": "Extrais le nom, la date et le lieu de l'événement au format JSON avec les clés nom, date, lieu.",
        "input": "Le séminaire « IA et Santé » se tiendra le 14 mars 2027 à l'amphithéâtre A de l'ISAAS.",
        "few_shot": 'Texte : Le forum Emploi aura lieu le 2 mai au campus nord.\n'
                    'JSON : {"nom": "forum Emploi", "date": "2 mai", "lieu": "campus nord"}',
        "role": "Tu es un système d'extraction d'information qui ne renvoie que du JSON valide.",
    },
    {
        "name": "Résumé",
        "task": "Résume le texte en une seule phrase.",
        "input": "Les Transformers ont remplacé les réseaux récurrents dans la plupart des tâches de NLP "
                 "car le mécanisme d'attention permet de traiter tous les mots d'une phrase en parallèle "
                 "et de modéliser des dépendances à longue distance, ce qui accélère l'entraînement sur GPU.",
        "few_shot": "Texte : Le Machine Learning permet aux ordinateurs d'apprendre à partir de données "
                    "plutôt que de suivre des règles écrites à la main.\n"
                    "Résumé : Le ML apprend à partir des données au lieu de règles manuelles.",
        "role": "Tu es un rédacteur scientifique concis.",
    },
]


def template_variables(template: str) -> list[str]:
    return sorted({f for _, f, _, _ in string.Formatter().parse(template) if f})


def render_template(template: str, variables: dict[str, str]) -> str:
    missing = [v for v in template_variables(template) if v not in variables]
    if missing:
        raise ValueError(f"Variables manquantes : {', '.join(missing)}")
    return template.format(**variables)


def build_messages(technique: str, task: str, user_input: str, few_shot_examples: str = "",
                   role: str = "", template: str = "", variables: dict[str, str] | None = None) -> list[dict]:
    if technique not in TECHNIQUES:
        raise ValueError(f"Technique inconnue : {technique}")
    system = "Tu es un assistant utile. Réponds en français."
    if technique == "zero_shot":
        user = f"{task}\n\n{user_input}"
    elif technique == "few_shot":
        examples = few_shot_examples.strip() or DEFAULT_FEW_SHOT
        user = f"{task}\n\nExemples :\n{examples}\n\nÀ toi :\n{user_input}"
    elif technique == "role":
        system = (role.strip() or "Tu es un expert du domaine.") + " Réponds en français."
        user = f"{task}\n\n{user_input}"
    elif technique == "instruction":
        user = ("### Objectif\n" + task + "\n\n### Contraintes\n- Réponse en français\n"
                "- Maximum 5 lignes\n- Pas d'information inventée\n\n### Entrée\n" + user_input +
                "\n\n### Format de sortie\nRéponse directe, sans introduction.")
    elif technique == "chain_of_thought":
        user = (f"{task}\n\n{user_input}\n\nPrésente d'abord les étapes principales de la résolution "
                "sous forme de liste courte, puis termine par une ligne « Réponse finale : ... ».")
    else:  # template
        if not template.strip():
            raise ValueError("Le template est vide.")
        vars_ = dict(variables or {})
        vars_.setdefault("tache", task)
        vars_.setdefault("entree", user_input)
        user = render_template(template, vars_)
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def extract_final_answer(text: str) -> str:
    m = re.search(r"r[ée]ponse finale\s*:\s*(.+)", text, re.IGNORECASE)
    return m.group(1).strip() if m else text.strip()
