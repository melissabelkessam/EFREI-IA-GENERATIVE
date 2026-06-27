"""
AISCA - Questionnaire Adaptatif
5 questions pour évaluer le profil data science de l'utilisateur.
"""

import streamlit as st


def main():
    st.title("📝 Évaluation de vos Compétences Data")
    st.markdown("Répondez aux 5 questions pour découvrir votre profil.")

    # Barre de progression
    questions_remplies = 0
    if st.session_state.responses['q1_parcours']:
        questions_remplies += 1
    if st.session_state.responses['q2_domaines']:
        questions_remplies += 1
    if st.session_state.responses['q3_niveaux']:
        questions_remplies += 1
    if st.session_state.responses['q4_outils']:
        questions_remplies += 1
    if st.session_state.responses['q5_experience']:
        questions_remplies += 1

    st.progress(questions_remplies / 5)
    st.caption(f"{questions_remplies}/5 questions complétées")
    st.markdown("---")

    # ============================================================
    # Q1 — PARCOURS PROFESSIONNEL
    # ============================================================

    st.markdown("### Question 1 — Décris ton parcours")
    st.caption(
        "Parle de ton expérience, tes formations, tes projets data. "
        "Plus tu es précis, plus l'analyse sera juste. (minimum 20 mots)"
    )

    q1 = st.text_area(
        label="Ton parcours",
        value=st.session_state.responses['q1_parcours'],
        height=150,
        placeholder="Ex: J'ai 2 ans d'expérience en data science. "
                    "J'ai travaillé sur des projets de machine learning "
                    "avec Python, scikit-learn et TensorFlow...",
        label_visibility="collapsed"
    )

    # Compter les mots
    nb_mots = len(q1.split()) if q1.strip() else 0
    if nb_mots > 0:
        if nb_mots < 20:
            st.warning(f"⚠️ {nb_mots} mots — écris au moins 20 mots")
        else:
            st.success(f"✅ {nb_mots} mots")

    st.session_state.responses['q1_parcours'] = q1
    st.markdown("---")

    # ============================================================
    # Q2 — DOMAINES D'EXPERTISE
    # ============================================================

    st.markdown("### Question 2 — Tes domaines de compétences")
    st.caption("Coche les domaines que tu maîtrises.")

    domaines = [
        "Data Analysis & Visualization",
        "Machine Learning Supervisé",
        "Machine Learning Non Supervisé",
        "NLP (Natural Language Processing)",
        "Statistiques & Mathématiques"
    ]

    domaines_coches = []
    cols = st.columns(2)
    for i, domaine in enumerate(domaines):
        col = cols[i % 2]
        with col:
            checked = domaine in st.session_state.responses['q2_domaines']
            if st.checkbox(domaine, value=checked, key=f"q2_{i}"):
                domaines_coches.append(domaine)

    st.session_state.responses['q2_domaines'] = domaines_coches

    if domaines_coches:
        st.success(f"✅ {len(domaines_coches)} domaine(s) sélectionné(s)")
    st.markdown("---")

    # ============================================================
    # Q3 — NIVEAUX PAR DOMAINE
    # ============================================================

    st.markdown("### Question 3 — Ton niveau dans chaque domaine")
    st.caption("Note ton niveau de 0 (débutant) à 5 (expert).")

    niveaux = {}

    if not domaines_coches:
        st.info(
            "ℹ️ Coche d'abord des domaines en Question 2 "
            "pour noter ton niveau."
        )
    else:
        for domaine in domaines_coches:
            niveau_actuel = st.session_state.responses[
                'q3_niveaux'
            ].get(domaine, 0)

            niveau = st.slider(
                label=domaine,
                min_value=0,
                max_value=5,
                value=niveau_actuel,
                key=f"q3_{domaine}",
                help="0 = débutant | 3 = intermédiaire | 5 = expert"
            )
            niveaux[domaine] = niveau

            # Afficher le niveau en texte
            labels = {
                0: "🔘 Aucune connaissance",
                1: "🟡 Débutant",
                2: "🟠 Notions de base",
                3: "🟢 Intermédiaire",
                4: "🔵 Avancé",
                5: "⭐ Expert"
            }
            st.caption(labels[niveau])

    st.session_state.responses['q3_niveaux'] = niveaux
    st.markdown("---")

    # ============================================================
    # Q4 — OUTILS MAÎTRISÉS
    # ============================================================

    st.markdown("### Question 4 — Les outils que tu maîtrises")
    st.caption("Coche les outils que tu utilises régulièrement.")

    outils_disponibles = [
        "Python",
        "SQL",
        "Excel",
        "Tableau",
        "Power BI",
        "Matplotlib / Seaborn / Plotly",
        "Pandas / NumPy",
        "Scikit-learn",
        "TensorFlow / Keras",
        "PyTorch",
        "XGBoost / LightGBM",
        "NLTK / spaCy",
        "Transformers / HuggingFace",
        "BERT / GPT / LLM",
        "SBERT",
        "OpenAI API",
        "SciPy / Statsmodels",
        "R / RStudio"
    ]

    outils_coches = []
    cols = st.columns(3)
    for i, outil in enumerate(outils_disponibles):
        col = cols[i % 3]
        with col:
            checked = outil in st.session_state.responses['q4_outils']
            if st.checkbox(outil, value=checked, key=f"q4_{i}"):
                outils_coches.append(outil)

    st.session_state.responses['q4_outils'] = outils_coches

    if outils_coches:
        st.success(f"✅ {len(outils_coches)} outil(s) sélectionné(s)")
    st.markdown("---")

    # ============================================================
    # Q5 — EXPÉRIENCE DÉTAILLÉE
    # ============================================================

    st.markdown("### Question 5 — Décris ton expérience")
    st.caption(
        "Décris un projet ou une expérience concrète. "
        "Mentionne les techniques, outils et résultats obtenus. "
        "(minimum 20 mots)"
    )

    q5 = st.text_area(
        label="Ton expérience",
        value=st.session_state.responses['q5_experience'],
        height=150,
        placeholder="Ex: J'ai développé un modèle de classification "
                    "de textes avec BERT pour analyser les avis clients. "
                    "J'ai atteint 92% de précision sur le dataset de test...",
        label_visibility="collapsed"
    )

    nb_mots_q5 = len(q5.split()) if q5.strip() else 0
    if nb_mots_q5 > 0:
        if nb_mots_q5 < 20:
            st.warning(f"⚠️ {nb_mots_q5} mots — écris au moins 20 mots")
        else:
            st.success(f"✅ {nb_mots_q5} mots")

    st.session_state.responses['q5_experience'] = q5
    st.markdown("---")

    # ============================================================
    # BOUTON DE VALIDATION
    # ============================================================

    # Vérifier que tout est rempli
    pret = (
        len(q1.split()) >= 20 and
        len(domaines_coches) > 0 and
        len(niveaux) > 0 and
        len(outils_coches) > 0 and
        len(q5.split()) >= 20
    )

    if pret:
        st.success("✅ Questionnaire complet ! Tu peux lancer l'analyse.")
        if st.button(
            "🚀 Lancer l'Analyse Sémantique",
            use_container_width=True,
            type="primary"
        ):
            st.session_state.questionnaire_completed = True
            st.session_state.page = 'analysis'
            st.rerun()
    else:
        st.info(
            "ℹ️ Complète toutes les questions pour lancer l'analyse. "
            "Les textes doivent avoir au moins 20 mots."
        )
