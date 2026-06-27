"""
AISCA - Extraction des Compétences depuis les Offres LinkedIn
Source : jobs_clean.csv (5 834 offres LinkedIn nettoyées)
Compétence RNCP : C3.1-C4 (données prêtes pour l'analyse)
"""

import pandas as pd
import numpy as np
from collections import Counter
import re
import os

print("🚀 EXTRACTION DES COMPÉTENCES DEPUIS LINKEDIN")
print("=" * 60)

df = pd.read_csv('data/jobs_clean.csv')
print(f"✅ {len(df):,} offres LinkedIn chargées")

# ============================================================
# EXTRACTION DES SKILLS
# ============================================================

tous_skills = []
for skills_str in df['job_skills'].dropna():
    items = [s.strip().lower() for s in str(skills_str).split(',')]
    items = [s for s in items if len(s) > 2]
    tous_skills.extend(items)

compteur = Counter(tous_skills)
print(f"✅ {len(compteur):,} skills uniques extraits")

print("\nTop 20 skills LinkedIn :")
for skill, count in compteur.most_common(20):
    pct = count / len(df) * 100
    bar = "█" * int(pct / 2)
    print(f"  {skill:<35} : {count:>4} ({pct:.1f}%) {bar}")

# ============================================================
# RÈGLES DE CLASSIFICATION — ORDRE IMPORTANT
# Le plus spécifique en premier pour éviter les mauvais classements
# ============================================================

NOMS_BLOCS = {
    1: 'Data Analysis & Visualization',
    2: 'Machine Learning Supervisé',
    3: 'Machine Learning Non Supervisé',
    4: 'NLP (Natural Language Processing)',
    5: 'Statistiques & Mathématiques'
}

# Liste de skills à exclure (trop génériques, pas techniques)
EXCLUSIONS = {
    'communication', 'communication skills', 'teamwork', 'collaboration',
    'problem solving', 'leadership', 'management', 'organizational skills',
    'organization', 'organization skills', 'interpersonal', 'presentation',
    'documentation', 'agile', 'scrum', 'project management', 'jira',
    'git', 'github', 'docker', 'kubernetes', 'linux', 'unix', 'bash',
    'java', 'scala', 'c++', 'javascript', 'html', 'css', 'cloud computing',
    'aws', 'azure', 'gcp', 'google cloud', 'hadoop', 'spark', 'kafka',
    'snowflake', 'redshift', 'bigquery', 'databricks', 'airflow',
    'data storage', 'storage', 'containerization', 'product ownership',
    'report generation', 'collaborative environment', 'data organization',
    'organizational', 'interpersonal skills', 'written communication',
    'verbal communication', 'analytical thinking', 'critical thinking',
    'attention to detail', 'time management', 'adaptability', 'creativity',
    'innovation', 'strategic thinking', 'business acumen', 'mentoring',
    'coaching', 'data engineering', 'software development', 'programming',
    'python', 'r language', 'sas', 'distributed computing', 'devops',
    'ci/cd', 'rest api', 'microservices', 'data processing'
}

# Règles précises par bloc — du plus spécifique au plus général
REGLES_BLOCS = {
    # BLOC 4 - NLP (en premier car très spécifique)
    4: [
        'nlp', 'natural language processing', 'natural language',
        'text mining', 'text classification', 'sentiment analysis',
        'named entity', 'ner', 'tokenization', 'bert', 'gpt',
        'transformer', 'llm', 'llms', 'large language model',
        'openai', 'hugging face', 'langchain', 'rag',
        'retrieval augmented', 'vector database', 'semantic search',
        'sentence transformer', 'sbert', 'text embedding',
        'prompt engineering', 'chatgpt', 'generative ai',
        'conversational ai', 'chatbot', 'question answering',
        'text summarization', 'machine translation', 'speech recognition',
        'information extraction', 'spacy', 'nltk', 'gensim',
        'zero-shot', 'few-shot', 'rlhf', 'instruction tuning',
        'word embedding', 'word2vec', 'glove', 'transformers'
    ],

    # BLOC 3 - ML Non Supervisé (spécifique)
    3: [
        'clustering', 'k-means', 'kmeans', 'dbscan', 'hierarchical clustering',
        'dimensionality reduction', 'pca', 'umap', 't-sne', 'tsne',
        'unsupervised learning', 'autoencoder', 'variational autoencoder',
        'topic modeling', 'lda topic', 'nmf',
        'association rules', 'market basket',
        'isolation forest', 'one-class svm',
        'self-supervised', 'contrastive learning',
        'matrix factorization', 'collaborative filtering',
        'anomaly detection', 'novelty detection'
    ],

    # BLOC 2 - ML Supervisé
    2: [
        'machine learning', 'scikit', 'sklearn', 'scikitlearn',
        'xgboost', 'lightgbm', 'catboost',
        'random forest', 'gradient boosting',
        'logistic regression', 'linear regression',
        'decision tree', 'support vector machine', 'svm',
        'neural network', 'deep learning', 'tensorflow', 'pytorch', 'keras',
        'classification', 'supervised learning',
        'model training', 'model evaluation', 'model deployment',
        'overfitting', 'cross validation', 'hyperparameter tuning',
        'feature engineering', 'feature selection', 'feature importance',
        'ensemble learning', 'boosting', 'bagging', 'stacking',
        'transfer learning', 'fine-tuning',
        'computer vision', 'image classification', 'object detection',
        'cnn', 'convolutional neural', 'resnet', 'yolo', 'opencv',
        'time series forecasting', 'arima', 'prophet', 'lstm',
        'a/b testing', 'mlflow', 'model monitoring',
        'confusion matrix', 'roc curve', 'auc', 'f1 score',
        'precision recall', 'accuracy', 'model performance',
        'predictive modeling', 'predictive analytics',
        'reinforcement learning', 'q-learning'
    ],

    # BLOC 5 - Statistiques & Mathématiques
    5: [
        'statistics', 'statistical analysis', 'statistical modeling',
        'statistical methods', 'statistical techniques',
        'probability', 'bayesian', 'bayes',
        'hypothesis testing', 'significance testing',
        'regression analysis', 'correlation analysis',
        'variance analysis', 'anova', 't-test', 'chi-square',
        'linear algebra', 'calculus', 'optimization',
        'gradient descent', 'stochastic',
        'monte carlo', 'simulation',
        'experimental design', 'causal inference',
        'quantitative analysis', 'quantitative research',
        'mathematical modeling', 'numerical methods',
        'markov chain', 'survival analysis',
        'multivariate analysis', 'factor analysis',
        'data science', 'analytical skills',
        'scipy', 'statsmodels', 'mathematical'
    ],

    # BLOC 1 - Data Analysis & Visualization (le plus large, en dernier)
    1: [
        'data analysis', 'data analytics', 'data visualization',
        'data cleaning', 'data wrangling', 'data preparation',
        'data collection', 'data gathering', 'data quality',
        'data modeling', 'data warehouse', 'data warehousing',
        'data lake', 'data governance', 'data catalog',
        'data pipeline', 'data integration', 'data transformation',
        'etl', 'elt', 'dbt',
        'sql', 'tableau', 'power bi', 'looker', 'qlik',
        'excel', 'google sheets', 'spreadsheet',
        'matplotlib', 'seaborn', 'plotly',
        'pandas', 'numpy',
        'dashboard', 'reporting', 'kpi', 'metrics',
        'business intelligence', 'bi analyst',
        'exploratory data analysis', 'eda',
        'data profiling', 'data lineage',
        'informatica', 'talend',
        'data storytelling', 'analytics engineering',
        'google analytics', 'data studio'
    ]
}

