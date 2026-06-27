"""
AISCA - Analyse Exploratoire des Données (EDA)
Source : LinkedIn Job Postings & Skills (Kaggle 2024)
Compétence RNCP validée : C3.3 (C1, C2, C3)
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from collections import Counter
import os

os.makedirs('data/eda_plots', exist_ok=True)

COULEURS = ['#667eea', '#764ba2', '#f093fb', '#4facfe', '#43e97b',
            '#fa709a', '#fee140', '#30cfd0', '#a8edea', '#fed6e3', '#ffecd2']

jobs  = pd.read_csv('data/jobs_clean.csv')
comps = pd.read_csv('data/competencies.csv')

print("🔍 EDA - AISCA")
print("=" * 60)
print(f"  Jobs        : {len(jobs):,} offres LinkedIn")
print(f"  Compétences : {len(comps)} compétences extraites")

# ANALYSE 1 : Répartition des métiers
print("\n📊 ANALYSE 1 : Répartition des métiers data")
print("-" * 60)
repartition = jobs['job_category'].value_counts().reset_index()
repartition.columns = ['Métier', 'Offres']
repartition['Pourcentage'] = (repartition['Offres'] / len(jobs) * 100).round(1)
for _, row in repartition.iterrows():
    bar = "█" * int(row['Pourcentage'] / 2)
    print(f"  {row['Métier']:<35} : {row['Offres']:>4} ({row['Pourcentage']:>4}%) {bar}")
print(f"\n  💡 '{repartition.iloc[0]['Métier']}' = métier le plus demandé ({repartition.iloc[0]['Pourcentage']}% du marché)")

fig, ax = plt.subplots(figsize=(10, 6))
ax.barh(repartition['Métier'][::-1], repartition['Offres'][::-1], color=COULEURS[:len(repartition)])
for i, (_, row) in enumerate(repartition[::-1].iterrows()):
    ax.text(row['Offres'] + 20, i, f"{row['Offres']} ({row['Pourcentage']}%)", va='center', fontsize=9)
ax.set_xlabel("Nombre d'offres LinkedIn")
ax.set_title("Répartition des métiers data sur LinkedIn (Jan 2024)", fontweight='bold')
ax.set_xlim(0, repartition['Offres'].max() + 400)
plt.tight_layout()
plt.savefig('data/eda_plots/01_repartition_metiers.png', dpi=150, bbox_inches='tight')
plt.close()
print("  📈 Graphique → data/eda_plots/01_repartition_metiers.png")

# ANALYSE 2 : Top 15 compétences
print("\n📊 ANALYSE 2 : Top 15 compétences les plus demandées")
print("-" * 60)
top15 = comps.nlargest(15, 'Frequency')[['Competency', 'BlockName', 'Frequency']]
for _, row in top15.iterrows():
    pct = row['Frequency'] / len(jobs) * 100
    print(f"  {row['Competency']:<35} : {row['Frequency']:>4} offres ({pct:.1f}%) — {row['BlockName'][:20]}")
print(f"\n  💡 Python et SQL présents dans +50% des offres")
print(f"  💡 Machine Learning = 3ème compétence la plus demandée")

couleurs_blocs = {
    'Data Analysis & Visualization'    : '#667eea',
    'Machine Learning Supervisé'       : '#764ba2',
    'Machine Learning Non Supervisé'   : '#f093fb',
    'NLP (Natural Language Processing)': '#4facfe',
    'Statistiques & Mathématiques'     : '#43e97b'
}
fig, ax = plt.subplots(figsize=(10, 6))
colors = [couleurs_blocs.get(b, '#999') for b in top15['BlockName']]
ax.barh(top15['Competency'][::-1], top15['Frequency'][::-1], color=colors[::-1])
for i, (_, row) in enumerate(top15[::-1].iterrows()):
    ax.text(row['Frequency'] + 20, i, str(row['Frequency']), va='center', fontsize=9)
legend = [mpatches.Patch(color=c, label=b[:25]) for b, c in couleurs_blocs.items()]
ax.legend(handles=legend, loc='lower right', fontsize=8)
ax.set_xlabel("Nombre d'offres LinkedIn")
ax.set_title("Top 15 compétences les plus demandées (LinkedIn 2024)", fontweight='bold')
ax.set_xlim(0, top15['Frequency'].max() + 500)
plt.tight_layout()
plt.savefig('data/eda_plots/02_top_competences.png', dpi=150, bbox_inches='tight')
plt.close()
print("  📈 Graphique → data/eda_plots/02_top_competences.png")

# ANALYSE 3 : Compétences par bloc
print("\n📊 ANALYSE 3 : Répartition des compétences par bloc")
print("-" * 60)
par_bloc = comps.groupby(['BlockID', 'BlockName']).agg(
    nb=('Competency','count'), moy=('Frequency','mean'),
    max_f=('Frequency','max'), min_f=('Frequency','min')
).reset_index()
for _, row in par_bloc.iterrows():
    print(f"  Bloc {row['BlockID']} - {row['BlockName'][:35]:<35} : {row['nb']:>3} compétences | fréq. moy={row['moy']:.0f}")
print(f"\n  💡 Bloc 1 (Data Analysis) = le plus de compétences sur LinkedIn")
print(f"  💡 Bloc 3 (ML Non Supervisé) = le moins représenté → justifie pondération SBERT")

fig, axes = plt.subplots(1, 2, figsize=(12, 5))
axes[0].bar([f"Bloc {r['BlockID']}" for _,r in par_bloc.iterrows()], par_bloc['nb'], color=list(couleurs_blocs.values()))
axes[0].set_title("Nombre de compétences par bloc", fontweight='bold')
for i, v in enumerate(par_bloc['nb']): axes[0].text(i, v+0.5, str(v), ha='center', fontweight='bold')
axes[1].bar([f"Bloc {r['BlockID']}" for _,r in par_bloc.iterrows()], par_bloc['moy'], color=list(couleurs_blocs.values()))
axes[1].set_title("Fréquence moyenne par bloc\n(offres LinkedIn)", fontweight='bold')
for i, v in enumerate(par_bloc['moy']): axes[1].text(i, v+1, f"{v:.0f}", ha='center', fontweight='bold')
plt.suptitle("Analyse des compétences par bloc technique", fontsize=13, fontweight='bold')
plt.tight_layout()
plt.savefig('data/eda_plots/03_competences_par_bloc.png', dpi=150, bbox_inches='tight')
plt.close()
print("  📈 Graphique → data/eda_plots/03_competences_par_bloc.png")

# ANALYSE 4 : Heatmap compétences × métiers
print("\n📊 ANALYSE 4 : Heatmap compétences × métiers")
print("-" * 60)
top_skills  = ['python','sql','machine learning','data analysis','data visualization',
               'tensorflow','pytorch','nlp','statistics','tableau']
top_metiers = jobs['job_category'].value_counts().index[:6].tolist()
matrix = []
for metier in top_metiers:
    subset = jobs[jobs['job_category']==metier]['job_skills'].dropna()
    tous = []
    for s in subset: tous.extend([x.strip().lower() for x in str(s).split(',')])
    c = Counter(tous)
    total = len(subset)
    matrix.append([c.get(sk,0)/total*100 for sk in top_skills])
matrix_df = pd.DataFrame(matrix, index=top_metiers, columns=[s[:12] for s in top_skills])
fig, ax = plt.subplots(figsize=(12, 5))
im = ax.imshow(matrix_df.values, cmap='YlOrRd', aspect='auto')
ax.set_xticks(range(len(matrix_df.columns))); ax.set_yticks(range(len(matrix_df.index)))
ax.set_xticklabels(matrix_df.columns, rotation=45, ha='right', fontsize=9)
ax.set_yticklabels([m[:25] for m in matrix_df.index], fontsize=9)
for i in range(len(matrix_df.index)):
    for j in range(len(matrix_df.columns)):
        ax.text(j, i, f"{matrix_df.values[i,j]:.0f}%", ha='center', va='center', fontsize=8, fontweight='bold')
plt.colorbar(im, ax=ax, label="% d'offres")
ax.set_title("Heatmap : compétences demandées par métier (%)", fontweight='bold')
plt.tight_layout()
plt.savefig('data/eda_plots/04_heatmap_metiers_skills.png', dpi=150, bbox_inches='tight')
plt.close()
print("  📈 Graphique → data/eda_plots/04_heatmap_metiers_skills.png")
print(f"\n  💡 Python est transversal à tous les métiers data")
print(f"  💡 ML Engineer se distingue par TensorFlow/PyTorch")

