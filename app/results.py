"""
AISCA - Page de Résultats avec Visualisations Interactives
Compétences RNCP validées : C3.2 (C1, C3)

Visualisations Plotly :
- Radar Chart     : profil de compétences par bloc
- Bar Chart       : top compétences détectées
- Gauge Chart     : coverage score global
- Heatmap         : compatibilité métiers
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np


NOMS_BLOCS = {
    'bloc1': 'Data Analysis',
    'bloc2': 'ML Supervisé',
    'bloc3': 'ML Non Supervisé',
    'bloc4': 'NLP',
    'bloc5': 'Statistiques'
}

COULEURS_BLOCS = {
    'bloc1': '#667eea',
    'bloc2': '#764ba2',
    'bloc3': '#f093fb',
    'bloc4': '#4facfe',
    'bloc5': '#43e97b'
}


def display_results(results):
    """Afficher tous les résultats de l'analyse."""

    st.title("📊 Vos Résultats AISCA")

    # ============================================================
    # MÉTRIQUES PRINCIPALES
    # ============================================================

    coverage = results['coverage_score'] * 100
    top_job  = results['recommended_jobs'][0]

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            label="🎯 Coverage Score Global",
            value=f"{coverage:.0f}%",
            help="Score global de couverture de vos compétences"
        )

    with col2:
        st.metric(
            label="🏆 Métier Recommandé",
            value=top_job['job_title'],
            delta=f"{top_job['match_score']:.0f}% compatibilité"
        )

    with col3:
        total_comps = sum(
            len(results['detected_comps'].get(f'bloc{i}', []))
            for i in range(1, 6)
        )
        st.metric(
            label="🧠 Compétences Détectées",
            value=total_comps,
            help="Compétences identifiées automatiquement par SBERT"
        )

    st.markdown("---")

    # ============================================================
    # RADAR CHART — Profil de compétences
    # Fonctionnalité avancée : hover interactif, zoom
    # ============================================================

    st.markdown("### 🕸️ Votre Profil de Compétences")
    st.caption(
        "Le radar chart montre vos scores dans les 5 blocs techniques. "
        "Passez la souris sur les points pour voir les détails."
    )

    blocs      = list(NOMS_BLOCS.values())
    scores     = [
        results['block_scores'].get(f'bloc{i}', {}).get('score', 0) * 100
        for i in range(1, 6)
    ]
    # Fermer le radar
    blocs_radar  = blocs + [blocs[0]]
    scores_radar = scores + [scores[0]]

    fig_radar = go.Figure()

    # Zone remplie
    fig_radar.add_trace(go.Scatterpolar(
        r          = scores_radar,
        theta      = blocs_radar,
        fill       = 'toself',
        fillcolor  = 'rgba(102, 126, 234, 0.2)',
        line       = dict(color='#667eea', width=2),
        name       = 'Votre profil',
        hovertemplate = '<b>%{theta}</b><br>Score : %{r:.1f}%<extra></extra>'
    ))

    # Zone de référence (score parfait)
    fig_radar.add_trace(go.Scatterpolar(
        r         = [100] * len(blocs_radar),
        theta     = blocs_radar,
        fill      = 'toself',
        fillcolor = 'rgba(200, 200, 200, 0.1)',
        line      = dict(color='#cccccc', width=1, dash='dot'),
        name      = 'Score maximum',
        hovertemplate = '<b>%{theta}</b><br>Maximum : 100%<extra></extra>'
    ))

    fig_radar.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                ticksuffix='%',
                gridcolor='rgba(0,0,0,0.1)'
            ),
            angularaxis=dict(gridcolor='rgba(0,0,0,0.1)')
        ),
        showlegend  = True,
        height      = 450,
        title       = dict(
            text='Radar Chart — Scores par bloc technique',
            x=0.5
        )
    )

    st.plotly_chart(fig_radar, use_container_width=True)

    # ============================================================
    # GAUGE CHART — Coverage Score
    # Fonctionnalité avancée : jauge interactive avec zones colorées
    # ============================================================

    st.markdown("### 🎯 Coverage Score Global")

    fig_gauge = go.Figure(go.Indicator(
        mode  = "gauge+number+delta",
        value = coverage,
        delta = {'reference': 50, 'suffix': '%'},
        title = {'text': "Score Global de Compétences"},
        number= {'suffix': '%', 'font': {'size': 40}},
        gauge = {
            'axis'      : {'range': [0, 100], 'ticksuffix': '%'},
            'bar'       : {'color': '#667eea'},
            'steps'     : [
                {'range': [0, 30],  'color': '#ffebee'},
                {'range': [30, 60], 'color': '#fff3e0'},
                {'range': [60, 80], 'color': '#e8f5e9'},
                {'range': [80, 100],'color': '#e3f2fd'}
            ],
            'threshold' : {
                'line' : {'color': '#764ba2', 'width': 4},
                'thickness': 0.75,
                'value': 70
            }
        }
    ))

    fig_gauge.update_layout(height=300)
    st.plotly_chart(fig_gauge, use_container_width=True)

    # Interprétation
    if coverage < 30:
        st.warning("📚 Profil débutant — beaucoup de potentiel à développer !")
    elif coverage < 60:
        st.info("📈 Profil intermédiaire — vous progressez bien !")
    elif coverage < 80:
        st.success("Profil avancé — vous maîtrisez bien les fondamentaux !")
    else:
        st.success("⭐ Profil expert — vous êtes prêt pour les postes seniors !")

    st.markdown("---")

    # ============================================================
    # BAR CHART — Top compétences détectées par bloc
    # Fonctionnalité avancée : filtres par bloc, hover détaillé
    # ============================================================

    st.markdown("### 🧠 Compétences Détectées par SBERT")
    st.caption(
        "Ces compétences ont été détectées automatiquement "
        "dans vos textes via la similarité cosinus (seuil > 0.3). "
        "Utilisez le filtre pour explorer par bloc."
    )

    # Filtre par bloc (fonctionnalité avancée C3.2-C3)
    bloc_filtre = st.selectbox(
        "Filtrer par bloc :",
        ["Tous les blocs"] + list(NOMS_BLOCS.values()),
        key="filtre_bloc"
    )

    # Construire le dataframe des compétences détectées
    comp_data = []
    for bloc_key, comps in results['detected_comps'].items():
        bloc_nom = NOMS_BLOCS.get(bloc_key, bloc_key)
        couleur  = COULEURS_BLOCS.get(bloc_key, '#999')
        for comp in comps[:10]:  # Top 10 par bloc
            comp_data.append({
                'Compétence': comp['competency_name'],
                'Similarité': round(comp['similarity'] * 100, 1),
                'Bloc'      : bloc_nom,
                'Couleur'   : couleur
            })

    if comp_data:
        df_comps = pd.DataFrame(comp_data)

        # Appliquer le filtre
        if bloc_filtre != "Tous les blocs":
            df_filtre = df_comps[df_comps['Bloc'] == bloc_filtre]
        else:
            df_filtre = df_comps

        df_filtre = df_filtre.sort_values('Similarité', ascending=True)

        if len(df_filtre) > 0:
            fig_bar = px.bar(
                df_filtre,
                x           = 'Similarité',
                y           = 'Compétence',
                color       = 'Bloc',
                orientation = 'h',
                title       = f"Compétences détectées — {bloc_filtre}",
                labels      = {'Similarité': 'Score de similarité (%)'},
                color_discrete_map={
                    v: COULEURS_BLOCS[k]
                    for k, v in NOMS_BLOCS.items()
                },
                hover_data  = ['Bloc', 'Similarité']
            )

            fig_bar.update_layout(
                height     = max(300, len(df_filtre) * 25 + 100),
                xaxis_range= [0, 100],
                showlegend = True
            )

            # Ligne seuil 0.3
            fig_bar.add_vline(
                x          = 30,
                line_dash  = "dash",
                line_color = "red",
                annotation_text = "Seuil 30%",
                annotation_position="top"
            )

            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.info("Aucune compétence détectée pour ce bloc.")
    else:
        st.info("Aucune compétence détectée. Répondez aux questions avec plus de détails.")

    st.markdown("---")

    # ============================================================
    # HEATMAP — Compatibilité métiers
    # Fonctionnalité avancée : heatmap interactive avec hover
    # ============================================================

    st.markdown("### 🏆 Compatibilité avec les Métiers Data")
    st.caption(
        "La heatmap montre votre compatibilité avec chaque métier "
        "en fonction de vos scores par bloc."
    )

    # Construire la matrice
    jobs     = results['recommended_jobs']
    all_jobs = jobs[:5] if len(jobs) >= 5 else jobs

    job_names   = [j['job_title'] for j in all_jobs]
    bloc_labels = list(NOMS_BLOCS.values())

    matrix = []
    for job in all_jobs:
        row = [
            results['block_scores'].get(f'bloc{i}', {}).get('score', 0) * 100
            for i in range(1, 6)
        ]
        matrix.append(row)

    fig_heatmap = go.Figure(data=go.Heatmap(
        z             = matrix,
        x             = bloc_labels,
        y             = job_names,
        colorscale    = 'Blues',
        text          = [[f"{v:.0f}%" for v in row] for row in matrix],
        texttemplate  = "%{text}",
        textfont      = {"size": 12},
        hovertemplate = (
            '<b>%{y}</b><br>'
            'Bloc : %{x}<br>'
            'Score : %{z:.1f}%<extra></extra>'
        )
    ))

    fig_heatmap.update_layout(
        title  = 'Heatmap — Scores par bloc pour chaque métier',
        height = 300,
        xaxis  = dict(side='bottom')
    )

    st.plotly_chart(fig_heatmap, use_container_width=True)

    # ============================================================
    # TOP 3 MÉTIERS RECOMMANDÉS
    # ============================================================

    st.markdown("### 🥇 Top 3 Métiers Recommandés")

    for i, job in enumerate(results['recommended_jobs']):
        medals = ['🥇', '🥈', '🥉']
        medal  = medals[i] if i < 3 else '•'
        score  = job['match_score']

        with st.expander(
            f"{medal} {job['job_title']} — {score:.0f}% de compatibilité",
            expanded=(i == 0)
        ):
            # Barre de progression
            st.progress(score / 100)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Compatibilité", f"{score:.0f}%")
            with col2:
                st.metric(
                    "Offres LinkedIn",
                    f"{job.get('nb_offres', 0):,}",
                    help="Nombre d'offres dans notre dataset LinkedIn 2024"
                )

    st.markdown("---")

    # ============================================================
    # PLAN DE PROGRESSION ET BIO
    # ============================================================

    if results.get('progression_plan'):
        st.markdown("### 📈 Votre Plan de Progression Personnalisé")
        st.caption("Généré par GPT-4o-mini basé sur votre profil")
        st.markdown(results['progression_plan'])
        st.markdown("---")

    if results.get('professional_bio'):
        st.markdown("### 💼 Votre Bio Professionnelle LinkedIn")
        st.caption(
            "Généré par GPT-4o-mini — "
            "copiez-collez directement dans votre profil LinkedIn"
        )
        st.info(results['professional_bio'])

        if st.button("📋 Copier la bio", use_container_width=False):
            st.code(results['professional_bio'])
            st.success("✅ Bio affichée — sélectionnez et copiez !")

    st.markdown("---")

    # Bouton recommencer
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button(
            "🔄 Recommencer l'évaluation",
            use_container_width=True
        ):
            st.session_state.page                   = 'questionnaire'
            st.session_state.questionnaire_completed = False
            st.session_state.analysis_results        = None
            st.session_state.responses = {
                'q1_parcours'  : '',
                'q2_domaines'  : [],
                'q3_niveaux'   : {},
                'q4_outils'    : [],
                'q5_experience': ''
            }
            st.rerun()