def classifier_skill(skill):
    skill_lower = skill.lower().strip()

    # Exclure les skills génériques
    if skill_lower in EXCLUSIONS:
        return None
    for exclu in EXCLUSIONS:
        if skill_lower == exclu:
            return None

    # Classifier dans l'ordre : 4, 3, 2, 5, 1
    for bloc_id in [4, 3, 2, 5, 1]:
        for mot_cle in REGLES_BLOCS[bloc_id]:
            if mot_cle in skill_lower:
                return bloc_id
    return None

# ============================================================
# CONSTRUIRE LE DATASET
# ============================================================

print("\n🔨 Construction du dataset de compétences...")

competencies = []
for skill, count in compteur.most_common():
    if count < 10:
        continue
    bloc_id = classifier_skill(skill)
    if bloc_id is None:
        continue
    competencies.append({
        'CompetencyID': '',
        'Competency'  : skill,
        'BlockID'     : bloc_id,
        'BlockName'   : NOMS_BLOCS[bloc_id],
        'Frequency'   : count,
        'Description' : f'{skill.title()} — compétence issue de {count} offres LinkedIn 2024'
    })

df_comp = pd.DataFrame(competencies)

# Trier et réattribuer les IDs
df_comp = df_comp.sort_values(['BlockID', 'Frequency'],
                               ascending=[True, False]).reset_index(drop=True)
df_comp['CompetencyID'] = [f'C{i+1:03d}' for i in range(len(df_comp))]

# ============================================================
# DIAGNOSTIC AVANT/APRÈS
# ============================================================

print(f"\n📊 DIAGNOSTIC")
print("-" * 60)
print(f"  Compétences extraites : {len(df_comp)}")
print(f"  Doublons              : {df_comp.duplicated(subset=['Competency']).sum()}")
print(f"  Valeurs manquantes    : {df_comp.isnull().sum().sum()}")

print(f"\n  Répartition par bloc :")
for bloc_id in sorted(df_comp['BlockID'].unique()):
    subset = df_comp[df_comp['BlockID'] == bloc_id]
    nom = NOMS_BLOCS[bloc_id]
    print(f"    Bloc {bloc_id} - {nom:<40} : {len(subset):>3} compétences")

# ============================================================
# VALIDATION
# ============================================================

print("\n✅ VALIDATION FINALE")
print("-" * 60)
assert df_comp.duplicated(subset=['CompetencyID']).sum() == 0
assert df_comp.duplicated(subset=['Competency']).sum() == 0
assert df_comp.isnull().sum().sum() == 0
assert df_comp['BlockID'].nunique() == 5
print("  ✅ Aucun doublon")
print("  ✅ Aucune valeur manquante")
print("  ✅ 5 blocs présents")
print(f"  ✅ {len(df_comp)} compétences valides")

# ============================================================
# EXPORT
# ============================================================

os.makedirs('data', exist_ok=True)
df_comp.to_csv('data/competencies.csv', index=False, encoding='utf-8')
print(f"\n💾 data/competencies.csv exporté ✅")

# ============================================================
# RAPPORT
# ============================================================

print("\n📋 TOP 5 COMPÉTENCES PAR BLOC")
print("=" * 60)
for bloc_id in sorted(df_comp['BlockID'].unique()):
    subset = df_comp[df_comp['BlockID'] == bloc_id].head(5)
    print(f"\n  Bloc {bloc_id} - {NOMS_BLOCS[bloc_id]} :")
    for _, row in subset.iterrows():
        print(f"    • {row['Competency']:<40} ({row['Frequency']:>4} offres LinkedIn)")

print(f"\n  Source : {len(df):,} offres LinkedIn réelles (Kaggle 2024)")
print(f"  Seuil  : 10+ mentions minimum")
print(f"\n✅ Terminé — competencies.csv prêt !")
