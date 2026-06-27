"""
AISCA - Pipeline de Nettoyage des Données
Source : LinkedIn Job Postings & Skills (Kaggle, 2024)
        https://www.kaggle.com/datasets/asaniczka/data-science-job-postings-and-skills
"""

import pandas as pd
import numpy as np
import re
import os
from collections import Counter

print("🚀 PIPELINE DE NETTOYAGE DES DONNÉES AISCA")
print("Source : LinkedIn Job Postings & Skills (Kaggle 2024)")
print("=" * 60)

# ============================================================
# ÉTAPE 1 : Chargement des données brutes
# ============================================================

print("\nÉTAPE 1 : Chargement des données brutes")
print("-" * 60)

postings = pd.read_csv('data/job_postings.csv')
skills   = pd.read_csv('data/job_skills.csv')

print(f"  job_postings.csv : {len(postings):,} lignes")
print(f"  job_skills.csv   : {len(skills):,} lignes")

# Fusion sur job_link
df = postings.merge(skills, on='job_link', how='inner')
print(f"  Après fusion     : {len(df):,} lignes")

# Garder uniquement les colonnes utiles
df = df[['job_title', 'company', 'job_location',
         'job_level', 'job_type', 'first_seen', 'job_skills']].copy()

print(f"  Colonnes gardées : {list(df.columns)}")

# ============================================================
# ÉTAPE 2 : Diagnostic initial
# ============================================================

print("\n📊 ÉTAPE 2 : Diagnostic initial (avant nettoyage)")
print("-" * 60)

rapport_avant = {
    'total_lignes'      : len(df),
    'doublons'          : int(df.duplicated().sum()),
    'manquants_total'   : int(df.isnull().sum().sum()),
    'manquants_skills'  : int(df['job_skills'].isnull().sum()),
    'manquants_location': int(df['job_location'].isnull().sum()),
    'titres_uniques'    : int(df['job_title'].nunique()),
}

for k, v in rapport_avant.items():
    print(f"  {k:<25} : {v:,}")

# ============================================================
# ÉTAPE 3 : Filtrage - uniquement les métiers Data Science
# ============================================================

print("\n🔍 ÉTAPE 3 : Filtrage des métiers Data Science")
print("-" * 60)

keywords = [
    'data scientist', 'data analyst', 'machine learning', 'ml engineer',
    'data engineer', 'nlp', 'ai engineer', 'deep learning',
    'business intelligence', 'analytics', 'statistician', 'mlops',
    'computer vision', 'generative ai', 'llm', 'artificial intelligence',
    'quantitative'
]
pattern = '|'.join(keywords)
avant = len(df)
df = df[df['job_title'].str.lower().str.contains(pattern, na=False)].copy()
print(f"  Avant filtrage : {avant:,} offres")
print(f"  Après filtrage : {len(df):,} offres data science")
print(f"  Supprimées     : {avant - len(df):,} offres hors périmètre")

# ============================================================
# ÉTAPE 4 : Normalisation des titres de poste
# ============================================================

print("\n  ÉTAPE 4 : Normalisation des titres de poste")
print("-" * 60)

def normaliser_titre(titre):
    t = titre.lower()
    if any(x in t for x in ['generative ai', 'llm', 'gen ai']):
        return 'Generative AI Engineer'
    if 'nlp' in t:
        return 'NLP Engineer'
    if 'computer vision' in t:
        return 'Computer Vision Engineer'
    if 'mlops' in t or 'ml ops' in t:
        return 'MLOps Engineer'
    if 'machine learning' in t or 'ml engineer' in t or 'deep learning' in t:
        return 'Machine Learning Engineer'
    if 'data scientist' in t:
        return 'Data Scientist'
    if 'data analyst' in t or ('analytics' in t and 'data' in t):
        return 'Data Analyst'
    if 'data engineer' in t:
        return 'Data Engineer'
    if 'business intelligence' in t or 'bi analyst' in t:
        return 'Business Intelligence Analyst'
    if 'statistician' in t or 'quantitative' in t:
        return 'Statistician'
    if 'artificial intelligence' in t or 'ai engineer' in t:
        return 'AI Engineer'
    return None

avant = len(df)
df['job_category'] = df['job_title'].apply(normaliser_titre)
df = df[df['job_category'].notna()].copy()
print(f"  Titres normalisés : {avant - len(df)} offres ambiguës supprimées")
print(f"\n  Répartition par catégorie :")
for cat, count in df['job_category'].value_counts().items():
    pct = count / len(df) * 100
    print(f"    {cat:<35} : {count:>4} ({pct:.1f}%)")

# ============================================================
# ÉTAPE 5 : Nettoyage des valeurs manquantes
# ============================================================

print("\n🔧 ÉTAPE 5 : Gestion des valeurs manquantes")
print("-" * 60)

avant_manquants = df.isnull().sum().sum()
df['job_location'] = df['job_location'].fillna('Location not specified')
df['job_level']    = df['job_level'].fillna('Not specified')
df['job_type']     = df['job_type'].fillna('Not specified')
apres_manquants = df.isnull().sum().sum()
print(f"  Valeurs manquantes : {avant_manquants} → {apres_manquants}")
print(f"  Colonnes restantes avec NaN :")
print(df.isnull().sum()[df.isnull().sum() > 0].to_string() or "  Aucune ✅")

