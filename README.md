# 🚀 MIRA — Multi-Agent Marketing Engine

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
[![Mistral AI](https://img.shields.io/badge/LLM-Mistral%20Large-FF7000?style=for-the-badge&logo=mistral&logoColor=white)](https://mistral.ai/)
[![Qdrant](https://img.shields.io/badge/Vector%20DB-Qdrant-DC244C?style=for-the-badge&logo=qdrant&logoColor=white)](https://qdrant.tech/)
[![LangChain](https://img.shields.io/badge/Orchestration-LangChain-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)](https://www.langchain.com/)
[![Academic](https://img.shields.io/badge/PFE-Master%20Systèmes%20d'Information%20%26%20Données-4A154B?style=for-the-badge&logo=googlescholar&logoColor=white)](#-contexte-académique--auteurs)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)

> **MIRA (Marketing Intelligence & Reasoning Agents)** est une plateforme d'intelligence artificielle multi-agents et RAG (Retrieval-Augmented Generation) dédiée à la génération automatique, ultra-ciblée et localisée de stratégies marketing omnicanales adaptées au marché algérien et maghrébin.
> 
> 🎓 **Projet de Fin d'Études (PFE)** — Réalisé dans le cadre du **Master en Systèmes d'Information et Données (SID)**.

---

## 🌟 Points Forts du Projet

- **Pipeline Multi-Agents Spécialisé** : 6 agents autonomes orchestrés séquentiellement, calibrés avec des températures LLM adaptées à chaque métier (de l'analyse déterministe à la création publicitaire).
- **RAG & Données Localisées (~2 790 points)** : Indexation sémantique sur base vectorielle Qdrant intégrant des données réelles (Banque Mondiale, DataReportal DZ 2025, Google Trends Algérie, lexique marketing Darija & sentiment analysis MSAC).
- **Agent Conversationnel "Dali"** : Assistant interactif post-génération bilingue (Darija / Français) pour affiner les briefs, réviser les accroches et conseiller les entrepreneurs 24/7.
- **Validation Scientifique & Benchmark** : Testé et évalué sur **22 scénarios réels** de l'économie locale (taux de succès de 95,5 %, cohérence de 80,5 % mesurée par LLM-as-a-judge, pertinence sémantique > 0,72).
- **Interface Full-Stack Réactive** : Frontend React 19 + Vite + Tailwind CSS avec visualiseur de génération dynamique et export PDF professionnel en un clic.

---

## 🏗️ Architecture du Système

Le système repose sur une collaboration modulaire d'agents où la sortie d'un agent enrichit le contexte de l'agent suivant, le tout guidé par la base de connaissances vectorielle :

```mermaid
flowchart TD
    User([👤 Entrepreneur / Marketeur]) -->|Brief : secteur, cible, budget, ville| A1[🔍 Agent 1 : Researcher]
    
    subgraph RAG ["🧠 Base Vectorielle RAG (Qdrant Cloud)"]
        D1[(Données Macroéconomiques & DataReportal)]
        D2[(Performances Ads & Engagement DZ)]
        D3[(Lexique Darija & Templates)]
    end

    RAG -.->|Contexte local| A1
    A1 -->|Analyse marché & audience| A2[🎯 Agent 2 : Strategist]
    RAG -.->|Benchmarks sectoriels| A2
    A2 -->|Positionnement & Angle| A3[📡 Agent 3 : Channel Selector]
    RAG -.->|ROAS & Audience par canal| A3
    A3 -->|Mix canaux & Répartition budget| A4[📅 Agent 4 : Content Planner]
    RAG -.->|Formats viraux & Templates| A4
    A4 -->|Planning éditorial hebdomadaire| A5[⏰ Agent 5 : Scheduler]
    RAG -.->|Pics d'audience locaux| A5
    A5 -->|Horaires optimaux par canal| A6[✍️ Agent 6 : Copywriter]
    RAG -.->|Nuances Darija & Call-to-actions| A6
    
    A6 --> Output([📊 Stratégie Complète & Contenus Prêts à l'Emploi])
    Output --> Dali([💬 Dali : Copilote Interactif Darija/Français])
```

---

## 🤖 Les 6 Agents Métiers

| # | Agent | Fichier Source | Rôle Principal | Température LLM |
|---|---|---|---|---|
| **1** | **Researcher** | `backend/agents/researcher.py` | Analyse le marché cible, les spécificités locales et la concurrence. | `0.2` (Factuel / Précis) |
| **2** | **Strategist** | `backend/agents/strategist.py` | Définit la proposition de valeur, l'angle d'attaque et le budget global. | `0.3` (Analytique) |
| **3** | **Channel Selector** | `backend/agents/channel_selector.py` | Alloue le budget et sélectionne les canaux à plus fort ROI (Facebook, TikTok, etc.). | `0.3` (Stratégique) |
| **4** | **Content Planner** | `backend/agents/content_planner.py` | Bâtit le calendrier éditorial hebdomadaire et structure les formats. | `0.4` (Créatif structuré) |
| **5** | **Scheduler** | `backend/agents/scheduler.py` | Identifie les créneaux horaires et jours de publication à fort engagement local. | `0.2` (Déterministe) |
| **6** | **Copywriter** | `backend/agents/copywriter.py` | Rédige des posts Facebook, scripts vidéo TikTok et accroches WhatsApp en Darija/Français. | `0.7` (Haute créativité) |

---

## 📊 Résultats du Benchmark Scientifique

Évalué de façon rigoureuse sur **22 scénarios industriels et commerciaux diversifiés** (Restauration, Mode, Beauté, E-commerce, BTP, etc.) :

| Métrique | Définition / Méthode | Moyenne | Médiane |
|---|---|---|---|
| **Taux de Succès Structurel** | Absence d'erreur + conformité des 6 blocs | **95,45 %** | 100 % |
| **Score de Cohérence** | LLM-as-a-Judge (*Mistral Large*) | **80,45 %** | 80,0 % |
| **Pertinence Sémantique** | Similarité Cosinus Brief $\leftrightarrow$ Campagne | **0,7213** | 0,7618 |
| **Score de Complétude** | Présence des champs requis et sous-attributs | **91,84 %** | 100 % |
| **Scénarios Validés** | Taux d'achèvement sans plantage | **22 / 22 (100 %)** | — |

---

## 🛠️ Stack Technique

### Backend
- **Framework** : [FastAPI](https://fastapi.tiangolo.com/) (Python 3.12, asynchrone)
- **Modèle de Langage (LLM)** : [Mistral Large](https://mistral.ai/) (`mistral-large-latest`)
- **Orchestration LLM** : [LangChain](https://www.langchain.com/) (Prompts modulaires, parsing JSON robuste avec self-correction)
- **Base Vectorielle (RAG)** : [Qdrant Cloud](https://qdrant.tech/)
- **Modèle d'Embedding** : `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (384 dim)
- **Base Relationnelle & ORM** : PostgreSQL ([NeonDB](https://neon.tech/)) + SQLAlchemy
- **Sécurité** : Authentification JWT + hachage bcrypt

### Frontend
- **Framework** : [React 19](https://react.dev/) + [Vite 8](https://vitejs.dev/)
- **Styles** : [Tailwind CSS v4](https://tailwindcss.com/)
- **Animation & Canvas** : Canvas d'interactions de particules sur-mesure & Micro-animations CSS
- **Export & Utilitaires** : jsPDF (génération instantanée de livrables PDF)

---

## 📁 Structure du Projet

```bash
marketing-engine/
├── backend/
│   ├── agents/               # Les 6 agents d'IA + Chatbot conversationnel Dali
│   │   ├── researcher.py
│   │   ├── strategist.py
│   │   ├── channel_selector.py
│   │   ├── content_planner.py
│   │   ├── scheduler.py
│   │   ├── copywriter.py
│   │   └── chatbot.py
│   ├── api/                  # Routes d'API FastAPI & authentification
│   │   ├── auth.py
│   │   └── routes.py
│   ├── core/                 # Configuration, base de données, LLM & Qdrant
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── llm.py
│   │   ├── models.py
│   │   ├── security.py
│   │   └── vector_store.py
│   ├── rag/data/             # Données d'enrichissement sémantique (Banque Mondiale, Darija, Ads)
│   ├── evaluation_results/   # Rapports statistiques, benchmarks et détails des 22 scénarios
│   ├── evaluate_system.py    # Script d'évaluation automatique du pipeline
│   └── main.py               # Point d'entrée de l'application FastAPI
│
├── frontend/
│   ├── src/
│   │   ├── api/              # Clients d'appel HTTP (auth, stratégie)
│   │   ├── components/       # Interface utilisateur (LandingPage, BriefForm, Dashboard, ChatBot...)
│   │   ├── App.jsx           # Composant racine
│   │   └── main.jsx          # Point d'entrée Vite
│   ├── package.json
│   └── vite.config.js
│
└── README.md
```

---

## ⚡ Démarrage Rapide

### 1. Cloner le projet

```bash
git clone https://github.com/ZackSDK/marketing-engine.git
cd marketing-engine
```

### 2. Configuration du Backend

```bash
cd backend

# Créer un environnement virtuel
python -m venv venv

# Activer l'environnement virtuel
# Sur Windows :
venv\Scripts\activate
# Sur macOS/Linux :
source venv/bin/activate

# Installer les dépendances
pip install fastapi uvicorn langchain langchain-mistralai sentence-transformers qdrant-client sqlalchemy psycopg2-binary python-dotenv python-jose bcrypt pydantic
```

Créez un fichier `.env` dans le dossier `backend/` :

```env
MISTRAL_API_KEY=votre_cle_api_mistral
QDRANT_URL=votre_url_qdrant_cloud
QDRANT_API_KEY=votre_cle_api_qdrant
DATABASE_URL=postgresql://user:password@ep-sample.neon.tech/marketing_db
SECRET_KEY=votre_secret_jwt_super_securise
```

Lancez le serveur backend :

```bash
uvicorn main:app --reload --port 8000
```
Le backend sera accessible sur `http://localhost:8000` (Documentation Swagger : `http://localhost:8000/docs`).

### 3. Configuration du Frontend

Ouvrez un nouveau terminal :

```bash
cd frontend

# Installer les dépendances Node.js
npm install

# Démarrer le serveur de développement Vite
npm run dev
```

L'application web sera disponible sur `http://localhost:5173`.

---

## 🧪 Lancer le Benchmark Scientifique

Pour réexécuter l'évaluation complète sur les 22 scénarios :

```bash
cd backend
python evaluate_system.py
```
Les rapports au format JSON et texte seront automatiquement générés dans le dossier `backend/evaluation_results/`.

---

## 🎓 Contexte Académique & Auteurs

Ce projet constitue le **Projet de Fin d'Études (PFE)** pour l'obtention du **Master en Systèmes d'Information et Données (SID)**.

Conçu et développé conjointement par :
- **[ZackSDK](https://github.com/ZackSDK)**
- **[latrecheyasmine67-cpu](https://github.com/latrecheyasmine67-cpu)**

Les travaux ont porté sur l'orchestration multi-agents, les architectures RAG appliquées aux spécificités linguistiques et socioculturelles locales (Darija), et l'évaluation empirique des modèles de fondation (*Mistral Large*) via un benchmark scientifique rigoureux de 22 scénarios réels.

---

## 📄 Licence

Ce projet est sous licence MIT — voir le fichier [LICENSE](LICENSE) pour plus d'informations.
