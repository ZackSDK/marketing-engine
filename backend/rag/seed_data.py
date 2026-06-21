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

    # Facebook — ciblage par âge et genre
    fb = data["social_media"]["platform_details"]["facebook"]
    fb_age = fb["age_distribution"]
    fb_gender = fb["gender_by_age"]
    fb_text = (
        f"Facebook Algérie — ciblage publicitaire :\n"
        f"Reach pub : {fb['ad_reach_millions']}M ({fb['ad_reach_pct_population']}% de la population)\n"
        f"Répartition par âge : 18-24 ans {fb_age['18-24']}% · 25-34 ans {fb_age['25-34']}% · "
        f"35-44 ans {fb_age['35-44']}% · 45-54 ans {fb_age['45-54']}% · 55+ ans {fb_age['55-64'] + fb_age['65+']}%\n"
        f"Genre 18-24 : {fb_gender['18-24']['male']}% hommes / {fb_gender['18-24']['female']}% femmes\n"
        f"Genre 25-34 : {fb_gender['25-34']['male']}% hommes / {fb_gender['25-34']['female']}% femmes\n"
        f"Conseil : cibler 25-34 ans pour e-commerce, 18-24 pour notoriété."
    )
    points.append(make_point(
        texte=fb_text,
        categorie="digital_comportement",
        metadata={"source": "datareportal_2025", "type": "facebook_ciblage"}
    ))

    # Instagram + YouTube — formats et catégories
    ig = data["social_media"]["platform_details"]["instagram"]
    yt = data["social_media"]["platform_details"]["youtube"]
    ig_yt_text = (
        f"Instagram Algérie : {ig['ad_reach_millions']}M reach pub. "
        f"Tranche 25-34 ans dominante ({ig['age_distribution']['25-34']}%). "
        f"Formats populaires : {', '.join(ig['content_types_popular'])}.\n"
        f"YouTube Algérie : {yt['ad_reach_millions']}M reach pub. "
        f"Temps moyen : {yt['avg_time_per_day_minutes']} min/jour. "
        f"Catégories populaires : {', '.join(yt['popular_categories_dz'])}.\n"
        f"Conseil : Instagram Reels pour la mode/beauté, YouTube pour les tutoriels et l'alimentation."
    )
    points.append(make_point(
        texte=ig_yt_text,
        categorie="digital_comportement",
        metadata={"source": "datareportal_2025", "type": "instagram_youtube"}
    ))

    # Écosystème digital — appareils, langues, apps
    behavior = data["digital_behavior"]
    devices = behavior["device_usage"]
    langs = behavior["language_online"]
    apps = [a["name"] for a in behavior["popular_apps_dz"]]
    ecosystem_text = (
        f"Écosystème digital Algérie 2025 :\n"
        f"Appareils : mobile {devices['mobile_pct']}% · desktop {devices['desktop_pct']}% · tablette {devices['tablet_pct']}%\n"
        f"Langue en ligne : français {langs['french']}% · arabe {langs['arabic_msa']}% · "
        f"darija arabe {langs['darija_arabic']}% · darija latin {langs['darija_latin']}%\n"
        f"Apps les plus utilisées : {', '.join(apps)}\n"
        f"Moteur de recherche : Google {behavior['search_engine_market_share']['google']}%\n"
        f"Conseil : contenu mobile-first obligatoire, français dominant mais darija en forte croissance."
    )
    points.append(make_point(
        texte=ecosystem_text,
        categorie="digital_comportement",
        metadata={"source": "datareportal_2025", "type": "ecosysteme_digital"}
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

    # Salutations / openers
    greetings = data["greetings_openers"]
    greet_text = "Salutations et openers en Darija pour débuter un message marketing :\n"
    greet_text += "Algérien :\n"
    for g in greetings["algerian"]:
        greet_text += f"- '{g['transliteration']}' = {g['french']} (usage: {g['usage']})\n"
    greet_text += "Marocain :\n"
    for g in greetings["moroccan"]:
        greet_text += f"- '{g['transliteration']}' = {g['french']} (usage: {g['usage']})\n"
    points.append(make_point(
        texte=greet_text,
        categorie="darija_lexique",
        metadata={"type": "greetings_openers"}
    ))

    # Questions d'engagement
    questions = data["engagement_phrases"]["questions"]
    q_text = "Questions d'engagement en Darija pour stimuler les commentaires :\n"
    for q in questions:
        q_text += f"- {q}\n"
    points.append(make_point(
        texte=q_text,
        categorie="darija_lexique",
        metadata={"type": "questions_engagement"}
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

    # Hashtags thématiques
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

    # Hashtags par ville
    by_city = hashtags["by_city"]
    city_text = "Hashtags Darija par ville algérienne :\n"
    for ville, tags in by_city.items():
        city_text += f"{ville} : {' '.join(tags)}\n"
    points.append(make_point(
        texte=city_text,
        categorie="darija_lexique",
        metadata={"type": "hashtags_by_city"}
    ))

    client.upsert(collection_name=COLLECTION_NAME, points=points)
    print(f"  ✓ Darija Lexicon : {len(points)} points insérés")

# ============================================================
# 4. CAMPAIGN DATASET — 500 campagnes réelles
# ============================================================
def seed_campaigns():
    """Indexe les campagnes marketing algériennes réelles"""
    filepath = os.path.join(os.path.dirname(__file__), "data", "campaign_strategy_dataset.jsonl")

    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()

    all_points = []
    for i, line in enumerate(lines[:500]):
        try:
            item = json.loads(line.strip())
            texte = (
                f"Campagne marketing algérienne — "
                f"Secteur : {item.get('sector', item.get('secteur', ''))} — "
                f"Ville : {item.get('city', item.get('ville', ''))} — "
                f"Cible : {item.get('target', item.get('cible', ''))} — "
                f"Budget : {item.get('budget', '')} DZD — "
                f"Plateforme : {item.get('platform', item.get('plateforme', ''))} — "
                f"Stratégie : {str(item.get('strategy', item.get('strategie', '')))[:300]}"
            )
            vector = embedder.encode(texte).tolist()
            all_points.append(PointStruct(
                id=1000 + i,
                vector=vector,
                payload={
                    "texte": texte,
                    "categorie": "campagne_reelle",
                    "sector": item.get('sector', item.get('secteur', '')),
                    "city": item.get('city', item.get('ville', '')),
                }
            ))
        except Exception:
            continue

    batch_size = 50
    for start in range(0, len(all_points), batch_size):
        batch = all_points[start:start + batch_size]
        client.upsert(collection_name=COLLECTION_NAME, points=batch)
        print(f"  → Batch {start//batch_size + 1}/{(len(all_points)-1)//batch_size + 1} envoyé")

    print(f"  ✓ Campagnes réelles : {len(all_points)} points insérés")

# ============================================================
# 5. SOCIAL MEDIA ENGAGEMENT — données engagement
# ============================================================
def seed_social_engagement():
    """Indexe les données d'engagement social media algérien"""
    filepath = os.path.join(os.path.dirname(__file__), "data", "social_media_engagement_2000.json")

    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    all_points = []
    for i, item in enumerate(data[:1000]):
        texte = (
            f"Engagement {item.get('platform', '')} en Algérie — "
            f"Secteur : {item.get('sector', '').replace('_', ' ')} — "
            f"Ville : {item.get('city', '')} — "
            f"Type : {item.get('content_type', '').replace('_', ' ')} — "
            f"Jour : {item.get('day', '')} à {item.get('hour', '')}h — "
            f"Performance : {item.get('performance_label', '')} — "
            f"Engagement : {item.get('engagement_rate', 0)}% — "
            f"Période : {item.get('period', '').replace('_', ' ')}"
        )
        vector = embedder.encode(texte).tolist()
        all_points.append(PointStruct(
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

    batch_size = 50
    for start in range(0, len(all_points), batch_size):
        batch = all_points[start:start + batch_size]
        client.upsert(collection_name=COLLECTION_NAME, points=batch)
        print(f"  → Batch {start//batch_size + 1}/{(len(all_points)-1)//batch_size + 1} envoyé")

    print(f"  ✓ Social Engagement : {len(all_points)} points insérés")


# ============================================================
# 6. ADS PERFORMANCE — données publicitaires
# ============================================================
def seed_ads_performance():
    """Indexe les données de performance publicitaire algérienne"""
    filepath = os.path.join(os.path.dirname(__file__), "data", "ads_performance_3000.json")

    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    all_points = []
    for i, item in enumerate(data[:1000]):
        texte = (
            f"Performance publicitaire Algérie — "
            f"Plateforme : {item.get('platform', '')} — "
            f"Format : {item.get('ad_format', '').replace('_', ' ')} — "
            f"Secteur : {item.get('sector', '').replace('_', ' ')} — "
            f"Budget : {item.get('budget_total_da', 0)} DA — "
            f"Durée : {item.get('duration_days', 0)} jours — "
            f"CTR : {item.get('ctr_pct', 0)}% — "
            f"ROAS : {item.get('roas', 0)} — "
            f"Note : {item.get('performance_grade', '')}"
        )
        vector = embedder.encode(texte).tolist()
        all_points.append(PointStruct(
            id=4000 + i,
            vector=vector,
            payload={
                "texte": texte,
                "categorie": "ads_performance",
                "platform": item.get("platform", ""),
                "sector": item.get("sector", ""),
                "performance_grade": item.get("performance_grade", ""),
            }
        ))

    batch_size = 50
    for start in range(0, len(all_points), batch_size):
        batch = all_points[start:start + batch_size]
        client.upsert(collection_name=COLLECTION_NAME, points=batch)
        print(f"  → Batch {start//batch_size + 1}/{(len(all_points)-1)//batch_size + 1} envoyé")

    print(f"  ✓ Ads Performance : {len(all_points)} points insérés")


# ============================================================
# 7. GOOGLE TRENDS — tendances par secteur
# ============================================================
def seed_google_trends():
    """Indexe les tendances Google Trends algériennes par secteur"""
    filepath = os.path.join(os.path.dirname(__file__), "data", "google_trends_all.json")

    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    points = []
    i = 0

    if isinstance(data, dict):
        for secteur, tendances in data.items():
            if isinstance(tendances, dict):
                mots_cles = list(tendances.keys())[:10]
                valeurs = [f"{k}: {v}" for k, v in list(tendances.items())[:10]]
                texte = (
                    f"Tendances Google Algérie — Secteur : {secteur} — "
                    f"Mots-clés populaires : {', '.join(mots_cles)} — "
                    f"Données : {', '.join(valeurs)}"
                )
            else:
                texte = f"Tendances Google Algérie — Secteur : {secteur} — Données : {str(tendances)[:300]}"

            vector = embedder.encode(texte).tolist()
            points.append(PointStruct(
                id=5000 + i,
                vector=vector,
                payload={
                    "texte": texte,
                    "categorie": "tendances_marche",
                    "secteur": secteur,
                }
            ))
            i += 1
    elif isinstance(data, list):
        for item in data[:50]:
            texte = f"Tendances Google Algérie — {str(item)[:400]}"
            vector = embedder.encode(texte).tolist()
            points.append(PointStruct(
                id=5000 + i,
                vector=vector,
                payload={
                    "texte": texte,
                    "categorie": "tendances_marche",
                }
            ))
            i += 1

    if points:
        client.upsert(collection_name=COLLECTION_NAME, points=points)
        print(f"  ✓ Google Trends : {len(points)} points insérés")
    else:
        print("  ⚠️ Aucun point Google Trends indexé")


# ============================================================
# 8. DARIJA SENTIMENT — phrases marketing positives
# ============================================================
def seed_darija_sentiment():
    """Indexe les phrases Darija avec sentiment"""
    filepath = os.path.join(os.path.dirname(__file__), "data", "msac_darija_sentiment.json")

    with open(filepath, "r", encoding="utf-8") as f:
        raw = json.load(f)

    data = raw.get("data", [])

    all_points = []
    count = 0
    for item in data:
        if count >= 200:
            break

        if isinstance(item, dict):
            texte_darija = item.get("text", item.get("sentence", item.get("texte", str(item)[:200])))
            sentiment = item.get("label", item.get("sentiment", "neutre"))
        else:
            texte_darija = str(item)[:200]
            sentiment = "neutre"

        if str(sentiment).lower() in ["positive", "positif", "pos", "1"]:
            texte = f"Expression Darija algérienne — Sentiment : positif — Phrase : {texte_darija}"
            vector = embedder.encode(texte).tolist()
            all_points.append(PointStruct(
                id=6000 + count,
                vector=vector,
                payload={
                    "texte": texte,
                    "categorie": "darija_lexique",
                    "sentiment": "positif",
                    "phrase_darija": texte_darija,
                }
            ))
            count += 1

    if all_points:
        batch_size = 50
        for start in range(0, len(all_points), batch_size):
            batch = all_points[start:start + batch_size]
            client.upsert(collection_name=COLLECTION_NAME, points=batch)
        print(f"  ✓ Darija Sentiment : {len(all_points)} points insérés")
    else:
        if data:
            print(f"  ⚠️ Structure item exemple : {data[0]}")
        else:
            print("  ⚠️ Aucune donnée trouvée dans la clé 'data'")


# ============================================================
# 9. CONTENT TEMPLATES — templates par plateforme
# ============================================================
def seed_content_templates():
    """Indexe les templates de contenu par plateforme"""
    filepath = os.path.join(os.path.dirname(__file__), "data", "platform_content_templates.json")

    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    points = []
    i = 0

    if isinstance(data, dict):
        for plateforme, templates in data.items():
            if isinstance(templates, dict):
                for format_type, details in templates.items():
                    texte = (
                        f"Template de contenu — Plateforme : {plateforme} — "
                        f"Format : {format_type} — "
                        f"Détails : {str(details)[:400]}"
                    )
                    vector = embedder.encode(texte).tolist()
                    points.append(PointStruct(
                        id=7000 + i,
                        vector=vector,
                        payload={
                            "texte": texte,
                            "categorie": "content_templates",
                            "plateforme": plateforme,
                            "format": format_type,
                        }
                    ))
                    i += 1
            elif isinstance(templates, list):
                for template in templates[:5]:
                    texte = (
                        f"Template de contenu — Plateforme : {plateforme} — "
                        f"Structure : {str(template)[:400]}"
                    )
                    vector = embedder.encode(texte).tolist()
                    points.append(PointStruct(
                        id=7000 + i,
                        vector=vector,
                        payload={
                            "texte": texte,
                            "categorie": "content_templates",
                            "plateforme": plateforme,
                        }
                    ))
                    i += 1
    elif isinstance(data, list):
        for item in data[:30]:
            texte = f"Template de contenu — {str(item)[:400]}"
            vector = embedder.encode(texte).tolist()
            points.append(PointStruct(
                id=7000 + i,
                vector=vector,
                payload={
                    "texte": texte,
                    "categorie": "content_templates",
                }
            ))
            i += 1

    if points:
        client.upsert(collection_name=COLLECTION_NAME, points=points)
        print(f"  ✓ Content Templates : {len(points)} points insérés")
    else:
        print("  ⚠️ Aucun point content_templates indexé")


# ============================================================
# MAIN
# ============================================================
def seed_all():
    print("🚀 Démarrage du seed Qdrant...")
    print("📊 1/7 — World Bank (macro économie)...")
    seed_world_bank()
    print("📱 2/7 — DataReportal (comportement digital)...")
    seed_datareportal()
    print("🗣️  3/7 — Darija Lexicon (expressions marketing)...")
    seed_darija_lexicon()
    print("📋 4/7 — Campagnes réelles (dataset)...")
    seed_campaigns()
    print("📈 5/7 — Social Engagement...")
    seed_social_engagement()
    print("📣 6/7 — Ads Performance...")
    seed_ads_performance()
    print("🔍 7/7 — Google Trends + Darija Sentiment + Content Templates...")
    seed_google_trends()
    seed_darija_sentiment()
    seed_content_templates()

    total = client.count(collection_name=COLLECTION_NAME).count
    print(f"✅ Seed terminé !")
    print(f"📦 Total dans Qdrant : {total} points")


if __name__ == "__main__":
    seed_all()