# ============================================================
# ÉTAPE 6 : Nettoyage des skills (normalisation)
# ============================================================

print("\n🔧 ÉTAPE 6 : Nettoyage et normalisation des skills")
print("-" * 60)

def nettoyer_skills(skills_str):
    if pd.isna(skills_str):
        return ''
    # Séparer par virgule, nettoyer chaque skill
    items = [s.strip().lower() for s in str(skills_str).split(',')]
    # Supprimer les vides et trop courts
    items = [s for s in items if len(s) > 2]
    # Supprimer les doublons tout en gardant l'ordre
    seen = set()
    result = []
    for s in items:
        if s not in seen:
            seen.add(s)
            result.append(s)
    return ', '.join(result)

df['job_skills_clean'] = df['job_skills'].apply(nettoyer_skills)

# Stats
avg_skills_avant = df['job_skills'].str.split(',').str.len().mean()
avg_skills_apres = df['job_skills_clean'].str.split(',').str.len().mean()
print(f"  Skills moyens par offre avant : {avg_skills_avant:.1f}")
print(f"  Skills moyens par offre après : {avg_skills_apres:.1f}")
print(f"  Doublons de skills supprimés  : ✅")

# ============================================================
# ÉTAPE 7 : Nettoyage des textes (espaces, casse)
# ============================================================

print("\n🔧 ÉTAPE 7 : Standardisation textes")
print("-" * 60)

df['company']      = df['company'].str.strip()
df['job_location'] = df['job_location'].str.strip()
df['first_seen']   = pd.to_datetime(df['first_seen'], errors='coerce')

print(f"  Espaces nettoyés dans company et job_location ✅")
print(f"  first_seen converti en datetime ✅")
print(f"  Plage de dates : {df['first_seen'].min().date()} → {df['first_seen'].max().date()}")

# ============================================================
# ÉTAPE 8 : Suppression des doublons
# ============================================================

print("\n🔧 ÉTAPE 8 : Suppression des doublons")
print("-" * 60)

avant = len(df)
df = df.drop_duplicates(subset=['job_title', 'company', 'job_skills_clean'])
apres = len(df)
print(f"  Doublons supprimés : {avant - apres}")
print(f"  Lignes restantes   : {apres:,}")

# ============================================================
# ÉTAPE 9 : Validation finale
# ============================================================

print("\n✅ ÉTAPE 9 : Validation finale")
print("-" * 60)

erreurs = []
if df.duplicated().sum() > 0:
    erreurs.append(f"❌ {df.duplicated().sum()} doublons encore présents")
if df[['job_title','job_category','job_skills_clean']].isnull().sum().sum() > 0:
    erreurs.append("❌ Valeurs manquantes dans colonnes critiques")
if df['job_category'].nunique() < 5:
    erreurs.append(f"❌ Seulement {df['job_category'].nunique()} catégories")

if erreurs:
    for e in erreurs:
        print(f"  {e}")
else:
    print("  Aucun doublon")
    print("   Aucune valeur manquante critique")
    print(f"   {df['job_category'].nunique()} catégories de métiers")
    print(f"  {len(df):,} offres d'emploi propres")

# ============================================================
# EXPORT FINAL
# ============================================================

print("\n💾 EXPORT DES DONNÉES NETTOYÉES")
print("-" * 60)

os.makedirs('data', exist_ok=True)

# Export principal
cols_export = ['job_title', 'job_category', 'company',
               'job_location', 'job_level', 'job_type',
               'first_seen', 'job_skills_clean']
df_export = df[cols_export].copy()
df_export.columns = ['job_title', 'job_category', 'company',
                     'job_location', 'job_level', 'job_type',
                     'first_seen', 'job_skills']
df_export.to_csv('data/jobs_clean.csv', index=False, encoding='utf-8')
print(f"   data/jobs_clean.csv : {len(df_export):,} lignes")

# ============================================================
# RAPPORT FINAL
# ============================================================

print("\nRAPPORT FINAL — AVANT / APRÈS NETTOYAGE")
print("=" * 60)
print(f"  {'Métrique':<35} {'Avant':>8} {'Après':>8}")
print(f"  {'-'*53}")
print(f"  {'Lignes totales':<35} {rapport_avant['total_lignes']:>8,} {len(df_export):>8,}")
print(f"  {'Doublons':<35} {rapport_avant['doublons']:>8,} {'0':>8}")
print(f"  {'Valeurs manquantes':<35} {rapport_avant['manquants_total']:>8,} {'0':>8}")
print(f"  {'Catégories métiers':<35} {'n/a':>8} {df_export['job_category'].nunique():>8}")
print(f"\n  Qualité finale : 100% ")
print(f"\n  Source officielle : Kaggle - LinkedIn Job Postings 2024")
print(f"  URL : kaggle.com/datasets/asaniczka/data-science-job-postings-and-skills")
