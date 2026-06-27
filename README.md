# AISCA - Agent Intelligent Sémantique et Génératif

**Auteurs** : Melissa Belkessam & Amelia Boukri  
**Formation** : Master Expert en Ingénierie de Données — EFREI 2025-2026  
**Certification** : RNCP40875

---

## Présentation du Projet

AISCA est une application web intelligente qui évalue les compétences data science d'un utilisateur via un questionnaire adaptatif, analyse ses réponses avec SBERT (analyse sémantique), et recommande les 3 métiers data les plus adaptés à son profil parmi 11 catégories issues de vraies offres LinkedIn.

---

## Source des Données

| Fichier | Source | Description |
|---------|--------|-------------|
| `job_postings.csv` | Kaggle — LinkedIn Job Postings 2024 | 12 217 offres d'emploi LinkedIn |
| `job_skills.csv` | Kaggle — LinkedIn Job Postings 2024 | Compétences requises par offre |
| `jobs_clean.csv` | Pipeline nettoyage | 5 834 offres data science nettoyées |
| `competencies.csv` | Extraction automatique | 259 compétences classées en 5 blocs |

**URL Kaggle** : https://www.kaggle.com/datasets/asaniczka/data-science-job-postings-and-skills

---

## Architecture du Projet

```
aisca/
├── app/
│   ├── main.py                 # Application principale Streamlit
│   ├── questionnaire.py        # Questionnaire 5 questions
│   ├── semantic_analysis.py    # Moteur SBERT
│   ├── openai_helper.py        # Génération GPT-4o-mini
│   ├── results.py              # Visualisations Plotly
│   └── styles.py               # CSS design
├── data/
│   ├── job_postings.csv        # Données brutes LinkedIn
│   ├── job_skills.csv          # Skills bruts LinkedIn
│   ├── jobs_clean.csv          # Données nettoyées
│   ├── competencies.csv        # 259 compétences extraites
│   ├── pipeline_nettoyage.py   # Pipeline de nettoyage
│   ├── extract_competencies.py # Extraction compétences
│   ├── eda.py                  # Analyse exploratoire
│   └── eda_plots/              # 4 graphiques EDA
├── responses/                  # Résultats sauvegardés (JSON)
├── .env                        # Clé API OpenAI
├── .gitignore
└── requirements.txt
```

---

## Comment ça marche ?

### 1. Questionnaire (5 questions)
- **Q1** : Texte libre — parcours professionnel
- **Q2** : Domaines de compétences cochés
- **Q3** : Niveaux Likert 0-5 par domaine
- **Q4** : Outils maîtrisés cochés
- **Q5** : Texte libre — expérience concrète

### 2. Analyse Sémantique (SBERT)
- Modèle : `paraphrase-multilingual-MiniLM-L12-v2`
- Embeddings de 384 dimensions
- Similarité cosinus entre texte utilisateur et 259 compétences
- Seuil de détection : 0.3

### 3. Calcul du Score par Bloc
```
Score = 40% SBERT + 30% Likert + 20% Outils + 10% Expérience
```

### 4. Recommandation des Métiers
- Comparaison profil utilisateur avec top skills de chaque métier
- Source : 5 834 offres LinkedIn réelles
- Résultat : TOP 3 métiers avec % de compatibilité

### 5. Génération IA (GPT-4o-mini)
- Plan de progression personnalisé (700-800 mots)
- Bio professionnelle LinkedIn (350-400 mots)
- Cache JSON pour optimiser les coûts API

---

## Les 5 Blocs de Compétences

| Bloc | Domaine | Compétences |
|------|---------|-------------|
| 1 | Data Analysis & Visualization | 140 |
| 2 | Machine Learning Supervisé | 51 |
| 3 | Machine Learning Non Supervisé | 4 |
| 4 | NLP (Natural Language Processing) | 27 |
| 5 | Statistiques & Mathématiques | 37 |
| **Total** | | **259** |

---

## Les 11 Métiers Recommandés

Issus de 5 834 offres LinkedIn réelles (janvier 2024) :

| Métier | Offres LinkedIn |
|--------|----------------|
| Data Analyst | 2 261 |
| Data Engineer | 1 720 |
| Machine Learning Engineer | 810 |
| Data Scientist | 772 |
| MLOps Engineer | 165 |
| Generative AI Engineer | 29 |
| Statistician | 27 |
| Business Intelligence Analyst | 26 |
| NLP Engineer | 12 |
| Computer Vision Engineer | 8 |
| AI Engineer | 4 |

---

## Installation et Lancement

### Prérequis
- Python 3.10+
- Clé API OpenAI

### Installation
```bash
git clone https://github.com/votre-repo/aisca.git
cd aisca
pip install -r requirements.txt
```

### Configuration
```bash
# Créer le fichier .env
echo "OPENAI_API_KEY=votre_clé_ici" > .env
```

### Lancement
```bash
streamlit run app/main.py
```

---

## Critères RNCP Validés

| Compétence | Critères | Validation |
|-----------|----------|------------|
| C3.1 Préparer les données | C1, C2, C3, C4 | ✅ Pipeline nettoyage LinkedIn |
| C3.2 Tableau de bord interactif | C1, C3 | ✅ Radar, Gauge, Bar, Heatmap Plotly |
| C3.3 Analyse exploratoire | C1, C2, C3 | ✅ EDA avec 4 graphiques et insights |
| C5.1 Cas d'usage IA générative | C1, C2, C3, C4 | ✅ Plan progression + Bio LinkedIn |
| C5.2 Développer solution IA générative | C1, C2, C3 | ✅ GPT-4o-mini + WCAG 2.1 AA |
| C5.3 Évaluer qualité IA générative | C1, C2, C3, C4 | ✅ Métriques qualitatives + quantitatives |

---

## Technologies Utilisées

| Technologie | Usage |
|------------|-------|
| Python 3.10+ | Langage principal |
| Streamlit | Interface web |
| Sentence-Transformers (SBERT) | Analyse sémantique |
| OpenAI GPT-4o-mini | Génération IA |
| Plotly | Visualisations interactives |
| Pandas / NumPy | Manipulation des données |
| python-dotenv | Gestion des variables d'environnement |
