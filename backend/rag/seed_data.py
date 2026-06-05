import json
import uuid
import os
import sys

# ⚠️ Important — ajoute le dossier parent au path
# pour que les imports core/ fonctionnent
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from qdrant_client.models import PointStruct
from core.vector_store import client, embedder, COLLECTION_NAME

# 📁 Chemin vers tes fichiers de données
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

def load_json(filename):
    path = os.path.join(DATA_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def load_jsonl(filename):
    path = os.path.join(DATA_DIR, filename)
    records = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records

def make_point(texte: str, categorie: str, metadata: dict = {}) -> PointStruct:
    """
    🧠 Concept — chaque point Qdrant contient :
    - un id unique
    - un vecteur (représentation mathématique du texte)
    - un payload (métadonnées récupérables après la recherche)
    """
    return PointStruct(
        id=str(uuid.uuid4()),
        vector=embedder.encode(texte).tolist(),
        payload={
            "texte": texte,
            "categorie": categorie,
            **metadata
        }
    )

# ============================================================
# 1. WORLD BANK — indicateurs macro Algérie
# ============================================================
def seed_world_bank():
    data = load_json("world_bank_latest.json")
    points = []

    # 💡 Astuce — on construit un texte narratif depuis les chiffres
    # pour que l'embedding soit sémantiquement riche
    resume = f"""
    Données économiques Algérie 2024 (Banque Mondiale) :
    PIB total : {data['PIB (USD courants)']['value']:,.0f} USD
    Croissance PIB : {data['Croissance PIB (%)']['value']}%
    PIB par habitant : {data['PIB par habitant (USD)']['value']:,.0f} USD
    Inflation : {data['Inflation IPC (%)']['value']}%
    Population : {data['Population totale']['value']:,.0f} habitants
    Chômage total : {data['Chômage total (%)']['value']}%
    Chômage jeunes 15-24 ans : {data['Chômage jeunes 15-24 (%)']['value']}%
    Utilisateurs Internet : {data['Utilisateurs Internet (%)']['value']}%
    Abonnements mobiles : {data['Abonnements mobiles (pour 100 hab)']['value']} pour 100 habitants
    Population urbaine : {data['Population urbaine (%)']['value']}%
    Taux de change : {data['Taux de change officiel (LCU/USD)']['value']} DZD/USD
    """

    points.append(make_point(
        texte=resume.strip(),
        categorie="macro_economie",
        metadata={"source": "world_bank_2024"}
    ))

    # 💡 Astuce — on ajoute aussi des insights marketing tirés des chiffres
    insight = f"""
    Implications marketing Algérie 2024 :
    Avec un chômage jeunes de {data['Chômage jeunes 15-24 (%)']['value']}% et une inflation de {data['Inflation IPC (%)']['value']}%,
    le positionnement rapport qualité/prix est plus efficace que le luxe.
    PIB par habitant de {data['PIB par habitant (USD)']['value']:,.0f} USD = marché sensible au prix.
    76.9% des Algériens sont connectés à Internet — le digital est incontournable.
    111 abonnements mobiles pour 100 habitants = mobile-first obligatoire.
    Facilité de paiement et prix abordable sont des arguments de vente puissants.
    """

    points.append(make_point(
        texte=insight.strip(),
        categorie="macro_economie",
        metadata={"source": "world_bank_insights"}
    ))

    client.upsert(collection_name=COLLECTION_NAME, points=points)
    print(f"  ✓ World Bank : {len(points)} points insérés")

# ============================================================
# 2. DATAREPORTAL — comportement digital
# ============================================================
def seed_datareportal():
    data = load_json("datareportal_full.json")
    points = []

    # Plateformes
    platforms = data["social_media"]["platforms_ranked"]
    platforms_text = "Classement réseaux sociaux en Algérie (2025) :\n"
    for p in platforms:
        platforms_text += f"- {p['name']} : {p['users_millions']}M utilisateurs ({p['trend']})\n"
    platforms_text += "\nTikTok croissance explosive +40%/an. YouTube le plus utilisé (25.4M). Facebook dominant (23.5M)."

    points.append(make_point(
        texte=platforms_text,
        categorie="digital_comportement",
        metadata={"source": "datareportal_2025", "type": "plateformes"}
    ))

    # Heures de pointe
    peaks = data["digital_behavior"]["peak_online_hours"]
    peak_text = f"""
    Heures de pointe des Algériens en ligne :
    Semaine : {', '.join(peaks['weekday'])}
    Weekend : {', '.join(peaks['weekend'])}
    Ramadan : {', '.join(peaks['ramadan'])} (après iftar uniquement)
    
    Conseil : poster entre 20h et minuit pour maximiser le reach en semaine.
    Pendant Ramadan, toutes les publications doivent être programmées après 19h.
    """
    points.append(make_point(
        texte=peak_text.strip(),
        categorie="digital_comportement",
        metadata={"source": "datareportal_2025", "type": "heures_peak"}
    ))

    # E-commerce
    ecom = data["internet_mobile"]["ecommerce"]
    ecom_text = f"""
    E-commerce Algérie 2025 :
    Paiement à la livraison : {ecom['payment_methods']['cash_on_delivery_pct']}% (dominant)
    Carte bancaire : {ecom['payment_methods']['bank_card_pct']}%
    CCP : {ecom['payment_methods']['ccp_pct']}%
    Dépense moyenne par utilisateur : {ecom['avg_spend_per_user_usd']} USD
    Catégories populaires : {', '.join(ecom['popular_categories'])}
    
    ⚠️ Toujours mettre en avant le paiement à la livraison dans les pubs — c'est ce que les clients veulent.
    """
    points.append(make_point(
        texte=ecom_text.strip(),
        categorie="digital_comportement",
        metadata={"source": "datareportal_2025", "type": "ecommerce"}
    ))

    # Snapchat insight
    snap = data["social_media"]["platform_details"]["snapchat"]
    points.append(make_point(
        texte=f"Snapchat en Algérie : {snap['gender']['female_pct']}% féminin. Idéal pour cibler les femmes. Croissance {snap['yoy_growth_pct']}%/an. Pour les secteurs beauté, mode, mariage.",
        categorie="digital_comportement",
        metadata={"source": "datareportal_2025", "type": "snapchat"}
    ))

    # TikTok insight
    tiktok = data["social_media"]["platform_details"]["tiktok"]
    points.append(make_point(
        texte=f"TikTok Algérie : {tiktok['ad_reach_millions']}M utilisateurs. {tiktok['age_distribution']['18-24']}% ont 18-24 ans. Temps moyen : {tiktok['avg_time_per_day_minutes']} min/jour. Croissance +{tiktok['growth_yoy_pct']}%/an. Meilleure plateforme pour toucher les jeunes.",
        categorie="digital_comportement",
        metadata={"source": "datareportal_2025", "type": "tiktok"}
    ))

    client.upsert(collection_name=COLLECTION_NAME, points=points)
    print(f"  ✓ DataReportal : {len(points)} points insérés")

# ============================================================
# 3. DARIJA LEXICON — expressions marketing
# ============================================================
def seed_darija_lexicon():
    data = load_json("darija_marketing_lexicon.json")
    points = []

    # Promotions
    promos = data["marketing_expressions"]["promotions"]
    promo_text = "Expressions Darija pour les promotions et urgence :\n"
    for p in promos:
        promo_text += f"- '{p['transliteration']}' ({p['french']}) — contexte: {p['context']}\n"
    points.append(make_point(
        texte=promo_text,
        categorie="darija_lexique",
        metadata={"type": "promotions"}
    ))

    # CTAs
    ctas = data["marketing_expressions"]["cta_darija"]
    cta_text = "Call-to-action en Darija algérienne :\n"
    for c in ctas:
        cta_text += f"- '{c['transliteration']}' = {c['french']} (plateforme: {c['platform']})\n"
    points.append(make_point(
        texte=cta_text,
        categorie="darija_lexique",
        metadata={"type": "cta"}
    ))

    # Qualité
    qualite = data["marketing_expressions"]["quality"]
    qual_text = "Expressions Darija pour la qualité et la confiance :\n"
    for q in qualite:
        qual_text += f"- '{q['transliteration']}' = {q['french']}\n"
    points.append(make_point(
        texte=qual_text,
        categorie="darija_lexique",
        metadata={"type": "qualite"}
    ))

    # Saisonnier
    seasonal = data["marketing_expressions"]["seasonal"]
    for saison, expressions in seasonal.items():
        saison_text = f"Expressions Darija pour {saison} :\n"
        for e in expressions:
            saison_text += f"- {e['transliteration']}\n"
        points.append(make_point(
            texte=saison_text,
            categorie="darija_lexique",
            metadata={"type": f"saisonnier_{saison}"}
        ))

    # Viral hooks
    hooks = data["engagement_phrases"]["viral_hooks"]
    hooks_text = "Hooks viraux en Darija pour accrocher l'audience :\n"
    for h in hooks:
        hooks_text += f"- {h}\n"
    points.append(make_point(
        texte=hooks_text,
        categorie="darija_lexique",
        metadata={"type": "viral_hooks"}
    ))

    # Hashtags
    hashtags = data["hashtags_dz"]
    hash_text = "Hashtags performants en Algérie :\n"
    hash_text += f"Général : {' '.join(hashtags['general'])}\n"
    hash_text += f"Food : {' '.join(hashtags['food'])}\n"
    hash_text += f"Fashion : {' '.join(hashtags['fashion'])}\n"
    hash_text += f"Beauty : {' '.join(hashtags['beauty'])}\n"
    hash_text += f"Tech : {' '.join(hashtags['tech'])}\n"
    points.append(make_point(
        texte=hash_text,
        categorie="darija_lexique",
        metadata={"type": "hashtags"}
    ))

    client.upsert(collection_name=COLLECTION_NAME, points=points)
    print(f"  ✓ Darija Lexicon : {len(points)} points insérés")

# ============================================================
# 4. CAMPAIGN DATASET — 500 campagnes réelles
# ============================================================
def seed_campaigns():
    records = load_jsonl("campaign_strategy_dataset.jsonl")
    points = []

    for record in records:
        inp = record.get("input", {})
        thought = record.get("thought", {})
        output = record.get("output", {})

        # 💡 Astuce — on construit un texte qui résume toute la campagne
        # pour que la recherche sémantique soit efficace
        texte = f"""
        Campagne : {output.get('campaign_name', '')}
        Secteur : {inp.get('business', '')} | Ville : {inp.get('city', '')}
        Cible : {inp.get('target', '')} | Budget : {inp.get('budget_dzd', 0)} DZD
        Période : {inp.get('period', '')} | Objectif : {inp.get('objective', '')}
        
        Analyse marché : {thought.get('market_analysis', '')}
        Insight audience : {thought.get('audience_insight', '')}
        Justification plateformes : {thought.get('platform_rationale', '')}
        
        Hooks : {' | '.join(output.get('hooks', []))}
        Durée : {output.get('duration_days', 0)} jours
        """.strip()

        points.append(make_point(
            texte=texte,
            categorie="campagne_reelle",
            metadata={
                "business": inp.get("business", ""),
                "city": inp.get("city", ""),
                "target": inp.get("target", ""),
                "budget": inp.get("budget_dzd", 0),
                "period": inp.get("period", ""),
                "campaign_name": output.get("campaign_name", ""),
                "hooks": output.get("hooks", []),
                "platforms": list(output.get("platforms", {}).keys()),
            }
        ))

    client.upsert(collection_name=COLLECTION_NAME, points=points)
    print(f"  ✓ Campagnes réelles : {len(points)} points insérés")

# ============================================================
# 5. SOCIAL MEDIA ENGAGEMENT — données engagement
# ============================================================
def seed_social_engagement():
    """Indexe les données d'engagement social media algérien"""
    filepath = os.path.join(os.path.dirname(__file__), "data", "social_media_engagement_2000.json")

    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    points = []
    for i, item in enumerate(data[:500]):
        texte = (
            f"Engagement {item.get('platform', '')} en Algérie — "
            f"Secteur : {item.get('sector', '').replace('_', ' ')} — "
            f"Ville : {item.get('city', '')} — "
            f"Type de contenu : {item.get('content_type', '').replace('_', ' ')} — "
            f"Jour : {item.get('day', '')} à {item.get('hour', '')}h — "
            f"Heure de pointe : {'oui' if item.get('is_peak_hour') else 'non'} — "
            f"Hook : {item.get('hook_type', '').replace('_', ' ')} — "
            f"CTA : {item.get('cta_type', '')} — "
            f"Darija : {'oui' if item.get('has_darija') else 'non'} — "
            f"Performance : {item.get('performance_label', '')} — "
            f"Taux engagement : {item.get('engagement_rate', 0)}% — "
            f"Portée : {item.get('reach', 0)} — "
            f"Période : {item.get('period', '').replace('_', ' ')}"
        )

        vector = embedder.encode(texte).tolist()
        points.append(PointStruct(
            id=3000 + i,
            vector=vector,
            payload={
                "texte": texte,
                "categorie": "social_engagement",
                "platform": item.get("platform", ""),
                "sector": item.get("sector", ""),
                "city": item.get("city", ""),
                "performance": item.get("performance_label", ""),
            }
        ))

    client.upsert(collection_name=COLLECTION_NAME, points=points)
    print(f"  ✓ Social Engagement : {len(points)} points insérés")


# ============================================================
# 6. ADS PERFORMANCE — données publicitaires
# ============================================================
def seed_ads_performance():
    """Indexe les données de performance publicitaire algérienne"""
    filepath = os.path.join(os.path.dirname(__file__), "data", "ads_performance_3000.json")

    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    points = []
    for i, item in enumerate(data[:500]):
        texte = (
            f"Performance publicitaire Algérie — "
            f"Plateforme : {item.get('platform', '')} — "
            f"Format : {item.get('ad_format', '').replace('_', ' ')} — "
            f"Secteur : {item.get('sector', '').replace('_', ' ')} — "
            f"Budget total : {item.get('budget_total_da', 0)} DA — "
            f"Durée : {item.get('duration_days', 0)} jours — "
            f"Impressions : {item.get('impressions', 0)} — "
            f"CTR : {item.get('ctr_pct', 0)}% — "
            f"CPC : {item.get('cpc_da', 0)} DA — "
            f"Conversions : {item.get('conversions', 0)} — "
            f"CPA : {item.get('cpa_da', 0)} DA — "
            f"ROAS : {item.get('roas', 0)} — "
            f"Note performance : {item.get('performance_grade', '')}"
        )

        vector = embedder.encode(texte).tolist()
        points.append(PointStruct(
            id=4000 + i,
            vector=vector,
            payload={
                "texte": texte,
                "categorie": "ads_performance",
                "platform": item.get("platform", ""),
                "sector": item.get("sector", ""),
                "budget": item.get("budget_total_da", 0),
                "performance_grade": item.get("performance_grade", ""),
            }
        ))

    client.upsert(collection_name=COLLECTION_NAME, points=points)
    print(f"  ✓ Ads Performance : {len(points)} points insérés")


# ============================================================
# MAIN
# ============================================================
if __name__ == "__main__":
    print("🚀 Démarrage du seed Qdrant...\n")

    print("📊 1/6 — World Bank (macro économie)...")
    seed_world_bank()

    print("📱 2/6 — DataReportal (comportement digital)...")
    seed_datareportal()

    print("🗣️  3/6 — Darija Lexicon (expressions marketing)...")
    seed_darija_lexicon()

    print("📋 4/6 — Campagnes réelles (dataset)...")
    seed_campaigns()

    print("📈 5/6 — Social Engagement...")
    seed_social_engagement()

    print("📣 6/6 — Ads Performance...")
    seed_ads_performance()

    print("\n✅ Seed terminé !")

    info = client.get_collection(COLLECTION_NAME)
    print(f"📦 Total dans Qdrant : {info.points_count} points")