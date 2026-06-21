import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import numpy as np
from core.vector_store import search

# 10 requêtes de test représentatives
REQUETES_TEST = [
    {
        "query": "stratégie marketing restaurant Oran budget 80000",
        "categorie_attendue": "campagne_reelle",
        "top_k": 5
    },
    {
        "query": "publicité Facebook mode féminine Algérie",
        "categorie_attendue": "ads_performance",
        "top_k": 5
    },
    {
        "query": "expressions Darija promotion urgence stock",
        "categorie_attendue": "darija_lexique",
        "top_k": 5
    },
    {
        "query": "heures optimales publication TikTok Algérie",
        "categorie_attendue": "digital_comportement",
        "top_k": 5
    },
    {
        "query": "budget marketing salon beauté Constantine 50000",
        "categorie_attendue": "campagne_reelle",
        "top_k": 5
    },
    {
        "query": "tendances mode Algérie Google Trends",
        "categorie_attendue": "tendances_marche",
        "top_k": 5
    },
    {
        "query": "template contenu Instagram Reels carousel",
        "categorie_attendue": "content_templates",
        "top_k": 5
    },
    {
        "query": "taux engagement social media secteur education",
        "categorie_attendue": "social_engagement",
        "top_k": 5
    },
    {
        "query": "PIB Algérie inflation pouvoir achat consommateurs",
        "categorie_attendue": "macro_economie",
        "top_k": 5
    },
    {
        "query": "pharmacie santé bien-être produits Oran",
        "categorie_attendue": "campagne_reelle",
        "top_k": 5
    },
]

def evaluate():
    all_scores = []
    recalls = []

    print("=" * 60)
    print("ÉVALUATION RAG — Marketing Engine DZ")
    print("=" * 60)

    for i, test in enumerate(REQUETES_TEST):
        results = search(
            query=test["query"],
            limit=test["top_k"]
        )

        # Scores de similarité
        scores = [r["score"] for r in results]
        all_scores.extend(scores)

        # Recall : combien de résultats sont de la bonne catégorie
        categories_retournees = [
            r.get("categorie", "")
            for r in results
        ]
        pertinents = sum(
            1 for c in categories_retournees
            if c == test["categorie_attendue"]
        )
        recall = pertinents / test["top_k"]
        recalls.append(recall)

        print(f"\nRequête {i+1}: {test['query'][:50]}...")
        print(f"  Catégorie attendue : {test['categorie_attendue']}")
        print(f"  Catégories retournées : {categories_retournees}")
        print(f"  Scores : {[round(s,3) for s in scores]}")
        print(f"  Score moyen : {np.mean(scores):.3f}")
        print(f"  Recall@{test['top_k']} : {recall:.1%}")

    print("\n" + "=" * 60)
    print("RÉSULTATS GLOBAUX")
    print("=" * 60)
    print(f"Score moyen global    : {np.mean(all_scores):.3f}")
    print(f"Écart-type scores     : {np.std(all_scores):.3f}")
    print(f"Score minimum         : {np.min(all_scores):.3f}")
    print(f"Score maximum         : {np.max(all_scores):.3f}")
    print(f"Recall@K moyen        : {np.mean(recalls):.1%}")
    print(f"% scores > seuil 0.3  : {sum(1 for s in all_scores if s > 0.3)/len(all_scores):.1%}")

def compare_sans_rag_vs_avec_rag():
    """
    Compare une réponse LLM sans contexte RAG
    vs avec contexte RAG sur 2 exemples
    """
    from core.llm import get_llm

    llm = get_llm()

    exemples = [
        "Génère une stratégie marketing pour un restaurant à Oran",
        "Propose des expressions Darija pour une promotion mode",
    ]

    for exemple in exemples:
        print(f"\n{'='*60}")
        print(f"REQUÊTE : {exemple}")

        # Sans RAG
        print("\n--- SANS RAG ---")
        reponse_sans = llm.invoke(exemple)
        print(reponse_sans.content[:300])

        # Avec RAG
        print("\n--- AVEC RAG ---")
        docs = search(exemple, limit=3)
        contexte = "\n".join([d.get("texte", "") for d in docs])
        prompt_avec = f"Contexte:\n{contexte}\n\nQuestion: {exemple}"
        reponse_avec = llm.invoke(prompt_avec)
        print(reponse_avec.content[:300])


if __name__ == "__main__":
    evaluate()
    compare_sans_rag_vs_avec_rag()