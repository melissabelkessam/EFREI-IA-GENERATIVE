"""
AISCA - Moteur d'Analyse Sémantique
Utilise SBERT pour détecter les compétences de l'utilisateur
et calculer sa compatibilité avec les 11 métiers data.
"""

import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer, util
import json
import os
import torch
from typing import Dict, List

# Chemin du cache des embeddings (évite de recalculer à chaque lancement)
CACHE_PATH = 'data/embeddings_cache.npy'

NOMS_BLOCS = {
    1: 'Data Analysis & Visualization',
    2: 'Machine Learning Supervisé',
    3: 'Machine Learning Non Supervisé',
    4: 'NLP (Natural Language Processing)',
    5: 'Statistiques & Mathématiques'
}


class SemanticAnalyzer:

    def __init__(self):
        print("🔄 Chargement du moteur SBERT...")

        # Charger le modèle SBERT multilingue
        # Pourquoi ce modèle ? → supporte français ET anglais
        # → léger (117MB) donc rapide
        # → performant pour la similarité sémantique courte
        self.model = SentenceTransformer(
            'paraphrase-multilingual-MiniLM-L12-v2'
        )

        # Charger les données
        self.competencies_df = pd.read_csv('data/competencies.csv')
        self.jobs_df         = pd.read_csv('data/jobs_clean.csv')

        # Index rapide : CompetencyID → ligne (évite les boucles pandas)
        self.comp_index = {
            row['CompetencyID']: row
            for _, row in self.competencies_df.iterrows()
        }

        # Index par bloc : BlockID → liste de CompetencyID
        self.comp_by_block = {}
        for _, row in self.competencies_df.iterrows():
            bid = int(row['BlockID'])
            if bid not in self.comp_by_block:
                self.comp_by_block[bid] = []
            self.comp_by_block[bid].append(row['CompetencyID'])

        # Mapping outils → blocs pertinents
        self.tools_to_blocks = {
            'Python'                        : [1, 2, 3, 4, 5],
            'SQL'                           : [1],
            'Excel'                         : [1],
            'Tableau'                       : [1],
            'Power BI'                      : [1],
            'Matplotlib / Seaborn / Plotly' : [1],
            'Pandas / NumPy'                : [1, 2, 3, 5],
            'Scikit-learn'                  : [2, 3],
            'TensorFlow / Keras'            : [2],
            'PyTorch'                       : [2, 4],
            'XGBoost / LightGBM'            : [2],
            'NLTK / spaCy'                  : [4],
            'Transformers / HuggingFace'    : [4],
            'BERT / GPT / LLM'              : [4],
            'SBERT'                         : [4],
            'OpenAI API'                    : [4],
            'SciPy / Statsmodels'           : [5],
            'R / RStudio'                   : [5],
        }

        # Mots-clés pour détecter les outils dans le texte libre
        self.tool_keywords = {
            'Python'                        : ['python'],
            'SQL'                           : ['sql', 'mysql', 'postgresql'],
            'Excel'                         : ['excel'],
            'Tableau'                       : ['tableau'],
            'Power BI'                      : ['power bi', 'powerbi'],
            'Matplotlib / Seaborn / Plotly' : ['matplotlib', 'seaborn', 'plotly'],
            'Pandas / NumPy'                : ['pandas', 'numpy'],
            'Scikit-learn'                  : ['scikit', 'sklearn'],
            'TensorFlow / Keras'            : ['tensorflow', 'keras'],
            'PyTorch'                       : ['pytorch'],
            'XGBoost / LightGBM'            : ['xgboost', 'lightgbm'],
            'NLTK / spaCy'                  : ['nltk', 'spacy'],
            'Transformers / HuggingFace'    : ['transformer', 'hugging face'],
            'BERT / GPT / LLM'              : ['bert', 'gpt', 'llm'],
            'SBERT'                         : ['sbert'],
            'OpenAI API'                    : ['openai'],
            'SciPy / Statsmodels'           : ['scipy', 'statsmodels'],
            'R / RStudio'                   : ['rstudio'],
        }

        # Charger ou créer les embeddings des compétences
        self._load_or_create_embeddings()

        # Résultats (remplis après analyze())
        self.block_scores        = {}
        self.detected_comps      = {}
        self.coverage_score      = 0.0
        self.recommended_jobs    = []
        self.q5_embeddings       = {}

        print("✅ Moteur SBERT prêt !\n")


    # ============================================================
    # EMBEDDINGS — CACHE SUR DISQUE
    # ============================================================

    def _load_or_create_embeddings(self):
        """
        Crée les embeddings des 259 compétences UNE SEULE FOIS
        puis les sauvegarde sur disque.
        Chargement suivant : ~0.5s au lieu de ~30s.
        """
        texts = [
            f"{row['Competency']} {row['Description']}"
            for _, row in self.competencies_df.iterrows()
        ]
        self.competency_ids = list(self.competencies_df['CompetencyID'])

        if os.path.exists(CACHE_PATH):
            print("⚡ Embeddings chargés depuis le cache")
            emb_np = np.load(CACHE_PATH)
        else:
            print("📊 Calcul des embeddings (première fois ~30s)...")
            emb_np = self.model.encode(
                texts,
                convert_to_numpy=True,
                show_progress_bar=True,
                batch_size=64
            )
            np.save(CACHE_PATH, emb_np)
            print(f"💾 Cache sauvegardé : {CACHE_PATH}")

        self.competency_embeddings = torch.tensor(emb_np)
        print(f"✅ {len(self.competency_embeddings)} embeddings prêts")


    # ============================================================
    # ANALYSE PRINCIPALE
    # ============================================================

    def analyze(self, responses: Dict):
        """
        Analyser les réponses du questionnaire.

        responses = {
            'q1_parcours'  : str   (texte libre parcours)
            'q2_domaines'  : list  (domaines cochés)
            'q3_niveaux'   : dict  (domaine → niveau 0-5)
            'q4_outils'    : list  (outils maîtrisés)
            'q5_experience': str   (texte libre expérience)
        }
        """
        print("\n🔍 ANALYSE SÉMANTIQUE EN COURS...")

        q1 = responses.get('q1_parcours', '')
        q2 = responses.get('q2_domaines', [])
        q3 = responses.get('q3_niveaux', {})
        q4 = responses.get('q4_outils', [])
        q5 = responses.get('q5_experience', '')

        # Encoder Q5 UNE SEULE FOIS pour tous les blocs
        if q5 and len(q5.split()) >= 10:
            self.q5_embedding = self.model.encode(
                q5, convert_to_tensor=True
            )
        else:
            self.q5_embedding = None

        # Calculer les similarités SBERT sur Q1 (vectorisé)
        similarities_q1 = self._sbert_similarities(q1)

        # Calculer le score de chaque bloc
        for bloc_id in range(1, 6):
            self._score_bloc(
                bloc_id, similarities_q1, q2, q3, q4, q5
            )

        # Coverage score global
        scores = [self.block_scores[f'bloc{i}']['score']
                  for i in range(1, 6)]
        self.coverage_score = float(np.mean(scores))

        # Recommandation des métiers
        self._recommend_jobs()

        print(f"\n✅ Analyse terminée !")
        print(f"   Coverage Score : {self.coverage_score:.1%}")


    # ============================================================
    # SIMILARITÉS SBERT (vectorisé — rapide)
    # ============================================================

    def _sbert_similarities(self, text: str) -> List[Dict]:
        """
        Calculer la similarité cosinus entre le texte utilisateur
        et les 259 compétences en UNE SEULE opération matricielle.
        """
        if not text or not text.strip():
            return []

        user_emb = self.model.encode(text, convert_to_tensor=True)

        # Calcul vectorisé : 1 opération pour 259 compétences
        sims = util.cos_sim(user_emb, self.competency_embeddings)[0]
        sims_np = sims.numpy()

        results = []
        for idx, (comp_id, sim) in enumerate(
            zip(self.competency_ids, sims_np)
        ):
            row = self.comp_index[comp_id]
            results.append({
                'competency_id'  : comp_id,
                'competency_name': row['Competency'],
                'block_id'       : int(row['BlockID']),
                'similarity'     : float(sim)
            })

        detected = [r for r in results if r['similarity'] > 0.3]
        print(f"   SBERT : {len(detected)} compétences détectées (seuil 0.3)")
        return results


    # ============================================================
    # SCORE PAR BLOC
    # ============================================================

    def _score_bloc(self, bloc_id, all_sims, q2, q3, q4, q5):
        """
        Score pondéré pour un bloc :
        40% SBERT + 30% Likert + 20% Outils + 10% Expérience
        """
        # --- 1. SBERT (40%) ---
        bloc_sims = [s for s in all_sims if s['block_id'] == bloc_id]
        detected  = [s for s in bloc_sims if s['similarity'] > 0.3]

        if detected:
            top10 = sorted(
                [s['similarity'] for s in detected], reverse=True
            )[:10]
            sbert_score = float(np.mean(top10))
        else:
            sbert_score = 0.0

        # --- 2. LIKERT (30%) ---
        likert_score = 0.0
        bloc_name    = NOMS_BLOCS[bloc_id]
        if bloc_name in q3:
            likert_score = q3[bloc_name] / 5.0

        # --- 3. OUTILS (20%) ---
        tools_score = self._tools_score(bloc_id, q4, q5 or '')

        # --- 4. EXPÉRIENCE (10%) ---
        exp_score = 0.0
        if self.q5_embedding is not None:
            # Récupérer les embeddings du bloc
            bloc_indices = [
                i for i, cid in enumerate(self.competency_ids)
                if self.comp_index[cid]['BlockID'] == bloc_id
            ]
            if bloc_indices:
                bloc_matrix = self.competency_embeddings[bloc_indices]
                sims_exp = util.cos_sim(
                    self.q5_embedding, bloc_matrix
                )[0].numpy()
                top5 = sorted(sims_exp, reverse=True)[:5]
                sem  = float(np.mean(top5))
                lng  = min(len((q5 or '').split()) / 50.0, 1.0)
                exp_score = 0.7 * sem + 0.3 * lng

        # --- SCORE FINAL ---
        score = (
            0.40 * sbert_score +
            0.30 * likert_score +
            0.20 * tools_score +
            0.10 * exp_score
        )

        self.block_scores[f'bloc{bloc_id}'] = {
            'score'      : score,
            'sbert'      : sbert_score,
            'likert'     : likert_score,
            'tools'      : tools_score,
            'experience' : exp_score,
            'detected'   : detected
        }
        self.detected_comps[f'bloc{bloc_id}'] = detected

        print(f"   Bloc {bloc_id} → {score:.3f} "
              f"(SBERT={sbert_score:.2f} "
              f"Likert={likert_score:.2f} "
              f"Outils={tools_score:.2f} "
              f"Exp={exp_score:.2f})")


    # ============================================================
    # SCORE OUTILS
    # ============================================================

    def _tools_score(self, bloc_id, q4_outils, texte_q1):
        """Calculer le score outils pour un bloc donné."""
        texte_lower  = texte_q1.lower()
        outils_trouves = set()

        for outil, blocs in self.tools_to_blocks.items():
            if bloc_id not in blocs:
                continue
            # Coché en Q4
            if outil in q4_outils:
                outils_trouves.add(outil)
                continue
            # Mentionné dans le texte Q1
            keywords = self.tool_keywords.get(outil, [])
            if any(kw in texte_lower for kw in keywords):
                outils_trouves.add(outil)

        # Max outils par bloc (basé sur notre liste)
        max_outils = {1: 6, 2: 5, 3: 2, 4: 6, 5: 3}.get(bloc_id, 5)
        return min(len(outils_trouves) / max_outils, 1.0)


    # ============================================================
    # RECOMMANDATION DES MÉTIERS
    # ============================================================

    def _recommend_jobs(self):
        """
        Calculer la compatibilité avec les 11 catégories de métiers
        et retourner le TOP 3.
        """
        # Compétences requises par catégorie (extraites des données LinkedIn)
        competences_par_metier = {}
        for metier in self.jobs_df['job_category'].unique():
            subset = self.jobs_df[
                self.jobs_df['job_category'] == metier
            ]['job_skills'].dropna()

            from collections import Counter
            tous = []
            for s in subset:
                tous.extend([
                    x.strip().lower()
                    for x in str(s).split(',')
                ])
            # Top 10 compétences du métier
            top10 = [skill for skill, _ in Counter(tous).most_common(10)]
            competences_par_metier[metier] = top10

        job_scores = []
        for metier, top_skills in competences_par_metier.items():
            score = self._job_match_score(metier, top_skills)
            nb_offres = len(self.jobs_df[
                self.jobs_df['job_category'] == metier
            ])
            job_scores.append({
                'job_title'   : metier,
                'match_score' : score,
                'nb_offres'   : nb_offres,
                'top_skills'  : top_skills[:5]
            })

        job_scores.sort(key=lambda x: x['match_score'], reverse=True)
        self.recommended_jobs = job_scores[:3]

        print("\n🏆 TOP 3 MÉTIERS RECOMMANDÉS :")
        for i, job in enumerate(self.recommended_jobs, 1):
            print(f"   {i}. {job['job_title']:<35} "
                  f"→ {job['match_score']:.1f}%")


    def _job_match_score(self, metier, top_skills):
        """
        Score de compatibilité entre le profil utilisateur
        et un métier, basé sur les compétences requises.
        """
        if not top_skills:
            return 0.0

        # Encoder les compétences requises du métier
        metier_emb = self.model.encode(
            ' '.join(top_skills), convert_to_tensor=True
        )

        # Comparer avec le profil utilisateur (Q1 + Q5 combinés)
        scores_blocs = [
            self.block_scores.get(f'bloc{i}', {}).get('score', 0)
            for i in range(1, 6)
        ]
        profil_score = float(np.mean(scores_blocs))

        # Boost si des compétences du métier ont été détectées
        tous_detectes = []
        for bloc_data in self.detected_comps.values():
            tous_detectes.extend([
                c['competency_name'] for c in bloc_data
            ])

        overlap = sum(
            1 for skill in top_skills
            if any(skill in det for det in tous_detectes)
        )
        boost = (overlap / len(top_skills)) * 0.2

        return min((profil_score + boost) * 100, 100.0)


    # ============================================================
    # RÉSULTATS
    # ============================================================

    def get_results(self) -> Dict:
        """Retourner tous les résultats de l'analyse."""
        return {
            'coverage_score'    : self.coverage_score,
            'block_scores'      : self.block_scores,
            'detected_comps'    : self.detected_comps,
            'recommended_jobs'  : self.recommended_jobs
        }

    def save_results(self):
        """Sauvegarder les résultats en JSON."""
        from datetime import datetime

        def convert(obj):
            if isinstance(obj, (np.integer, np.floating)):
                return float(obj)
            if isinstance(obj, np.ndarray):
                return obj.tolist()
            return obj

        os.makedirs('responses', exist_ok=True)
        ts      = datetime.now().strftime('%Y%m%d_%H%M%S')
        path    = f'responses/results_{ts}.json'
        results = self.get_results()

        import json
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False,
                      indent=2, default=convert)
        print(f"💾 Résultats sauvegardés : {path}")
