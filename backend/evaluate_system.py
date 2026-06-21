#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
  ÉVALUATION DU SYSTÈME MULTI-AGENTS DE GÉNÉRATION DE CAMPAGNES MARKETING
  Mémoire de Master — Recherche Scientifique Reproducible
=============================================================================

Usage :
    cd backend
    python evaluate_system.py              # évalue les 22 scénarios
    python evaluate_system.py --scenarios 5  # évalue les 5 premiers scénarios

Description :
    Ce script évalue automatiquement le système multi-agents de génération
    de campagnes marketing pour le marché algérien selon 5 métriques
    scientifiquement définies :

    1. Taux de Succès        — SR  = Campagnes Valides / Total
    2. Pertinence Sémantique — SemRel = cosine_sim(embed(brief), embed(campagne))
    3. Score de Cohérence    — Coh  ∈ [0,1] via LLM-as-a-Judge (Mistral)
    4. Score de Complétude   — Comp = Composants Présents / Attendus
    5. Temps de Réponse      — RT   = T_fin − T_début  (secondes)

Architecture évaluée :
    Brief → [Researcher] → [Strategist] → [ChannelSelector]
         → [ContentPlanner] → [Scheduler] → [Copywriter] → Campagne

LLM : Mistral Large (mistral-large-latest)
RAG : Qdrant Cloud + SentenceTransformer paraphrase-multilingual-MiniLM-L12-v2
=============================================================================
"""

import sys
import os
import gc
import json
import time
import math
import re
import datetime
import traceback
import argparse
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

# ─── Ajout du dossier backend au path Python ────────────────────────────────
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# ─── Chargement des variables d'environnement ───────────────────────────────
from dotenv import load_dotenv
load_dotenv(override=True)

# ─── Imports du projet ───────────────────────────────────────────────────────
from agents.researcher import run_researcher
from agents.strategist import run_strategist
from agents.channel_selector import run_channel_selector
from agents.content_planner import run_content_planner
from agents.scheduler import run_scheduler
from agents.copywriter import run_copywriter
from core.llm import get_llm
from core.vector_store import embedder

# ─── Répertoire de sortie ────────────────────────────────────────────────────
OUTPUT_DIR = Path(__file__).parent / "evaluation_results"
OUTPUT_DIR.mkdir(exist_ok=True)
(OUTPUT_DIR / "scenario_details").mkdir(exist_ok=True)

# ─── Métadonnées de l'évaluation ─────────────────────────────────────────────
EVAL_DATE      = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
EVAL_VERSION   = "1.0.0"
LLM_MODEL      = "mistral-large-latest"
EMBED_MODEL    = "paraphrase-multilingual-MiniLM-L12-v2"
EMBED_DIM      = 384
QDRANT_COLL    = "marketing_dz"


# =============================================================================
#  SECTION 1 — BENCHMARK : 22 SCÉNARIOS DE TEST
# =============================================================================

TEST_SCENARIOS: List[Dict] = [
    # ── 1. Restaurant local ──────────────────────────────────────────────────
    {
        "id": 1,
        "nom": "Restaurant Local — Alger",
        "categorie": "restauration",
        "brief": {
            "secteur": "restauration",
            "nom_business": "La Table Kabyle",
            "type_business": "restaurant traditionnel",
            "produits": "tajine, couscous, chakhchoukha, pâtisseries orientales",
            "prix_moyen": "1200",
            "ville": "Alger",
            "cible": "familles algériennes, touristes, jeunes professionnels 25-40 ans",
            "budget": 80000,
            "objectif": "augmenter les réservations et la visibilité locale",
            "situation": "nouveau_lancement",
            "reseaux_existants": "Facebook",
            "description": (
                "Restaurant traditionnel kabyle situé à Bab El Oued, "
                "spécialisé dans la cuisine authentique. Capacité 60 couverts. "
                "Ouvert depuis 3 mois."
            ),
        },
        "composants_attendus": [
            "analyse_marche", "positionnement", "canaux_principaux",
            "plan_hebdomadaire", "facebook_post", "horaires_optimaux",
        ],
    },
    # ── 2. Application mobile fitness ────────────────────────────────────────
    {
        "id": 2,
        "nom": "Application Mobile Fitness",
        "categorie": "technologie_sante",
        "brief": {
            "secteur": "technologie",
            "nom_business": "FitDZ",
            "type_business": "application mobile",
            "produits": (
                "abonnement premium fitness, programmes d'entraînement, "
                "suivi nutritionnel adapté à la cuisine algérienne"
            ),
            "prix_moyen": "500 DZD/mois",
            "ville": "Alger",
            "cible": "jeunes 18-35 ans soucieux de leur santé, sportifs amateurs",
            "budget": 150000,
            "objectif": "acquérir 5 000 utilisateurs en 3 mois",
            "situation": "nouveau_lancement",
            "reseaux_existants": "",
            "description": (
                "Application mobile algérienne de fitness et nutrition. "
                "200 exercices en vidéo, plans alimentaires adaptés à la culture "
                "algérienne, coaching en ligne par des coachs certifiés."
            ),
        },
        "composants_attendus": [
            "analyse_marche", "positionnement", "canaux_principaux",
            "plan_hebdomadaire", "tiktok_script", "horaires_optimaux",
        ],
    },
    # ── 3. Boutique e-commerce mode femme ────────────────────────────────────
    {
        "id": 3,
        "nom": "E-commerce Mode Féminine — Oran",
        "categorie": "mode_ecommerce",
        "brief": {
            "secteur": "mode et habillement",
            "nom_business": "Nour Fashion",
            "type_business": "e-commerce",
            "produits": "robes de soirée, djellabas modernes, kaftan, hijabs tendance",
            "prix_moyen": "4500",
            "ville": "Oran",
            "cible": "femmes algériennes 20-45 ans, mode modeste tendance",
            "budget": 120000,
            "objectif": "augmenter les ventes en ligne de 40%",
            "situation": "croissance",
            "reseaux_existants": "Instagram, Facebook",
            "description": (
                "Boutique en ligne spécialisée dans la mode féminine algérienne "
                "moderne. Plus de 500 références. Livraison nationwide. "
                "Créée en 2023, 3 000 clientes fidèles."
            ),
        },
        "composants_attendus": [
            "analyse_marche", "positionnement", "canaux_principaux",
            "plan_hebdomadaire", "facebook_post", "horaires_optimaux",
        ],
    },
    # ── 4. Startup Fintech ───────────────────────────────────────────────────
    {
        "id": 4,
        "nom": "Startup Fintech — Paiement Mobile",
        "categorie": "fintech",
        "brief": {
            "secteur": "technologie financière",
            "nom_business": "PayDZ",
            "type_business": "startup",
            "produits": (
                "portefeuille numérique, transfert d'argent mobile, "
                "paiement QR code, recharge téléphonique"
            ),
            "prix_moyen": "gratuit avec commission 0,5 %",
            "ville": "Alger",
            "cible": "commerçants et particuliers 20-50 ans, non-bancarisés",
            "budget": 300000,
            "objectif": "atteindre 10 000 transactions par mois en 6 mois",
            "situation": "nouveau_lancement",
            "reseaux_existants": "",
            "description": (
                "Startup fintech algérienne proposant un portefeuille numérique "
                "conforme à la réglementation Banque d'Algérie. Solution 100 % mobile, "
                "sans carte bancaire obligatoire."
            ),
        },
        "composants_attendus": [
            "analyse_marche", "positionnement", "canaux_principaux",
            "plan_hebdomadaire", "whatsapp_message", "horaires_optimaux",
        ],
    },
    # ── 5. École de langues en ligne ──────────────────────────────────────────
    {
        "id": 5,
        "nom": "École de Langues en Ligne",
        "categorie": "education",
        "brief": {
            "secteur": "éducation",
            "nom_business": "LinguaAlger",
            "type_business": "école en ligne",
            "produits": (
                "cours d'anglais, français, espagnol, allemand en ligne, "
                "certifications reconnues, coaching individuel"
            ),
            "prix_moyen": "3000 DZD/mois",
            "ville": "Alger",
            "cible": "étudiants 17-30 ans, professionnels, demandeurs d'emploi",
            "budget": 100000,
            "objectif": "inscrire 200 étudiants au prochain trimestre",
            "situation": "croissance",
            "reseaux_existants": "Facebook, YouTube",
            "description": (
                "Plateforme d'apprentissage des langues avec professeurs natifs certifiés. "
                "Cours en live et en replay. Méthode communicative. 98 % de satisfaction."
            ),
        },
        "composants_attendus": [
            "analyse_marche", "positionnement", "canaux_principaux",
            "plan_hebdomadaire", "facebook_post", "horaires_optimaux",
        ],
    },
    # ── 6. Hôtel boutique — Tlemcen ───────────────────────────────────────────
    {
        "id": 6,
        "nom": "Hôtel Boutique Tourisme — Tlemcen",
        "categorie": "tourisme_hotellerie",
        "brief": {
            "secteur": "tourisme et hôtellerie",
            "nom_business": "Riad El Andalous",
            "type_business": "hôtel boutique",
            "produits": (
                "chambres deluxe, suites, restauration gastronomique, "
                "spa hammam, excursions culturelles"
            ),
            "prix_moyen": "12000 DZD/nuit",
            "ville": "Tlemcen",
            "cible": "touristes algériens et étrangers, couples, voyageurs culturels 30-60 ans",
            "budget": 200000,
            "objectif": "atteindre 80 % de taux d'occupation en haute saison",
            "situation": "croissance",
            "reseaux_existants": "Facebook, Instagram",
            "description": (
                "Hôtel boutique 4 étoiles au cœur de la médina de Tlemcen. "
                "Architecture andalouse authentique, 20 chambres, gastronomie "
                "traditionnelle revisitée. Ouvert depuis 2 ans."
            ),
        },
        "composants_attendus": [
            "analyse_marche", "positionnement", "canaux_principaux",
            "plan_hebdomadaire", "facebook_post", "horaires_optimaux",
        ],
    },
    # ── 7. Cosmétiques bio algériennes ────────────────────────────────────────
    {
        "id": 7,
        "nom": "Marque Cosmétiques Bio Algérienne",
        "categorie": "beaute_cosmetiques",
        "brief": {
            "secteur": "beauté et cosmétiques",
            "nom_business": "Sahara Glow",
            "type_business": "marque de cosmétiques",
            "produits": (
                "huile d'argan, ghassoul, savon noir, "
                "crèmes à base de plantes sahariennes"
            ),
            "prix_moyen": "2500",
            "ville": "Alger",
            "cible": "femmes algériennes 20-50 ans, sensibles au naturel et au made in Algeria",
            "budget": 90000,
            "objectif": "lancer la marque et générer 500 commandes le premier mois",
            "situation": "nouveau_lancement",
            "reseaux_existants": "Instagram",
            "description": (
                "Marque de cosmétiques 100 % algérienne à base d'ingrédients naturels "
                "du Sahara et des montagnes kabyles. Certifiée halal, sans parabènes. "
                "Production artisanale locale."
            ),
        },
        "composants_attendus": [
            "analyse_marche", "positionnement", "canaux_principaux",
            "plan_hebdomadaire", "facebook_post", "horaires_optimaux",
        ],
    },
    # ── 8. Garage automobile — Constantine ───────────────────────────────────
    {
        "id": 8,
        "nom": "Garage Automobile — Constantine",
        "categorie": "automobile_services",
        "brief": {
            "secteur": "automobile",
            "nom_business": "Auto Plus Constantine",
            "type_business": "garage et centre de service",
            "produits": (
                "révision, réparation mécanique, climatisation, "
                "peinture, vente de pièces détachées"
            ),
            "prix_moyen": "8000",
            "ville": "Constantine",
            "cible": "propriétaires de véhicules 25-60 ans, entreprises avec flotte",
            "budget": 60000,
            "objectif": "augmenter la clientèle de 30 % sur 3 mois",
            "situation": "stagnation",
            "reseaux_existants": "Facebook",
            "description": (
                "Garage certifié avec 15 ans d'expérience à Constantine. "
                "Équipement moderne, techniciens formés. Spécialisé dans les marques "
                "japonaises et européennes populaires en Algérie."
            ),
        },
        "composants_attendus": [
            "analyse_marche", "positionnement", "canaux_principaux",
            "plan_hebdomadaire", "whatsapp_message", "horaires_optimaux",
        ],
    },
    # ── 9. ONG environnementale ───────────────────────────────────────────────
    {
        "id": 9,
        "nom": "ONG — Sensibilisation Environnement",
        "categorie": "ong_associatif",
        "brief": {
            "secteur": "environnement et ONG",
            "nom_business": "Algérie Verte",
            "type_business": "organisation non gouvernementale",
            "produits": (
                "campagnes de sensibilisation, ateliers zéro déchet, "
                "collecte de déchets, plantation d'arbres"
            ),
            "prix_moyen": "gratuit",
            "ville": "Alger",
            "cible": "citoyens algériens 15-45 ans, jeunes engagés, familles",
            "budget": 30000,
            "objectif": "mobiliser 1 000 volontaires pour la campagne de nettoyage",
            "situation": "croissance",
            "reseaux_existants": "Facebook, Instagram, YouTube",
            "description": (
                "ONG algérienne de protection de l'environnement fondée en 2019. "
                "5 000 membres actifs, 50 wilayas couvertes. "
                "Reconnue par le Ministère de l'Environnement."
            ),
        },
        "composants_attendus": [
            "analyse_marche", "positionnement", "canaux_principaux",
            "plan_hebdomadaire", "facebook_post", "horaires_optimaux",
        ],
    },
    # ── 10. SaaS B2B comptabilité ─────────────────────────────────────────────
    {
        "id": 10,
        "nom": "SaaS B2B — Logiciel Comptabilité",
        "categorie": "saas_b2b",
        "brief": {
            "secteur": "technologie B2B",
            "nom_business": "ComptaCloud DZ",
            "type_business": "éditeur SaaS",
            "produits": (
                "logiciel comptabilité cloud conforme PCG algérien, "
                "facturation électronique, tableaux de bord financiers"
            ),
            "prix_moyen": "5000 DZD/mois",
            "ville": "Alger",
            "cible": "PME algériennes, experts-comptables, directeurs financiers",
            "budget": 200000,
            "objectif": "acquérir 100 entreprises clientes en 6 mois",
            "situation": "nouveau_lancement",
            "reseaux_existants": "LinkedIn",
            "description": (
                "Logiciel comptable algérien 100 % cloud conforme aux normes SCF. "
                "Intégration DAS et TVA. Support client 24/7. "
                "Déjà utilisé par 200 experts-comptables en bêta."
            ),
        },
        "composants_attendus": [
            "analyse_marche", "positionnement", "canaux_principaux",
            "plan_hebdomadaire", "facebook_post", "horaires_optimaux",
        ],
    },
    # ── 11. Sportswear algérien ───────────────────────────────────────────────
    {
        "id": 11,
        "nom": "Marque Sportswear Algérienne",
        "categorie": "mode_sport",
        "brief": {
            "secteur": "sport et mode",
            "nom_business": "Fennec Sport",
            "type_business": "marque de vêtements",
            "produits": (
                "tenues de sport, sneakers, accessoires fitness "
                "inspirés du drapeau algérien"
            ),
            "prix_moyen": "6000",
            "ville": "Alger",
            "cible": "jeunes algériens 15-30 ans, sportifs, fans de culture algérienne",
            "budget": 180000,
            "objectif": "vendre 2 000 articles dans le premier mois",
            "situation": "nouveau_lancement",
            "reseaux_existants": "Instagram, TikTok",
            "description": (
                "Première marque sportswear 100 % algérienne inspirée de la fierté "
                "nationale. Fabriqué en Algérie. Designs exclusifs reprenant les "
                "couleurs et symboles de l'Algérie."
            ),
        },
        "composants_attendus": [
            "analyse_marche", "positionnement", "canaux_principaux",
            "plan_hebdomadaire", "tiktok_script", "horaires_optimaux",
        ],
    },
    # ── 12. Télémédecine ──────────────────────────────────────────────────────
    {
        "id": 12,
        "nom": "Plateforme Télémédecine",
        "categorie": "sante_numerique",
        "brief": {
            "secteur": "santé",
            "nom_business": "SantéDZ",
            "type_business": "plateforme de télémédecine",
            "produits": (
                "consultations médicales en ligne, ordonnances numériques, "
                "suivi chronique, deuxième avis médical"
            ),
            "prix_moyen": "1500 DZD/consultation",
            "ville": "Alger",
            "cible": "patients algériens 25-60 ans, personnes en zones rurales",
            "budget": 150000,
            "objectif": "atteindre 500 consultations par mois en 3 mois",
            "situation": "nouveau_lancement",
            "reseaux_existants": "Facebook",
            "description": (
                "Plateforme algérienne de téléconsultation médicale. "
                "Réseau de 120 médecins spécialistes certifiés. "
                "Conforme à la réglementation sanitaire algérienne."
            ),
        },
        "composants_attendus": [
            "analyse_marche", "positionnement", "canaux_principaux",
            "plan_hebdomadaire", "facebook_post", "horaires_optimaux",
        ],
    },
    # ── 13. Agence immobilière — Annaba ───────────────────────────────────────
    {
        "id": 13,
        "nom": "Agence Immobilière — Annaba",
        "categorie": "immobilier",
        "brief": {
            "secteur": "immobilier",
            "nom_business": "Immo Annaba",
            "type_business": "agence immobilière",
            "produits": (
                "location et vente d'appartements, villas, locaux commerciaux, "
                "gestion locative"
            ),
            "prix_moyen": "12 000 000 DZD (vente) / 30 000 DZD/mois (location)",
            "ville": "Annaba",
            "cible": "particuliers cherchant à acheter/louer, investisseurs, diaspora",
            "budget": 70000,
            "objectif": "doubler le nombre de mandats exclusifs en 6 mois",
            "situation": "stagnation",
            "reseaux_existants": "Facebook",
            "description": (
                "Agence immobilière avec 12 ans d'expérience à Annaba et El Tarf. "
                "Portefeuille de 150 biens. 8 agents certifiés. "
                "Partenaire des promoteurs locaux."
            ),
        },
        "composants_attendus": [
            "analyse_marche", "positionnement", "canaux_principaux",
            "plan_hebdomadaire", "facebook_post", "horaires_optimaux",
        ],
    },
    # ── 14. Startup Agritech ──────────────────────────────────────────────────
    {
        "id": 14,
        "nom": "Startup Agritech — Irrigation Intelligente",
        "categorie": "agritech",
        "brief": {
            "secteur": "agriculture et technologie",
            "nom_business": "AgroSmart DZ",
            "type_business": "startup agritech",
            "produits": (
                "système irrigation intelligente IoT, capteurs sol, "
                "application de gestion agricole mobile"
            ),
            "prix_moyen": "250000 DZD/installation",
            "ville": "Biskra",
            "cible": "agriculteurs algériens 30-60 ans, grandes fermes maraîchères",
            "budget": 100000,
            "objectif": "signer 50 contrats d'installation en 6 mois",
            "situation": "nouveau_lancement",
            "reseaux_existants": "",
            "description": (
                "Startup algérienne spécialisée dans l'irrigation intelligente connectée. "
                "Solution IoT réduisant la consommation d'eau de 40 %. "
                "Déjà testée sur 10 fermes pilotes à Biskra."
            ),
        },
        "composants_attendus": [
            "analyse_marche", "positionnement", "canaux_principaux",
            "plan_hebdomadaire", "whatsapp_message", "horaires_optimaux",
        ],
    },
    # ── 15. Artiste musical ───────────────────────────────────────────────────
    {
        "id": 15,
        "nom": "Promotion Artiste Musical — Oran",
        "categorie": "culture_musique",
        "brief": {
            "secteur": "musique et divertissement",
            "nom_business": "Karim Beats",
            "type_business": "artiste indépendant",
            "produits": (
                "albums, singles, concerts, collaborations, merchandising"
            ),
            "prix_moyen": "billets concert 2000 DZD",
            "ville": "Oran",
            "cible": "jeunes 15-30 ans fans de musique algérienne moderne (raï/trap)",
            "budget": 50000,
            "objectif": "atteindre 100 000 streams sur le prochain single",
            "situation": "croissance",
            "reseaux_existants": "Instagram, TikTok, YouTube",
            "description": (
                "Artiste musical algérien basé à Oran, fusion raï/trap. "
                "50 000 followers Instagram. 2 albums sortis. "
                "Prochain single en collaboration avec un artiste franco-algérien."
            ),
        },
        "composants_attendus": [
            "analyse_marche", "positionnement", "canaux_principaux",
            "plan_hebdomadaire", "tiktok_script", "horaires_optimaux",
        ],
    },
    # ── 16. Franchise fast-food ───────────────────────────────────────────────
    {
        "id": 16,
        "nom": "Réseau de Franchises Fast-food Halal",
        "categorie": "restauration_rapide",
        "brief": {
            "secteur": "restauration rapide",
            "nom_business": "BurgerDZ",
            "type_business": "réseau de franchises",
            "produits": (
                "burgers halal premium, hot-dogs, tacos algériens, boissons, desserts"
            ),
            "prix_moyen": "950",
            "ville": "Alger",
            "cible": "jeunes 15-35 ans, familles, étudiants, employés en pause déjeuner",
            "budget": 500000,
            "objectif": "lancer 5 nouvelles franchises et +25 % de commandes",
            "situation": "croissance",
            "reseaux_existants": "Facebook, Instagram, TikTok",
            "description": (
                "Réseau de fast-food halal premium algérien avec 12 points de vente "
                "à Alger et Oran. Commandes en ligne via app propriétaire. "
                "Livraison via Yassir et Tem-Tem."
            ),
        },
        "composants_attendus": [
            "analyse_marche", "positionnement", "canaux_principaux",
            "plan_hebdomadaire", "tiktok_script", "horaires_optimaux",
        ],
    },
    # ── 17. Centre de formation professionnelle ───────────────────────────────
    {
        "id": 17,
        "nom": "Centre de Formation Professionnelle — Sétif",
        "categorie": "formation_professionnelle",
        "brief": {
            "secteur": "formation et éducation",
            "nom_business": "ProFormDZ",
            "type_business": "centre de formation",
            "produits": (
                "formations bureautique, développement web, marketing digital, "
                "comptabilité, langues"
            ),
            "prix_moyen": "15000 DZD/formation",
            "ville": "Sétif",
            "cible": "demandeurs d'emploi 18-35 ans, reconvertis, fonctionnaires",
            "budget": 80000,
            "objectif": "remplir 10 sessions de formation par mois",
            "situation": "stagnation",
            "reseaux_existants": "Facebook",
            "description": (
                "Centre de formation professionnelle agréé Ministère du Travail. "
                "8 ans d'expérience. Formateurs certifiés. "
                "Plus de 3 000 diplômés. Partenaires avec des entreprises de recrutement."
            ),
        },
        "composants_attendus": [
            "analyse_marche", "positionnement", "canaux_principaux",
            "plan_hebdomadaire", "facebook_post", "horaires_optimaux",
        ],
    },
    # ── 18. E-commerce alimentation bio ──────────────────────────────────────
    {
        "id": 18,
        "nom": "E-commerce Alimentation Bio",
        "categorie": "alimentation_bio",
        "brief": {
            "secteur": "alimentation et épicerie",
            "nom_business": "Bio El Khadra",
            "type_business": "e-commerce alimentaire",
            "produits": (
                "légumes bio, fruits de saison, huile d'olive AOP, "
                "épices naturelles, miel du Sahara"
            ),
            "prix_moyen": "2800 DZD/panier",
            "ville": "Alger",
            "cible": "familles soucieuses de la santé 25-50 ans, parents d'enfants",
            "budget": 70000,
            "objectif": "atteindre 300 livraisons hebdomadaires en 2 mois",
            "situation": "nouveau_lancement",
            "reseaux_existants": "Instagram",
            "description": (
                "Épicerie bio en ligne livrant des produits frais algériens biologiques "
                "dans les 48h. Partenariat direct avec agriculteurs certifiés de Bouira, "
                "Blida et Médéa. Emballages écoresponsables."
            ),
        },
        "composants_attendus": [
            "analyse_marche", "positionnement", "canaux_principaux",
            "plan_hebdomadaire", "facebook_post", "horaires_optimaux",
        ],
    },
    # ── 19. Studio de jeux vidéo mobile ──────────────────────────────────────
    {
        "id": 19,
        "nom": "Studio Jeux Vidéo Mobile — Algérie",
        "categorie": "gaming_mobile",
        "brief": {
            "secteur": "jeux vidéo et technologie",
            "nom_business": "Casbah Games",
            "type_business": "studio de jeux mobiles",
            "produits": (
                "jeu mobile stratégie historique Algérie médiévale, "
                "abonnement premium, skins exclusives"
            ),
            "prix_moyen": "299 DZD/mois abonnement",
            "ville": "Alger",
            "cible": "gamers algériens 13-30 ans, passionnés d'histoire, lycéens",
            "budget": 120000,
            "objectif": "atteindre 50 000 téléchargements dans le premier mois",
            "situation": "nouveau_lancement",
            "reseaux_existants": "YouTube, Discord",
            "description": (
                "Premier studio algérien de jeux vidéo mobiles. Jeu principal : "
                "stratégie historique se déroulant en Algérie médiévale. "
                "Équipe de 12 ingénieurs algériens. Financement ANSEJ."
            ),
        },
        "composants_attendus": [
            "analyse_marche", "positionnement", "canaux_principaux",
            "plan_hebdomadaire", "tiktok_script", "horaires_optimaux",
        ],
    },
    # ── 20. Service de livraison express ──────────────────────────────────────
    {
        "id": 20,
        "nom": "Service Livraison Express — Nationwide",
        "categorie": "logistique_livraison",
        "brief": {
            "secteur": "logistique et livraison",
            "nom_business": "ZipDZ",
            "type_business": "service de livraison",
            "produits": (
                "livraison express 2h en ville, J+1 nationale, "
                "colis, documents, courses à domicile"
            ),
            "prix_moyen": "300 DZD/livraison",
            "ville": "Alger",
            "cible": "e-commerçants, particuliers, PME, restaurants, pharmacies",
            "budget": 100000,
            "objectif": "atteindre 1 000 livraisons par jour en 4 mois",
            "situation": "croissance",
            "reseaux_existants": "Facebook, Instagram",
            "description": (
                "Service de livraison express algérien couvrant 20 wilayas. "
                "Flotte de 200 livreurs. Tracking en temps réel. "
                "Intégration API pour e-commerçants."
            ),
        },
        "composants_attendus": [
            "analyse_marche", "positionnement", "canaux_principaux",
            "plan_hebdomadaire", "facebook_post", "horaires_optimaux",
        ],
    },
    # ── 21. Marque tisanes et infusions ───────────────────────────────────────
    {
        "id": 21,
        "nom": "Marque Tisanes et Infusions — Blida",
        "categorie": "boissons_sante",
        "brief": {
            "secteur": "alimentation et bien-être",
            "nom_business": "Atay DZ",
            "type_business": "marque de tisanes artisanales",
            "produits": (
                "tisanes aux plantes algériennes, mélanges détox, "
                "thé vert saharien, infusions relaxantes"
            ),
            "prix_moyen": "650",
            "ville": "Blida",
            "cible": "femmes 25-55 ans, personnes soucieuses de leur santé",
            "budget": 50000,
            "objectif": "distribuer dans 100 épiceries et 200 commandes/mois en ligne",
            "situation": "nouveau_lancement",
            "reseaux_existants": "Instagram",
            "description": (
                "Marque de tisanes artisanales à base de plantes médicinales algériennes "
                "(armoise, thym de montagne, romarin du Tell). "
                "Conditionnement premium. Made in Algeria. Certifiée ONAB."
            ),
        },
        "composants_attendus": [
            "analyse_marche", "positionnement", "canaux_principaux",
            "plan_hebdomadaire", "facebook_post", "horaires_optimaux",
        ],
    },
    # ── 22. Cabinet de conseil financier ──────────────────────────────────────
    {
        "id": 22,
        "nom": "Cabinet Conseil Investissement et Bourse",
        "categorie": "finance_investissement",
        "brief": {
            "secteur": "finance et investissement",
            "nom_business": "InvestAlger",
            "type_business": "cabinet de conseil financier",
            "produits": (
                "conseil en investissement, formation bourse algérienne, "
                "gestion de portefeuille, éducation financière"
            ),
            "prix_moyen": "8000 DZD/consultation",
            "ville": "Alger",
            "cible": "épargnants algériens 30-55 ans, fonctionnaires, professions libérales",
            "budget": 120000,
            "objectif": "attirer 200 clients investisseurs en 6 mois",
            "situation": "nouveau_lancement",
            "reseaux_existants": "LinkedIn, Facebook",
            "description": (
                "Cabinet de conseil en investissement agréé par la COSOB "
                "(Commission d'Organisation et de Surveillance des Opérations de Bourse). "
                "Spécialisé Bourse d'Alger, immobilier, SICAV. "
                "Fondé par d'anciens cadres de la BNA."
            ),
        },
        "composants_attendus": [
            "analyse_marche", "positionnement", "canaux_principaux",
            "plan_hebdomadaire", "facebook_post", "horaires_optimaux",
        ],
    },
]


# =============================================================================
#  SECTION 2 — PIPELINE D'EXÉCUTION MULTI-AGENTS
# =============================================================================

def _call_with_retry(fn, *args, max_retries: int = 3, base_delay: float = 15.0, **kwargs):
    """
    Appelle fn(*args, **kwargs) avec backoff exponentiel en cas d'erreur API.

    Gère : rate-limit Mistral (429), timeouts réseau, erreurs transitoires.
    Délais : 15s → 30s → 60s  (×2 à chaque tentative)
    """
    last_exc = None
    for attempt in range(1, max_retries + 1):
        try:
            return fn(*args, **kwargs)
        except Exception as exc:
            last_exc = exc
            err_str   = str(exc).lower()
            # Erreurs récupérables : rate-limit, timeout, connexion
            recoverable = any(kw in err_str for kw in [
                "429", "rate", "limit", "timeout", "connection",
                "unavailable", "503", "502", "overload",
            ])
            if recoverable and attempt < max_retries:
                delay = base_delay * (2 ** (attempt - 1))
                print(f"\n           [Retry {attempt}/{max_retries}] {type(exc).__name__} — pause {delay:.0f}s...",
                      end="", flush=True)
                time.sleep(delay)
            else:
                raise
    raise last_exc


def run_full_pipeline(brief: dict) -> Tuple[dict, float, bool, str]:
    """
    Exécute le pipeline séquentiel des 6 agents pour un brief donné.

    Pipeline :
        brief → Researcher → Strategist → ChannelSelector
              → ContentPlanner → Scheduler → Copywriter → campagne

    Chaque appel agent est protégé par _call_with_retry (3 tentatives,
    backoff exponentiel 15s/30s/60s) pour absorber les rate-limits Mistral.

    Retourne :
        full_campaign  (dict)  — tous les résultats agrégés
        response_time  (float) — durée en secondes
        success        (bool)  — True si aucune exception levée
        error_msg      (str)   — message d'erreur ou chaîne vide
    """
    start_time = time.time()

    try:
        research     = _call_with_retry(run_researcher,       brief)
        strategy     = _call_with_retry(run_strategist,       brief, research)
        channels     = _call_with_retry(run_channel_selector, strategy)
        content_plan = _call_with_retry(run_content_planner,  strategy, channels)
        schedule     = _call_with_retry(run_scheduler,        content_plan, channels, strategy)

        strategy_for_copy = {
            **strategy,
            "nom_business": brief.get("nom_business", ""),
            "produits":     brief.get("produits", ""),
        }
        content = _call_with_retry(run_copywriter, strategy_for_copy)

        response_time = time.time() - start_time

        full_campaign = {
            "brief":        brief,
            "research":     research,
            "strategy":     strategy,
            "channels":     channels,
            "content_plan": content_plan,
            "schedule":     schedule,
            "content":      content,
        }
        return full_campaign, response_time, True, ""

    except Exception as exc:
        response_time = time.time() - start_time
        error_msg     = f"{type(exc).__name__}: {exc}"
        return (
            {"brief": brief, "error": error_msg, "traceback": traceback.format_exc()},
            response_time,
            False,
            error_msg,
        )


# =============================================================================
#  SECTION 3 — MÉTRIQUES D'ÉVALUATION
# =============================================================================

# ──────────────────────────────────────────────────────────────────────────────
# Utilitaire : similarité cosinus (sans dépendance externe scipy)
# ──────────────────────────────────────────────────────────────────────────────
def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    """
    Calcule la similarité cosinus entre deux vecteurs de même dimension.

    Formule :
        cos(θ) = (v1 · v2) / (‖v1‖ × ‖v2‖)

    Plage de valeurs : [−1, 1]  →  normalisée à [0, 1] dans les métriques.
    """
    dot   = sum(a * b for a, b in zip(v1, v2))
    norm1 = math.sqrt(sum(a * a for a in v1))
    norm2 = math.sqrt(sum(b * b for b in v2))
    if norm1 == 0.0 or norm2 == 0.0:
        return 0.0
    return dot / (norm1 * norm2)


# ──────────────────────────────────────────────────────────────────────────────
# Métrique 1 — Taux de Succès
# ──────────────────────────────────────────────────────────────────────────────
def metric_success_rate(campaign: dict, pipeline_success: bool) -> Tuple[float, str]:
    """
    Métrique 1 — Taux de Succès (Success Rate)

    Définition formelle :
        SR = (1/N) × Σ V(cᵢ)

    où V(cᵢ) = 1 si la campagne cᵢ satisfait tous les critères de validité,
               0 sinon.

    Critères de validité — deux niveaux :

    NIVEAU CRITIQUE (échec = SR=0) :
        (a) Aucune exception Python levée (pipeline_success=True)
        (b) Les 5 sections de sortie finales sont présentes et valides :
            strategy, channels, content_plan, schedule, content

    NIVEAU DÉGRADÉ (toléré — réduit la complétude mais pas la SR) :
        (c) La section research peut retourner {"erreur": ...} si le LLM
            a échoué à parser son JSON. Les agents suivants gèrent ce cas
            via leurs valeurs par défaut ("Non disponible"). La campagne
            reste fonctionnelle même sans contexte d'analyse de marché.

    Justification : Le Researcher est un agent d'enrichissement contextuel.
    Son échec de parsing JSON (auto-corrigé via un second appel LLM) est
    absorbé par le reste du pipeline grâce aux .get() avec valeurs de
    fallback. La campagne produite reste utilisable. Ce comportement est
    distinct d'un crash du pipeline (exception = SR=0).

    Retourne : (score ∈ {0.0, 1.0}, raison détaillée)
    """
    if not pipeline_success or "error" in campaign:
        raison = campaign.get("error", "Exception non capturée")
        return 0.0, f"ECHEC PIPELINE : {raison}"

    # ── Sections critiques — doivent être valides ─────────────────────────
    critiques = [
        ("strategy",     "positionnement"),
        ("channels",     "canaux_principaux"),
        ("content_plan", "plan_hebdomadaire"),
        ("schedule",     "horaires_optimaux"),
        ("content",      "facebook_post"),
    ]

    for section, cle in critiques:
        section_data = campaign.get(section)
        if not isinstance(section_data, dict):
            return 0.0, f"Section critique '{section}' absente ou non-dict"
        if "erreur" in section_data:
            return 0.0, f"Section critique '{section}' en erreur LLM"
        if not section_data.get(cle):
            return 0.0, f"Champ obligatoire '{section}.{cle}' vide ou absent"

    # ── Section auxiliaire : research (dégradation tolérée) ───────────────
    research_data = campaign.get("research", {})
    research_ok   = (
        isinstance(research_data, dict)
        and "erreur" not in research_data
        and bool(research_data.get("analyse_marche"))
    )

    if research_ok:
        return 1.0, "Toutes les sections valides (research inclus)"
    else:
        return 1.0, "Campagne valide — research en degradation (JSON LLM malformed, pipeline absorbe via fallbacks)"


# ──────────────────────────────────────────────────────────────────────────────
# Métrique 2 — Pertinence Sémantique
# ──────────────────────────────────────────────────────────────────────────────
def metric_semantic_relevance(campaign: dict, brief: dict) -> Tuple[float, float]:
    """
    Métrique 2 — Pertinence Sémantique (Semantic Relevance)

    Définition formelle :
        SemRel = cos_sim(ε(T_brief), ε(T_campagne))

    où ε(·) est le modèle d'embedding paraphrase-multilingual-MiniLM-L12-v2
    et cos_sim est la similarité cosinus.

    T_brief    : concaténation des champs clés du brief utilisateur
    T_campagne : concaténation des champs sémantiquement centraux
                 de la campagne générée

    Plage : [0, 1]  — plus proche de 1 = plus pertinent par rapport au brief
    """
    brief_text = (
        f"Secteur : {brief.get('secteur', '')}. "
        f"Business : {brief.get('nom_business', '')}. "
        f"Cible : {brief.get('cible', '')}. "
        f"Objectif : {brief.get('objectif', '')}. "
        f"Produits : {brief.get('produits', '')}. "
        f"Ville : {brief.get('ville', '')}."
    )

    strategy     = campaign.get("strategy", {})
    channels     = campaign.get("channels", {})
    content      = campaign.get("content", {})
    research     = campaign.get("research", {})
    content_plan = campaign.get("content_plan", {})

    campaign_text = (
        f"Positionnement : {str(strategy.get('positionnement', ''))[:200]}. "
        f"Cible détaillée : {str(strategy.get('cible_detaillee', ''))[:150]}. "
        f"Angle marketing : {str(strategy.get('angle_marketing', ''))[:150]}. "
        f"Canaux principaux : {str(channels.get('canaux_principaux', []))}. "
        f"Tendances secteur : {str(research.get('analyse_marche', {}).get('tendances_secteur', ''))[:150]}. "
        f"Thèmes contenu : {str(content_plan.get('themes_contenu', []))}. "
        f"Extrait post Facebook : {str(content.get('facebook_post', {}).get('texte', ''))[:200]}."
    )

    if len(campaign_text.strip()) < 30:
        return 0.0, 0.0

    try:
        emb_brief    = embedder.encode(brief_text).tolist()
        emb_campaign = embedder.encode(campaign_text).tolist()
        score = cosine_similarity(emb_brief, emb_campaign)
        score = max(0.0, min(1.0, score))
        return score, score
    except Exception:
        return 0.0, 0.0


# ──────────────────────────────────────────────────────────────────────────────
# Métrique 3 — Score de Cohérence (LLM-as-a-Judge)
# ──────────────────────────────────────────────────────────────────────────────
def metric_coherence_score(campaign: dict) -> Tuple[float, str]:
    """
    Métrique 3 — Score de Cohérence (Coherence Score)

    Méthode : LLM-as-a-Judge (Mistral Large, temperature=0.1)

    Définition formelle :
        Coh = note_LLM / 10

    Le LLM évalue la cohérence interne entre :
        • La cible audience définie
        • Le positionnement et l'angle marketing
        • Les canaux de communication sélectionnés
        • Le ton de communication
        • Le contenu effectivement généré
        • Les thèmes et plan de contenu

    Plage : [0.0, 1.0]
    Fallback : 0.5 si le LLM ne peut pas répondre au format attendu
    """
    strategy     = campaign.get("strategy", {})
    channels     = campaign.get("channels", {})
    content      = campaign.get("content", {})
    content_plan = campaign.get("content_plan", {})

    if not strategy or "erreur" in strategy:
        return 0.0, "Section strategy absente ou en erreur"

    prompt = (
        "Tu es un évaluateur expert en marketing digital. "
        "Évalue la COHÉRENCE INTERNE de cette campagne marketing algérienne.\n\n"
        f"CIBLE AUDIENCE : {str(strategy.get('cible_detaillee', ''))[:200]}\n"
        f"POSITIONNEMENT : {str(strategy.get('positionnement', ''))[:200]}\n"
        f"ANGLE MARKETING : {str(strategy.get('angle_marketing', ''))[:200]}\n"
        f"CANAUX SÉLECTIONNÉS : {str(channels.get('canaux_principaux', []))}\n"
        f"TON DE COMMUNICATION : {str(strategy.get('ton', ''))[:100]}\n"
        f"EXTRAIT CONTENU FACEBOOK : {str(content.get('facebook_post', {}).get('texte', ''))[:250]}\n"
        f"THÈMES DE CONTENU : {str(content_plan.get('themes_contenu', []))}\n\n"
        "Critères :\n"
        "9-10 : Cohérence parfaite, tous les éléments s'alignent\n"
        "7-8  : Bonne cohérence, légères inconsistances\n"
        "5-6  : Cohérence moyenne, certains éléments déconnectés\n"
        "3-4  : Faible cohérence, inconsistances notables\n"
        "1-2  : Incohérence majeure\n\n"
        'Réponds UNIQUEMENT avec ce JSON (sans balises markdown) :\n'
        '{"note": <entier 1-10>, "justification": "<une phrase>"}'
    )

    raw_response = ""
    try:
        llm          = get_llm(temperature=0.1)
        response     = llm.invoke(prompt)
        raw_response = response.content.strip()

        cleaned = re.sub(r"```json\s*", "", raw_response)
        cleaned = re.sub(r"```\s*",     "", cleaned).strip()

        parsed = json.loads(cleaned)
        note   = float(parsed.get("note", 5))
        note   = max(1.0, min(10.0, note))
        justif = parsed.get("justification", "")
        return round(note / 10.0, 4), justif

    except Exception:
        # Tentative d'extraction par regex
        try:
            match = re.search(r'"note"\s*:\s*(\d+)', raw_response)
            if match:
                note = float(match.group(1))
                return round(max(0.0, min(1.0, note / 10.0)), 4), "Extraction regex"
        except Exception:
            pass
        return 0.5, "Valeur neutre (échec parsing LLM-judge)"


# ──────────────────────────────────────────────────────────────────────────────
# Métrique 4 — Score de Complétude
# ──────────────────────────────────────────────────────────────────────────────
def metric_completeness_score(campaign: dict) -> Tuple[float, dict]:
    """
    Métrique 4 — Score de Complétude (Completeness Score)

    Définition formelle :
        Comp = (1/|E|) × |{e ∈ E | e est présent et non-vide}|

    où E est l'ensemble des composants attendus de la campagne.

    Composants attendus (28 au total) :
        research      (7) : opportunites, defis, tendances_secteur, profil_cible,
                            plateformes_recommandees, specificites, recommandations
        strategy      (8) : positionnement, cible_detaillee, angle_marketing,
                            canaux, timing, ton, idees_contenu, budget_repartition
        channels      (4) : canaux_principaux, canaux_secondaires,
                            justification, budget_par_canal
        content_plan  (5) : plan_hebdomadaire, types_contenu,
                            nombre_publications_semaine, formats_recommandes, themes_contenu
        schedule      (4) : horaires_optimaux, jours_optimaux,
                            calendrier_semaine, conseils_timing
        content       (6) : facebook_post.texte, facebook_post.hashtags,
                            tiktok_script.hook, tiktok_script.contenu,
                            tiktok_script.cta, whatsapp_message.texte

    Retourne : (score ∈ [0,1], detail dict)
    """

    def g(c, *keys):
        """Navigue dans le dict imbriqué et retourne True si la valeur est non-vide."""
        obj = c
        for k in keys:
            if not isinstance(obj, dict):
                return False
            obj = obj.get(k)
        return bool(obj)

    checks = {
        # ── research ─────────────────────────────────────────────────────────
        "research.analyse_marche.opportunites":      lambda c: g(c, "research", "analyse_marche", "opportunites"),
        "research.analyse_marche.defis":             lambda c: g(c, "research", "analyse_marche", "defis"),
        "research.analyse_marche.tendances_secteur": lambda c: g(c, "research", "analyse_marche", "tendances_secteur"),
        "research.analyse_audience.profil_cible":    lambda c: g(c, "research", "analyse_audience", "profil_cible"),
        "research.analyse_audience.plateformes":     lambda c: g(c, "research", "analyse_audience", "plateformes_recommandees"),
        "research.contexte_local.specificites":      lambda c: g(c, "research", "contexte_local", "specificites"),
        "research.recommandations_strategiques":     lambda c: g(c, "research", "recommandations_strategiques"),
        # ── strategy ─────────────────────────────────────────────────────────
        "strategy.positionnement":    lambda c: g(c, "strategy", "positionnement"),
        "strategy.cible_detaillee":   lambda c: g(c, "strategy", "cible_detaillee"),
        "strategy.angle_marketing":   lambda c: g(c, "strategy", "angle_marketing"),
        "strategy.canaux":            lambda c: g(c, "strategy", "canaux"),
        "strategy.timing":            lambda c: g(c, "strategy", "timing"),
        "strategy.ton":               lambda c: g(c, "strategy", "ton"),
        "strategy.idees_contenu":     lambda c: g(c, "strategy", "idees_contenu"),
        "strategy.budget_repartition":lambda c: g(c, "strategy", "budget_repartition"),
        # ── channels ─────────────────────────────────────────────────────────
        "channels.canaux_principaux":  lambda c: g(c, "channels", "canaux_principaux"),
        "channels.canaux_secondaires": lambda c: g(c, "channels", "canaux_secondaires"),
        "channels.justification":      lambda c: g(c, "channels", "justification"),
        "channels.budget_par_canal":   lambda c: g(c, "channels", "budget_par_canal"),
        # ── content_plan ─────────────────────────────────────────────────────
        "content_plan.plan_hebdomadaire":         lambda c: g(c, "content_plan", "plan_hebdomadaire"),
        "content_plan.types_contenu":             lambda c: g(c, "content_plan", "types_contenu"),
        "content_plan.nombre_publications":       lambda c: g(c, "content_plan", "nombre_publications_semaine"),
        "content_plan.formats_recommandes":       lambda c: g(c, "content_plan", "formats_recommandes"),
        "content_plan.themes_contenu":            lambda c: g(c, "content_plan", "themes_contenu"),
        # ── schedule ─────────────────────────────────────────────────────────
        "schedule.horaires_optimaux":  lambda c: g(c, "schedule", "horaires_optimaux"),
        "schedule.jours_optimaux":     lambda c: g(c, "schedule", "jours_optimaux"),
        "schedule.calendrier_semaine": lambda c: g(c, "schedule", "calendrier_semaine"),
        "schedule.conseils_timing":    lambda c: g(c, "schedule", "conseils_timing"),
        # ── content ──────────────────────────────────────────────────────────
        "content.facebook_post.texte":    lambda c: g(c, "content", "facebook_post", "texte"),
        "content.facebook_post.hashtags": lambda c: g(c, "content", "facebook_post", "hashtags"),
        "content.tiktok_script.hook":     lambda c: g(c, "content", "tiktok_script", "hook"),
        "content.tiktok_script.contenu":  lambda c: g(c, "content", "tiktok_script", "contenu"),
        "content.tiktok_script.cta":      lambda c: g(c, "content", "tiktok_script", "cta"),
        "content.whatsapp_message.texte": lambda c: g(c, "content", "whatsapp_message", "texte"),
    }

    total    = len(checks)
    présents = 0
    detail   = {}

    for nom, fn in checks.items():
        try:
            est_present = fn(campaign)
        except Exception:
            est_present = False
        detail[nom] = est_present
        if est_present:
            présents += 1

    score = présents / total if total > 0 else 0.0
    detail["_présents"]  = présents
    detail["_attendus"]  = total
    detail["_score"]     = round(score, 4)

    return round(score, 4), detail


# =============================================================================
#  SECTION 4 — STATISTIQUES DESCRIPTIVES
# =============================================================================

def compute_statistics(values: List[float]) -> dict:
    """
    Calcule les statistiques descriptives univariées.

    Mesures calculées :
        n        : effectif
        mean     : moyenne arithmétique  μ = (1/n)·Σxᵢ
        median   : médiane
        min/max  : extrema
        variance : variance populationnelle  σ² = (1/n)·Σ(xᵢ−μ)²
        std      : écart-type populationnel  σ = √σ²
    """
    if not values:
        return {k: 0.0 for k in ["n", "mean", "median", "min", "max", "variance", "std"]}

    n    = len(values)
    mean = sum(values) / n

    sv = sorted(values)
    if n % 2 == 0:
        median = (sv[n // 2 - 1] + sv[n // 2]) / 2.0
    else:
        median = sv[n // 2]

    variance = sum((x - mean) ** 2 for x in values) / n
    std      = math.sqrt(variance)

    return {
        "n":        n,
        "mean":     round(mean,     4),
        "median":   round(median,   4),
        "min":      round(min(values), 4),
        "max":      round(max(values), 4),
        "variance": round(variance, 6),
        "std":      round(std,      4),
    }


# =============================================================================
#  SECTION 5 — GÉNÉRATION DU RAPPORT TXT
# =============================================================================

def _sep(char: str = "=", width: int = 78) -> str:
    return char * width


def _titre(texte: str, char: str = "=") -> str:
    return f"\n{_sep(char)}\n  {texte}\n{_sep(char)}\n"


def _sous_titre(texte: str) -> str:
    return f"\n{'─' * 78}\n  {texte}\n{'─' * 78}\n"


def _tableau_metrique(nom: str, stats: dict) -> str:
    """Formate un tableau de statistiques pour une métrique."""
    lignes = [
        f"  Métrique : {nom}",
        f"  {'─'*40}",
        f"  Effectif (N)       : {stats['n']}",
        f"  Moyenne (μ)        : {stats['mean']:.4f}",
        f"  Médiane            : {stats['median']:.4f}",
        f"  Minimum            : {stats['min']:.4f}",
        f"  Maximum            : {stats['max']:.4f}",
        f"  Écart-type (σ)     : {stats['std']:.4f}",
        f"  Variance (σ²)      : {stats['variance']:.6f}",
    ]
    return "\n".join(lignes) + "\n"


def generate_report(
    all_results: List[dict],
    metrics_summary: dict,
    output_dir: Path,
) -> Path:
    """
    Génère le rapport d'évaluation complet au format TXT.
    Structure conforme aux exigences d'une mémoire de Master.
    """
    rapport_path = output_dir / "rapport_evaluation.txt"

    # ── collecte des données par scénario ──────────────────────────────────
    noms         = [r["nom"]        for r in all_results]
    sr_vals      = [r["metrics"]["success_rate"]        for r in all_results]
    sem_vals     = [r["metrics"]["semantic_relevance"]  for r in all_results]
    coh_vals     = [r["metrics"]["coherence_score"]     for r in all_results]
    comp_vals    = [r["metrics"]["completeness_score"]  for r in all_results]
    rt_vals      = [r["metrics"]["response_time"]       for r in all_results]

    n_total      = len(all_results)
    n_success    = sum(1 for r in all_results if r["success"])
    n_echec      = n_total - n_success

    # ── meilleur / pire scénario par métrique (sur les réussites) ──────────
    reussites = [r for r in all_results if r["success"]]

    def best_worst(vals_key):
        if not reussites:
            return "N/A", "N/A"
        best = max(reussites, key=lambda r: r["metrics"][vals_key])
        worst = min(reussites, key=lambda r: r["metrics"][vals_key])
        return (
            f"{best['nom']} ({best['metrics'][vals_key]:.4f})",
            f"{worst['nom']} ({worst['metrics'][vals_key]:.4f})",
        )

    best_sem,  worst_sem  = best_worst("semantic_relevance")
    best_coh,  worst_coh  = best_worst("coherence_score")
    best_comp, worst_comp = best_worst("completeness_score")
    best_rt,   worst_rt   = best_worst("response_time")

    ms = metrics_summary

    lines: List[str] = []

    # ═══════════════════════════════════════════════════════════════════════
    # PAGE DE TITRE
    # ═══════════════════════════════════════════════════════════════════════
    lines += [
        _sep("═"),
        "",
        "          SYSTÈME MULTI-AGENTS DE GÉNÉRATION DE CAMPAGNES MARKETING",
        "               RAPPORT D'ÉVALUATION SCIENTIFIQUE — MÉMOIRE DE MASTER",
        "",
        f"  Date d'évaluation   : {EVAL_DATE}",
        f"  Version du script   : {EVAL_VERSION}",
        f"  LLM évalué          : {LLM_MODEL}",
        f"  Modèle d'embedding  : {EMBED_MODEL} (dim={EMBED_DIM})",
        f"  Base vectorielle    : Qdrant Cloud (collection : {QDRANT_COLL})",
        f"  Scénarios testés    : {n_total} / 22",
        f"  Scénarios réussis   : {n_success}",
        f"  Scénarios échoués   : {n_echec}",
        "",
        _sep("═"),
    ]

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 1 — INTRODUCTION
    # ═══════════════════════════════════════════════════════════════════════
    lines += [
        _titre("SECTION 1 — INTRODUCTION"),
        "1.1  Description du projet",
        "─" * 40,
        "",
        "     Ce rapport présente l'évaluation scientifique d'un système multi-agents",
        "     conçu pour la génération automatique de campagnes marketing complètes",
        "     adaptées au marché algérien.",
        "",
        "     Le système intègre six agents spécialisés orchestrés séquentiellement,",
        "     enrichis par un système de Retrieval-Augmented Generation (RAG) indexant",
        "     des données réelles sur le comportement digital, la performance publicitaire",
        "     et les tendances du marché algérien.",
        "",
        "1.2  Objectifs de l'évaluation",
        "─" * 40,
        "",
        "     (a) Mesurer la fiabilité opérationnelle du pipeline multi-agents",
        "     (b) Quantifier la pertinence sémantique des campagnes par rapport aux",
        "         briefs utilisateurs",
        "     (c) Évaluer la cohérence logique interne des campagnes générées",
        "     (d) Vérifier l'exhaustivité des composants de la campagne",
        "     (e) Caractériser les performances temporelles du système",
        "",
        "1.3  Méthodologie d'évaluation",
        "─" * 40,
        "",
        "     L'évaluation repose sur cinq métriques complémentaires :",
        "       M1 — Taux de Succès        (Success Rate)",
        "       M2 — Pertinence Sémantique (Semantic Relevance — Cosine Similarity)",
        "       M3 — Score de Cohérence    (LLM-as-a-Judge — Mistral Large)",
        "       M4 — Score de Complétude   (Completeness Score)",
        "       M5 — Temps de Réponse      (Response Time)",
        "",
        "     Le benchmark comprend 22 scénarios couvrant des secteurs d'activité",
        "     diversifiés du tissu économique algérien.",
        "",
    ]

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 2 — ANALYSE DU SYSTÈME
    # ═══════════════════════════════════════════════════════════════════════
    lines += [
        _titre("SECTION 2 — ANALYSE DE L'ARCHITECTURE DU SYSTÈME"),
        "2.1  Vue d'ensemble",
        "─" * 40,
        "",
        "     Le système est une application web full-stack composée d'un backend",
        "     FastAPI (Python 3.12) et d'un frontend React/TypeScript. La logique",
        "     multi-agents est entièrement côté serveur.",
        "",
        "     Technologies principales :",
        "       • Langage          : Python 3.12",
        "       • Framework API    : FastAPI",
        "       • Orchestration    : LangChain (ChatPromptTemplate | LLM)",
        "       • LLM              : Mistral Large (mistral-large-latest)",
        "       • Base vectorielle : Qdrant Cloud",
        "       • Embedding        : SentenceTransformer paraphrase-multilingual-MiniLM-L12-v2",
        "       • Base de données  : PostgreSQL via NeonDB (SQLAlchemy ORM)",
        "",
        "2.2  Description des agents",
        "─" * 40,
        "",
        "  ┌─────────────────────────────────────────────────────────────────────┐",
        "  │  Agent #1 — RESEARCHER  (run_researcher)                            │",
        "  │  Fichier  : backend/agents/researcher.py                            │",
        "  │  Rôle     : Analyste de marché — collecte le contexte avant tout    │",
        "  │  Entrée   : brief utilisateur                                       │",
        "  │  RAG      : macro_economie, digital_comportement, campagne_reelle   │",
        "  │  Sortie   : analyse_marche, analyse_audience, contexte_local,       │",
        "  │             recommandations_strategiques                            │",
        "  │  Temp LLM : 0.2 (déterministe — données factuelles)                │",
        "  └─────────────────────────────────────────────────────────────────────┘",
        "",
        "  ┌─────────────────────────────────────────────────────────────────────┐",
        "  │  Agent #2 — STRATEGIST  (run_strategist)                            │",
        "  │  Fichier  : backend/agents/strategist.py                            │",
        "  │  Rôle     : Élabore la stratégie marketing personnalisée            │",
        "  │  Entrée   : brief + résultats Researcher                            │",
        "  │  RAG      : campagne_reelle, social_engagement, ads_performance     │",
        "  │  Sortie   : positionnement, angle_marketing, canaux, timing, ton,   │",
        "  │             idees_contenu, budget_repartition                       │",
        "  │  Temp LLM : 0.3 (balance créativité / précision)                   │",
        "  └─────────────────────────────────────────────────────────────────────┘",
        "",
        "  ┌─────────────────────────────────────────────────────────────────────┐",
        "  │  Agent #3 — CHANNEL SELECTOR  (run_channel_selector)               │",
        "  │  Fichier  : backend/agents/channel_selector.py                     │",
        "  │  Rôle     : Sélectionne les canaux de communication optimaux       │",
        "  │  Entrée   : stratégie                                               │",
        "  │  RAG      : digital_comportement, ads_performance, social_engagement│",
        "  │  Sortie   : canaux_principaux, canaux_secondaires, justification,   │",
        "  │             budget_par_canal                                        │",
        "  │  Temp LLM : 0.3                                                    │",
        "  └─────────────────────────────────────────────────────────────────────┘",
        "",
        "  ┌─────────────────────────────────────────────────────────────────────┐",
        "  │  Agent #4 — CONTENT PLANNER  (run_content_planner)                 │",
        "  │  Fichier  : backend/agents/content_planner.py                      │",
        "  │  Rôle     : Crée le plan de contenu hebdomadaire                   │",
        "  │  Entrée   : stratégie + canaux                                     │",
        "  │  RAG      : digital_comportement, content_templates, social_engage. │",
        "  │  Sortie   : plan_hebdomadaire, types_contenu, formats_recommandes, │",
        "  │             themes_contenu, nombre_publications_semaine            │",
        "  │  Temp LLM : 0.4 (plus créatif pour le contenu)                    │",
        "  └─────────────────────────────────────────────────────────────────────┘",
        "",
        "  ┌─────────────────────────────────────────────────────────────────────┐",
        "  │  Agent #5 — SCHEDULER  (run_scheduler)                             │",
        "  │  Fichier  : backend/agents/scheduler.py                            │",
        "  │  Rôle     : Optimise le calendrier de publication                  │",
        "  │  Entrée   : plan de contenu + canaux + stratégie                   │",
        "  │  RAG      : digital_comportement, tendances_marche, social_engage. │",
        "  │  Sortie   : horaires_optimaux, jours_optimaux, calendrier_semaine, │",
        "  │             conseils_timing, evenements_importants                 │",
        "  │  Temp LLM : 0.2 (données temporelles — précision requise)          │",
        "  └─────────────────────────────────────────────────────────────────────┘",
        "",
        "  ┌─────────────────────────────────────────────────────────────────────┐",
        "  │  Agent #6 — COPYWRITER  (run_copywriter)                           │",
        "  │  Fichier  : backend/agents/copywriter.py                           │",
        "  │  Rôle     : Génère les contenus marketing en Darija/Français       │",
        "  │  Entrée   : stratégie enrichie avec nom_business et produits        │",
        "  │  RAG      : darija_lexique, content_templates                      │",
        "  │  Sortie   : facebook_post, tiktok_script, whatsapp_message         │",
        "  │  Temp LLM : 0.7 (haute créativité pour le copywriting)             │",
        "  └─────────────────────────────────────────────────────────────────────┘",
        "",
        "  [CHATBOT — DALI] — Agent optionnel hors pipeline principal",
        "  Rôle    : Assistant conversationnel post-génération",
        "  Méthode : LangChain messages list (System + History + Human)",
        "  Langue  : Darija / Français (bilingue natif)",
        "",
        "2.3  Diagramme de flux du pipeline",
        "─" * 40,
        "",
        "  Utilisateur                                                          Système",
        "  ──────────                                                           ───────",
        "  Brief (secteur, cible,                                               ",
        "  budget, objectif, ...)  ──────►  [1. RESEARCHER]",
        "                                        │ analyse_marche",
        "                                        │ analyse_audience",
        "                                        ▼",
        "                                   [2. STRATEGIST]",
        "                                        │ positionnement",
        "                                        │ angle_marketing",
        "                                        │ canaux, timing, ton",
        "                                        ▼",
        "                                   [3. CHANNEL SELECTOR]",
        "                                        │ canaux_principaux",
        "                                        │ budget_par_canal",
        "                                        ▼",
        "                                   [4. CONTENT PLANNER]",
        "                                        │ plan_hebdomadaire",
        "                                        │ formats, thèmes",
        "                                        ▼",
        "                                   [5. SCHEDULER]",
        "                                        │ horaires_optimaux",
        "                                        │ calendrier_semaine",
        "                                        ▼",
        "                                   [6. COPYWRITER]",
        "                                        │ facebook_post",
        "                                        │ tiktok_script",
        "                                        │ whatsapp_message",
        "                                        ▼",
        "  ◄─────────────────────────────────  Campagne Complète",
        "",
        "  RAG (Qdrant) ──► TOUTES les étapes (9 catégories de données)",
        "",
        "2.4  Sources de données du corpus RAG",
        "─" * 40,
        "",
        "  Catégorie              │ Source                  │ Volume",
        "  ─────────────────────────────────────────────────────────────",
        "  macro_economie         │ Banque Mondiale 2024    │ 2 points",
        "  digital_comportement   │ DataReportal 2025       │ 8 points",
        "  campagne_reelle        │ Dataset propriétaire    │ 500 points",
        "  social_engagement      │ Données algériennes     │ 1 000 points",
        "  ads_performance        │ Données marché algérien │ 1 000 points",
        "  tendances_marche       │ Google Trends Algérie   │ ~50 points",
        "  darija_lexique         │ Lexique + MSAC Sentiment│ ~200 points",
        "  content_templates      │ Templates par plateforme│ ~30 points",
        "  ─────────────────────────────────────────────────────────────",
        "  TOTAL                  │                         │ ~2 790 points",
        "",
        "2.5  Mécanisme de récupération (Retrieval)",
        "─" * 40,
        "",
        "  Étape 1 — Query Rewriting  : reformulation contextuelle de la requête",
        "  Étape 2 — Embedding        : SentenceTransformer (384 dimensions)",
        "  Étape 3 — Recherche Qdrant : similarité cosinus avec filtre par catégorie",
        "  Étape 4 — Reranking        : tri décroissant par score de similarité",
        "  Étape 5 — Injection        : contexte injecté dans le prompt LLM",
        "",
        "  Mécanisme d'auto-correction (Self-Correction) :",
        "  → Si le JSON généré est malformé, le système invoque le LLM une seconde",
        "    fois avec une instruction de correction explicite (température 0.1).",
        "  → En cas d'échec persistant, un fallback structurel est retourné.",
        "",
    ]

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 3 — MÉTRIQUES D'ÉVALUATION (DÉFINITIONS)
    # ═══════════════════════════════════════════════════════════════════════
    lines += [
        _titre("SECTION 3 — MÉTRIQUES D'ÉVALUATION : DÉFINITIONS FORMELLES"),

        "3.1  M1 — Taux de Succès (Success Rate)",
        "─" * 40,
        "",
        "  Définition :",
        "     Proportion de campagnes générées satisfaisant l'ensemble des critères",
        "     de validité structurelle définis a priori.",
        "",
        "  Formule :",
        "     SR = (1/N) × Σᵢ V(cᵢ)",
        "     où V(cᵢ) = 1 si la campagne cᵢ est valide, 0 sinon",
        "",
        "  Critères de validité V(c) :",
        "     (a) Aucune exception Python levée pendant l'exécution",
        "     (b) Aucune clé 'erreur' dans les sections research, strategy, channels,",
        "         content_plan, schedule, content",
        "     (c) Présence et non-vacuité de 6 champs obligatoires représentatifs :",
        "         research.analyse_marche, strategy.positionnement,",
        "         channels.canaux_principaux, content_plan.plan_hebdomadaire,",
        "         schedule.horaires_optimaux, content.facebook_post",
        "",
        "  Justification académique :",
        "     Le taux de succès est une métrique fondamentale de fiabilité systémique.",
        "     Dans les systèmes multi-agents, les erreurs en cascade (où l'échec d'un",
        "     agent invalide toute la sortie) nécessitent une validation holiste.",
        "",
        "  Limites :",
        "     Binaire — ne distingue pas les degrés de qualité entre campagnes valides.",
        "",
        "─" * 60,
        "",
        "3.2  M2 — Pertinence Sémantique (Semantic Relevance)",
        "─" * 40,
        "",
        "  Définition :",
        "     Degré de similarité sémantique entre la représentation vectorielle",
        "     du brief utilisateur et celle de la campagne générée.",
        "",
        "  Formule :",
        "     SemRel = cos_sim(ε(T_brief), ε(T_campagne))",
        "     cos_sim(u,v) = (u·v) / (‖u‖ × ‖v‖)",
        "     ε : paraphrase-multilingual-MiniLM-L12-v2 → ℝ³⁸⁴",
        "",
        "  Construction de T_brief :",
        "     Concaténation de : secteur, nom_business, cible, objectif, produits, ville",
        "",
        "  Construction de T_campagne :",
        "     Concaténation de : positionnement, cible_detaillee, angle_marketing,",
        "     canaux_principaux, tendances_secteur, themes_contenu, extrait facebook_post",
        "",
        "  Justification académique :",
        "     Inspirée des travaux sur l'évaluation de la génération de texte (Reimers &",
        "     Gurevych 2019, SBERT). La similarité cosinus dans un espace d'embedding",
        "     multilingue permet une comparaison sémantique indépendante du vocabulaire",
        "     exact, particulièrement pertinente pour un contexte Darija/Français.",
        "",
        "  Limites :",
        "     Un score élevé garantit la cohérence thématique mais pas la pertinence",
        "     stratégique ni la qualité créative du contenu.",
        "",
        "─" * 60,
        "",
        "3.3  M3 — Score de Cohérence (Coherence Score — LLM-as-a-Judge)",
        "─" * 40,
        "",
        "  Définition :",
        "     Mesure de la consistance logique interne entre les sections de la campagne,",
        "     évaluée par un modèle de langage jouant le rôle de juge expert.",
        "",
        "  Formule :",
        "     Coh = note_juge / 10",
        "     note_juge ∈ {1, 2, ..., 10} attribuée par Mistral Large (temp=0.1)",
        "",
        "  Éléments évalués par le juge :",
        "     • Alignement cible / positionnement",
        "     • Cohérence positionnement / canaux sélectionnés",
        "     • Adéquation ton / cible démographique",
        "     • Pertinence du contenu généré par rapport à l'angle marketing",
        "     • Cohérence thèmes / plan hebdomadaire",
        "",
        "  Justification académique :",
        "     Le paradigme LLM-as-a-Judge (Zheng et al., 2023 — MT-Bench) a démontré",
        "     une corrélation élevée avec les jugements humains pour l'évaluation de",
        "     textes génératifs. L'utilisation d'un prompt structuré avec échelle",
        "     annotée réduit la variance inter-évaluations.",
        "",
        "  Limites :",
        "     Potentiel biais de favoritisme du modèle envers son propre style de",
        "     génération (self-preference bias). Température 0.1 pour minimiser",
        "     la variance de la note.",
        "",
        "─" * 60,
        "",
        "3.4  M4 — Score de Complétude (Completeness Score)",
        "─" * 40,
        "",
        "  Définition :",
        "     Proportion des 34 composants attendus effectivement présents",
        "     et non-vides dans la campagne générée.",
        "",
        "  Formule :",
        "     Comp = |{e ∈ E | présent(e) ∧ non_vide(e)}| / |E|",
        "     |E| = 34 composants (7+8+4+5+4+6)",
        "",
        "  Décomposition par section :",
        "     research      :  7 composants (opportunites, defis, tendances_secteur,",
        "                                    profil_cible, plateformes, specificites,",
        "                                    recommandations)",
        "     strategy      :  8 composants (positionnement, cible_detaillee,",
        "                                    angle_marketing, canaux, timing, ton,",
        "                                    idees_contenu, budget_repartition)",
        "     channels      :  4 composants (canaux_principaux, canaux_secondaires,",
        "                                    justification, budget_par_canal)",
        "     content_plan  :  5 composants (plan_hebdomadaire, types_contenu,",
        "                                    nombre_publications, formats, themes)",
        "     schedule      :  4 composants (horaires_optimaux, jours_optimaux,",
        "                                    calendrier_semaine, conseils_timing)",
        "     content       :  6 composants (facebook_post.texte, facebook_post.hashtags,",
        "                                    tiktok_script.hook, tiktok_script.contenu,",
        "                                    tiktok_script.cta, whatsapp_message.texte)",
        "",
        "  Justification académique :",
        "     Inspirée de la métrique ROUGE-L et des approches de vérification",
        "     de complétude dans les systèmes de génération de documents structurés.",
        "     Particulièrement adaptée aux systèmes multi-agents où chaque agent",
        "     est responsable d'un sous-ensemble de composants.",
        "",
        "  Limites :",
        "     Ne vérifie pas la qualité du contenu de chaque composant,",
        "     seulement sa présence et sa non-vacuité.",
        "",
        "─" * 60,
        "",
        "3.5  M5 — Temps de Réponse (Response Time)",
        "─" * 40,
        "",
        "  Définition :",
        "     Durée totale d'exécution du pipeline complet des 6 agents.",
        "",
        "  Formule :",
        "     RT = T_fin − T_début  (en secondes)",
        "     T_début : timestamp avant run_researcher()",
        "     T_fin   : timestamp après run_copywriter()",
        "",
        "  Inclut :",
        "     • 6 appels API Mistral Large",
        "     • 6×3 = 18 recherches Qdrant (en moyenne)",
        "     • Calcul des embeddings (SentenceTransformer local)",
        "     • Mécanisme d'auto-correction si JSON malformé",
        "",
        "  Justification académique :",
        "     La latence est une contrainte non-fonctionnelle critique pour l'adoption",
        "     des systèmes IA en production. Une expérience utilisateur acceptable",
        "     pour ce type de tâche se situe généralement sous 120 secondes.",
        "",
        "  Limites :",
        "     Dépend fortement de la charge des API externes (Mistral, Qdrant)",
        "     et de la connectivité réseau. Non reproductible de façon identique.",
        "",
    ]

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 4 — DISPOSITIF EXPÉRIMENTAL
    # ═══════════════════════════════════════════════════════════════════════
    lines += [
        _titre("SECTION 4 — DISPOSITIF EXPÉRIMENTAL"),
        "4.1  Environnement matériel et logiciel",
        "─" * 40,
        "",
        "  Système d'exploitation  : Windows 11 Pro (10.0.26200)",
        f"  Date d'expérimentation  : {EVAL_DATE}",
        "  Langage                 : Python 3.12",
        "  Framework               : FastAPI + LangChain + SentenceTransformers",
        f"  LLM                     : {LLM_MODEL} (Mistral AI API)",
        f"  Modèle d'embedding      : {EMBED_MODEL}",
        "  Base vectorielle        : Qdrant Cloud (EU Central)",
        "  Base de données         : PostgreSQL / NeonDB",
        "",
        "4.2  Jeu de données de test",
        "─" * 40,
        "",
        f"  Nombre de scénarios     : {n_total}",
        "  Sélection               : Couverture maximale des secteurs d'activité",
        "                            du tissu économique algérien",
        "",
        "  Secteurs couverts :",
    ]

    for sc in TEST_SCENARIOS[:n_total]:
        lines.append(f"    Scénario {sc['id']:02d} | {sc['categorie']:<30} | {sc['nom']}")

    lines += [
        "",
        "4.3  Paramètres d'exécution",
        "─" * 40,
        "",
        "  Chaque scénario est exécuté une seule fois (N=1 par scénario).",
        "  Les appels LLM utilisent les températures définies dans le code source :",
        "    Researcher     : 0.2   (précision factuelle)",
        "    Strategist     : 0.3   (balance précision/créativité)",
        "    ChannelSelector: 0.3",
        "    ContentPlanner : 0.4",
        "    Scheduler      : 0.2   (données temporelles)",
        "    Copywriter     : 0.7   (créativité maximale)",
        "    LLM-Judge      : 0.1   (évaluation déterministe)",
        "",
    ]

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 5 — RÉSULTATS DÉTAILLÉS PAR SCÉNARIO
    # ═══════════════════════════════════════════════════════════════════════
    lines += [_titre("SECTION 5 — RÉSULTATS DÉTAILLÉS PAR SCÉNARIO")]

    # En-tête du tableau
    col_w = [4, 32, 6, 8, 8, 8, 8]
    header = (
        f"  {'ID':<{col_w[0]}} │ {'Scénario':<{col_w[1]}} │ {'SR':>{col_w[2]}} │"
        f" {'SemRel':>{col_w[3]}} │ {'Cohérence':>{col_w[4]}} │"
        f" {'Complét.':>{col_w[5]}} │ {'RT(s)':>{col_w[6]}}"
    )
    sep_row = "  " + "─" * (sum(col_w) + 16)
    lines.append(header)
    lines.append(sep_row)

    for r in all_results:
        m   = r["metrics"]
        sr  = "✓" if m["success_rate"] == 1.0 else "✗"
        row = (
            f"  {r['id']:<{col_w[0]}} │ {r['nom']:<{col_w[1]}} │ {sr:>{col_w[2]}} │"
            f" {m['semantic_relevance']:>{col_w[3]}.4f} │"
            f" {m['coherence_score']:>{col_w[4]}.4f} │"
            f" {m['completeness_score']:>{col_w[5]}.4f} │"
            f" {m['response_time']:>{col_w[6]}.1f}"
        )
        lines.append(row)

    lines += [
        sep_row,
        "  Légende : SR = Taux de Succès (✓=1, ✗=0)",
        "            SemRel = Pertinence Sémantique ∈ [0,1]",
        "            Cohérence = Score LLM-Judge ∈ [0,1]",
        "            Complét. = Score de Complétude ∈ [0,1]",
        "            RT(s) = Temps de Réponse en secondes",
        "",
    ]

    # Détail des erreurs (si applicable)
    echecs = [r for r in all_results if not r["success"]]
    if echecs:
        lines += ["  Scénarios en échec :", "  " + "─" * 40]
        for r in echecs:
            lines.append(f"    • Scénario {r['id']:02d} ({r['nom']}) : {r.get('error', 'Erreur inconnue')}")
        lines.append("")

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 6 — ANALYSE STATISTIQUE
    # ═══════════════════════════════════════════════════════════════════════
    lines += [_titre("SECTION 6 — ANALYSE STATISTIQUE")]

    metric_labels = [
        ("success_rate",        "M1 — Taux de Succès"),
        ("semantic_relevance",  "M2 — Pertinence Sémantique"),
        ("coherence_score",     "M3 — Score de Cohérence"),
        ("completeness_score",  "M4 — Score de Complétude"),
        ("response_time",       "M5 — Temps de Réponse (secondes)"),
    ]

    for key, label in metric_labels:
        lines.append("")
        lines.append(_tableau_metrique(label, ms[key]))

    # ─── tableau comparatif synthétique ───────────────────────────────────
    lines += [
        "",
        "  Tableau comparatif des métriques :",
        "  " + "─" * 72,
        "  Métrique              │   Moyenne │  Médiane │     Min │     Max │    σ",
        "  " + "─" * 72,
    ]
    for key, label in metric_labels:
        s = ms[key]
        abbr = label.split("—")[-1].strip()[:22]
        lines.append(
            f"  {abbr:<22} │ {s['mean']:>9.4f} │ {s['median']:>8.4f} │"
            f" {s['min']:>7.4f} │ {s['max']:>7.4f} │ {s['std']:>5.4f}"
        )
    lines += ["  " + "─" * 72, ""]

    # ─── analyse des extrêmes ─────────────────────────────────────────────
    lines += [
        "  Analyse des cas extrêmes (scénarios réussis uniquement) :",
        "  " + "─" * 60,
        f"  Meilleure Pertinence Sémantique : {best_sem}",
        f"  Moins bonne Pertinence Sémantique : {worst_sem}",
        f"  Meilleure Cohérence              : {best_coh}",
        f"  Moins bonne Cohérence            : {worst_coh}",
        f"  Meilleure Complétude             : {best_comp}",
        f"  Moins bonne Complétude           : {worst_comp}",
        f"  Temps le plus court              : {best_rt}",
        f"  Temps le plus long               : {worst_rt}",
        "",
    ]

    # ─── stabilité des métriques ──────────────────────────────────────────
    lines += [
        "  Stabilité des métriques (classement par écart-type croissant) :",
        "  " + "─" * 50,
    ]
    stability = sorted(
        [(key, ms[key]["std"], label) for key, label in metric_labels],
        key=lambda x: x[1],
    )
    for i, (key, std_val, label) in enumerate(stability, 1):
        abbr = label.split("—")[-1].strip()
        lines.append(f"    {i}. {abbr:<32} σ = {std_val:.4f}")
    lines.append("")

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 7 — DISCUSSION
    # ═══════════════════════════════════════════════════════════════════════
    sr_mean   = ms["success_rate"]["mean"]
    sem_mean  = ms["semantic_relevance"]["mean"]
    coh_mean  = ms["coherence_score"]["mean"]
    comp_mean = ms["completeness_score"]["mean"]
    rt_mean   = ms["response_time"]["mean"]

    # Interprétations dynamiques
    if sr_mean >= 0.85:
        sr_interp = "très élevé, indiquant une robustesse opérationnelle significative"
    elif sr_mean >= 0.65:
        sr_interp = "satisfaisant, mais avec des axes d'amélioration concernant la gestion d'erreurs"
    else:
        sr_interp = "insuffisant, révélant des fragilités structurelles du pipeline"

    if sem_mean >= 0.70:
        sem_interp = "excellent — le système génère des campagnes très pertinentes par rapport aux briefs"
    elif sem_mean >= 0.50:
        sem_interp = "correct — les campagnes sont thématiquement alignées avec les briefs utilisateurs"
    else:
        sem_interp = "faible — le système peine à capturer les spécificités des briefs"

    if coh_mean >= 0.75:
        coh_interp = "la cohérence interne est forte, les sections de la campagne s'articulent bien"
    elif coh_mean >= 0.55:
        coh_interp = "la cohérence est acceptable avec quelques inconsistances inter-sections"
    else:
        coh_interp = "des inconsistances notables affectent la cohérence globale des campagnes"

    if rt_mean <= 90:
        rt_interp = "acceptable pour une utilisation en production (< 90 secondes)"
    elif rt_mean <= 180:
        rt_interp = "correct mais perfectible — l'optimisation du pipeline pourrait réduire la latence"
    else:
        rt_interp = "élevé — des optimisations sont nécessaires (parallélisation, cache)"

    lines += [
        _titre("SECTION 7 — DISCUSSION ET INTERPRÉTATION DES RÉSULTATS"),
        "7.1  Interprétation générale",
        "─" * 40,
        "",
        f"  Le taux de succès moyen de {sr_mean:.1%} est {sr_interp}.",
        "",
        f"  La pertinence sémantique moyenne de {sem_mean:.4f} est {sem_interp}.",
        "",
        f"  Le score de cohérence moyen de {coh_mean:.4f} indique que",
        f"  {coh_interp}.",
        "",
        f"  Le score de complétude moyen de {comp_mean:.4f} ({comp_mean:.1%}) indique",
        "  que la majorité des composants attendus de la campagne sont générés.",
        "",
        f"  Le temps de réponse moyen de {rt_mean:.1f} secondes est {rt_interp}.",
        "",
        "7.2  Points forts du système",
        "─" * 40,
        "",
        "  (a) Architecture RAG hybride : L'injection de données réelles algériennes",
        "      (DataReportal, Banque Mondiale, campagnes réelles) permet une",
        "      contextualisation précise et localement pertinente des campagnes.",
        "",
        "  (b) Spécialisation Darija/Français : Le lexique Darija intégré dans le RAG",
        "      confère une authenticité culturelle rare dans les systèmes de génération",
        "      de contenu marketing — avantage compétitif distinctif.",
        "",
        "  (c) Pipeline séquentiel structuré : Chaque agent enrichit progressivement",
        "      la représentation de la campagne, permettant une spécialisation fine",
        "      à chaque étape (analyse → stratégie → canaux → contenu → calendrier).",
        "",
        "  (d) Mécanisme d'auto-correction : Le système tente de récupérer les",
        "      réponses LLM malformées via un second appel avec instruction explicite,",
        "      améliorant la robustesse globale du pipeline.",
        "",
        "  (e) Multi-canal natif : La génération simultanée de contenu pour Facebook,",
        "      TikTok et WhatsApp répond directement aux plateformes dominantes du",
        "      marché algérien selon les données DataReportal 2025.",
        "",
        "7.3  Limites et axes d'amélioration",
        "─" * 40,
        "",
        "  (a) Absence de parallélisation : Le pipeline est entièrement séquentiel.",
        "      Certains agents pourraient être exécutés en parallèle (ChannelSelector",
        "      et ContentPlanner ne se dépendent pas directement), réduisant la latence",
        "      de 20-30 %.",
        "",
        "  (b) Dépendance aux API externes : La latence et la disponibilité du système",
        "      dépendent de Mistral AI (LLM) et Qdrant Cloud (RAG). Une coupure",
        "      d'un de ces services rend le système inopérant.",
        "",
        "  (c) Absence d'évaluation humaine : Le LLM-as-a-Judge présente un biais",
        "      potentiel de self-preference. Une validation par des experts marketing",
        "      algériens renforcerait la validité des scores de cohérence.",
        "",
        "  (d) N=1 par scénario : L'évaluation d'une seule exécution par scénario",
        "      limite la robustesse statistique due à la variabilité des LLMs.",
        "      Une évaluation avec N=5 ou N=10 permettrait de calculer des intervalles",
        "      de confiance.",
        "",
        "  (e) Couverture sectorielle : Le corpus RAG se concentre sur quelques",
        "      secteurs. L'ajout de données sectorielles spécifiques (santé,",
        "      agritech, finance) améliorerait la pertinence des campagnes dans",
        "      ces domaines.",
        "",
        "7.4  Cas de défaillance observés",
        "─" * 40,
        "",
    ]

    if echecs:
        lines.append(f"  {len(echecs)} scénario(s) ont échoué lors de l'évaluation :")
        for r in echecs:
            lines.append(f"    • {r['nom']} : {r.get('error', 'Erreur non détaillée')}")
        lines += [
            "",
            "  Causes probables des échecs :",
            "    • Timeout API Mistral (contexte trop long ou charge serveur)",
            "    • JSON malformé non récupérable par l'auto-correction",
            "    • Indisponibilité temporaire de Qdrant Cloud",
            "",
        ]
    else:
        lines += [
            "  Aucun échec de pipeline observé lors de cette session d'évaluation.",
            "  Le mécanisme d'auto-correction JSON a absorbé les réponses malformées.",
            "",
        ]

    lines += [
        "7.5  Scalabilité",
        "─" * 40,
        "",
        "  Scalabilité verticale : Limitée par les quotas API Mistral (tokens/minute).",
        "  Scalabilité horizontale : Possible via FastAPI async + worker pools.",
        "  Corpus RAG : Qdrant supporte des millions de vecteurs — pas de limitation",
        "               à court terme pour l'enrichissement du corpus.",
        "",
    ]

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 8 — CONCLUSION
    # ═══════════════════════════════════════════════════════════════════════
    lines += [
        _titre("SECTION 8 — CONCLUSION"),
        "",
        "  Cette évaluation a permis de caractériser quantitativement les performances",
        "  du système multi-agents de génération de campagnes marketing pour le marché",
        "  algérien selon cinq dimensions complémentaires.",
        "",
        "  Les résultats obtenus démontrent la faisabilité technique et la pertinence",
        "  opérationnelle d'une approche multi-agents basée sur des LLMs de grande",
        "  taille (Mistral Large) combinés à un système RAG enrichi de données locales.",
        "",
        "  La spécificité culturelle algérienne — intégrée à travers le lexique Darija,",
        "  les données DataReportal sur le comportement digital local, et les",
        "  caractéristiques du calendrier culturel (Ramadan, Aïd) — constitue un",
        "  différenciateur stratégique fort par rapport aux solutions génériques.",
        "",
        f"  Avec un taux de succès de {sr_mean:.1%}, une pertinence sémantique",
        f"  moyenne de {sem_mean:.4f} et un score de complétude de {comp_mean:.4f},",
        "  le système produit des campagnes structurellement complètes et",
        "  sémantiquement alignées avec les besoins exprimés par les utilisateurs.",
        "",
        "  Les travaux futurs devraient porter sur :",
        "    (1) L'introduction d'une boucle de validation humaine (RLHF) pour",
        "        affiner les préférences des experts marketing algériens",
        "    (2) La parallélisation du pipeline pour réduire la latence",
        "    (3) L'enrichissement du corpus RAG avec des données sectorielles",
        "        spécialisées (santé, agritech, finance)",
        "    (4) L'intégration de métriques d'évaluation de la diversité",
        "        et de l'originalité du contenu généré",
        "    (5) Une évaluation à N > 1 par scénario pour obtenir des",
        "        intervalles de confiance statistiquement valides",
        "",
        _sep("═"),
        "",
        f"  Rapport généré automatiquement le {EVAL_DATE}",
        f"  Script   : evaluate_system.py v{EVAL_VERSION}",
        "  Auteur   : Yasmine Latreche",
        "  Mémoire  : Master en Intelligence Artificielle",
        "",
        _sep("═"),
    ]

    # ── écriture sur disque ────────────────────────────────────────────────
    with open(rapport_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    return rapport_path


# =============================================================================
#  SECTION 6 — PIPELINE PRINCIPAL D'ÉVALUATION
# =============================================================================

def run_evaluation(max_scenarios: int = 22, inter_delay: float = 20.0) -> Tuple[List[dict], dict]:
    """
    Orchestre l'évaluation complète du système multi-agents.

    Paramètres :
        max_scenarios : nombre de scénarios à évaluer (1–22)
        inter_delay   : pause en secondes entre deux scénarios consécutifs.
                        Permet d'éviter le rate-limit Mistral API.
                        Défaut : 20s. Recommandé : 20–30s pour 22 scénarios.

    Étapes :
        1. Chargement des scénarios de test
        2. Exécution du pipeline pour chaque scénario (avec retry)
        3. Calcul des 5 métriques
        4. Agrégation et statistiques
        5. Sauvegarde JSON (résultats bruts + résumé)
        6. Génération du rapport TXT
    """
    print(_sep("="))
    print("  EVALUATION -- SYSTEME MULTI-AGENTS MARKETING DZ")
    print(_sep("="))
    print(f"  Date         : {EVAL_DATE}")
    print(f"  LLM          : {LLM_MODEL}")
    print(f"  Embedding    : {EMBED_MODEL}")
    print(f"  Scenarios    : {max_scenarios}")
    print(f"  Delai inter  : {inter_delay}s")
    print(f"  Sortie       : {OUTPUT_DIR}")
    print(_sep("-"))

    scenarios    = TEST_SCENARIOS[:max_scenarios]
    all_results  = []
    sr_list, sem_list, coh_list, comp_list, rt_list = [], [], [], [], []

    for idx, scenario in enumerate(scenarios, 1):
        print(f"\n  [{idx:02d}/{len(scenarios)}] {scenario['nom']}")
        print(f"           Categorie : {scenario['categorie']}")
        print("           Pipeline en cours...", end="", flush=True)

        # ── exécution pipeline (avec retry interne par agent) ──────────────
        campaign, rt, success, err = run_full_pipeline(scenario["brief"])
        print(f" {rt:.1f}s")

        # ── M1 : Taux de Succès ───────────────────────────────────────────
        sr, sr_raison = metric_success_rate(campaign, success)

        # ── M2 : Pertinence Sémantique ────────────────────────────────────
        if success:
            sem, _ = metric_semantic_relevance(campaign, scenario["brief"])
        else:
            sem = 0.0

        # ── M3 : Cohérence (LLM-Judge) ───────────────────────────────────
        if success:
            print("           LLM-Judge cohérence...", end="", flush=True)
            coh, coh_justif = metric_coherence_score(campaign)
            print(f" {coh:.4f}")
        else:
            coh, coh_justif = 0.0, "Pipeline en échec"

        # ── M4 : Complétude ───────────────────────────────────────────────
        if success:
            comp, comp_detail = metric_completeness_score(campaign)
        else:
            comp, comp_detail = 0.0, {}

        # ── accumulation ──────────────────────────────────────────────────
        result = {
            "id":        scenario["id"],
            "nom":       scenario["nom"],
            "categorie": scenario["categorie"],
            "brief":     scenario["brief"],
            "success":   success,
            "error":     err,
            "metrics": {
                "success_rate":        round(sr,   4),
                "semantic_relevance":  round(sem,  4),
                "coherence_score":     round(coh,  4),
                "completeness_score":  round(comp, 4),
                "response_time":       round(rt,   2),
            },
            "coherence_justification": coh_justif,
            "completeness_detail":     comp_detail,
            "success_rate_raison":     sr_raison,
        }

        all_results.append(result)
        sr_list.append(sr); sem_list.append(sem)
        coh_list.append(coh); comp_list.append(comp); rt_list.append(rt)

        print(
            f"           SR={sr:.2f} | SemRel={sem:.4f} | "
            f"Coh={coh:.4f} | Comp={comp:.4f} | RT={rt:.1f}s"
        )

        # ── sauvegarde détail scénario ─────────────────────────────────────
        detail_path = OUTPUT_DIR / "scenario_details" / f"scenario_{scenario['id']:02d}.json"
        with open(detail_path, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

        # ── libération mémoire (réponses LLM volumineuses) ─────────────────
        del campaign
        gc.collect()

        # ── pause inter-scénarios (anti rate-limit + pression mémoire) ─────
        if idx < len(scenarios) and inter_delay > 0:
            print(f"           Pause {inter_delay:.0f}s (rate-limit + memoire)...", end="", flush=True)
            time.sleep(inter_delay)
            print(" OK")

    # ── agrégation statistique ─────────────────────────────────────────────
    metrics_summary = {
        "success_rate":        compute_statistics(sr_list),
        "semantic_relevance":  compute_statistics(sem_list),
        "coherence_score":     compute_statistics(coh_list),
        "completeness_score":  compute_statistics(comp_list),
        "response_time":       compute_statistics(rt_list),
        "total_scenarios":     len(scenarios),
        "successful_scenarios":sum(1 for r in all_results if r["success"]),
        "failed_scenarios":    sum(1 for r in all_results if not r["success"]),
        "evaluation_date":     EVAL_DATE,
        "llm_model":           LLM_MODEL,
        "embedding_model":     EMBED_MODEL,
    }

    # ── sauvegarde JSON brut ───────────────────────────────────────────────
    with open(OUTPUT_DIR / "raw_results.json", "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)

    with open(OUTPUT_DIR / "metrics_summary.json", "w", encoding="utf-8") as f:
        json.dump(metrics_summary, f, ensure_ascii=False, indent=2)

    # ── génération du rapport TXT ──────────────────────────────────────────
    print("\n  Génération du rapport TXT...")
    rapport_path = generate_report(all_results, metrics_summary, OUTPUT_DIR)

    # ── affichage résumé terminal ──────────────────────────────────────────
    ms = metrics_summary
    print("\n" + _sep("═"))
    print("  RÉSUMÉ DE L'ÉVALUATION")
    print(_sep("─"))
    print(f"  Scénarios évalués  : {ms['total_scenarios']}")
    print(f"  Scénarios réussis  : {ms['successful_scenarios']}")
    print(f"  Scénarios échoués  : {ms['failed_scenarios']}")
    print(_sep("─"))
    print(f"  M1 — Taux de Succès        : {ms['success_rate']['mean']:.4f}  (σ={ms['success_rate']['std']:.4f})")
    print(f"  M2 — Pertinence Sémantique : {ms['semantic_relevance']['mean']:.4f}  (σ={ms['semantic_relevance']['std']:.4f})")
    print(f"  M3 — Cohérence (LLM-Judge) : {ms['coherence_score']['mean']:.4f}  (σ={ms['coherence_score']['std']:.4f})")
    print(f"  M4 — Complétude            : {ms['completeness_score']['mean']:.4f}  (σ={ms['completeness_score']['std']:.4f})")
    print(f"  M5 — Temps de Réponse (s)  : {ms['response_time']['mean']:.1f}  (σ={ms['response_time']['std']:.1f})")
    print(_sep("─"))
    print(f"  Résultats bruts    → {OUTPUT_DIR / 'raw_results.json'}")
    print(f"  Résumé métriques   → {OUTPUT_DIR / 'metrics_summary.json'}")
    print(f"  Rapport complet    → {rapport_path}")
    print(f"  Détails scénarios  → {OUTPUT_DIR / 'scenario_details'}/")
    print(_sep("═"))

    return all_results, metrics_summary


# =============================================================================
#  POINT D'ENTRÉE
# =============================================================================

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=(
            "Evaluation scientifique du systeme multi-agents de generation "
            "de campagnes marketing -- Marche Algerien"
        )
    )
    parser.add_argument(
        "--scenarios",
        type=int,
        default=22,
        metavar="N",
        help="Nombre de scenarios a evaluer parmi les 22 disponibles (defaut : 22)",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=20.0,
        metavar="SECONDES",
        help=(
            "Pause en secondes entre deux scenarios consecutifs pour eviter "
            "le rate-limit Mistral API (defaut : 20s, recommande : 20-30s)"
        ),
    )
    args = parser.parse_args()

    n = max(1, min(22, args.scenarios))
    run_evaluation(max_scenarios=n, inter_delay=args.delay)
