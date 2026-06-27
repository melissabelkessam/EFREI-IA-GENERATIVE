"""
AISCA - Application Principale Streamlit
Agent Intelligent Sémantique et Génératif
pour la Cartographie des Compétences et la Recommandation de Métiers

Auteurs : Melissa Belkessam & Amelia Boukri
EFREI Master Expert en Ingénierie de Données 2025-2026
"""

import streamlit as st
import sys
from pathlib import Path

# Ajouter le dossier racine au path
sys.path.append(str(Path(__file__).parent.parent))

# Configuration de la page
st.set_page_config(
    page_title = "AISCA - Cartographie des Compétences",
    page_icon  = "🎓",
    layout     = "wide",
    initial_sidebar_state = "expanded"
)
from app.styles import CSS
st.markdown(CSS, unsafe_allow_html=True)


# ============================================================
# CACHE STREAMLIT — SBERT chargé UNE SEULE FOIS
# ============================================================

@st.cache_resource(show_spinner=False)
def load_analyzer():
    """
    Charger le SemanticAnalyzer avec cache Streamlit.
    Le modèle SBERT reste en mémoire entre les reruns.
    Premier chargement : ~30s | Suivants : instantané
    """
    from app.semantic_analysis import SemanticAnalyzer
    return SemanticAnalyzer()


# ============================================================
# SESSION STATE — Variables globales de l'app
# ============================================================

def init_session():
    """Initialiser les variables de session."""
    if 'page' not in st.session_state:
        st.session_state.page = 'accueil'

    if 'responses' not in st.session_state:
        st.session_state.responses = {
            'q1_parcours'  : '',
            'q2_domaines'  : [],
            'q3_niveaux'   : {},
            'q4_outils'    : [],
            'q5_experience': ''
        }

    if 'questionnaire_completed' not in st.session_state:
        st.session_state.questionnaire_completed = False

    if 'analysis_results' not in st.session_state:
        st.session_state.analysis_results = None


# ============================================================
# SIDEBAR — Navigation
# ============================================================

def sidebar():
    """Barre de navigation latérale."""
    with st.sidebar:
        st.markdown("## 🎓 AISCA")
        st.caption("Agent Intelligent Sémantique")
        st.markdown("---")

        # Progression
        st.markdown("### 📋 Progression")

        etapes = [
            ("🏠 Accueil",       "accueil",       True),
            ("📝 Questionnaire", "questionnaire",  True),
            ("🔍 Analyse",       "analyse",
             st.session_state.questionnaire_completed),
            ("📊 Résultats",     "resultats",
             st.session_state.analysis_results is not None),
        ]

        for label, page, disponible in etapes:
            actif = st.session_state.page == page
            if actif:
                st.markdown(f"**→ {label}**")
            elif disponible:
                if st.button(label, use_container_width=True,
                             key=f"nav_{page}"):
                    st.session_state.page = page
                    st.rerun()
            else:
                st.markdown(
                    f"<span style='color:gray'>🔒 {label}</span>",
                    unsafe_allow_html=True
                )

        st.markdown("---")
        st.caption("EFREI 2025-2026")
        st.caption("RNCP40875")


# ============================================================
# PAGE ACCUEIL
# ============================================================

def page_accueil():
    """Page d'accueil de l'application."""

    st.title("🎓 AISCA")
    st.subheader(
        "Agent Intelligent Sémantique et Génératif\n"
        "pour la Cartographie des Compétences Data"
    )

    st.markdown("---")

    # Présentation
    st.markdown("""
    **AISCA** évalue vos compétences en Data Science via un questionnaire
    intelligent et vous recommande les métiers les plus adaptés à votre profil.
    """)

    # 3 colonnes de présentation
    col1, col2, col3 = st.columns(3)

    with col1:
        st.info(
            "**📝 5 Questions**\n\n"
            "Un questionnaire adaptatif qui évalue "
            "votre profil data en quelques minutes."
        )

    with col2:
        st.info(
            "**🧠 Analyse SBERT**\n\n"
            "Intelligence artificielle qui détecte "
            "automatiquement vos compétences."
        )

    with col3:
        st.info(
            "**🎯 Recommandation**\n\n"
            "Top 3 métiers data adaptés à votre profil "
            "parmi 11 catégories LinkedIn."
        )

    st.markdown("---")

    # Stats
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Compétences", "259", help="Issues de LinkedIn 2024")
    with col2:
        st.metric("Blocs techniques", "5")
    with col3:
        st.metric("Métiers analysés", "11", help="Catégories LinkedIn")
    with col4:
        st.metric("Offres LinkedIn", "5 834", help="Données réelles Jan 2024")

    st.markdown("---")

    # Bouton démarrer
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button(
            "🚀 Commencer l'évaluation",
            use_container_width=True,
            type="primary"
        ):
            st.session_state.page = 'questionnaire'
            st.rerun()


# ============================================================
# PAGE ANALYSE
# ============================================================

def page_analyse():
    """Page d'analyse sémantique."""

    st.title("🔍 Analyse Sémantique en Cours")
    st.markdown(
        "SBERT analyse vos réponses et calcule "
        "votre profil de compétences."
    )

    progress = st.progress(0)
    status   = st.empty()

    try:
        # Chargement SBERT (depuis cache Streamlit)
        status.text("📥 Chargement du moteur SBERT...")
        progress.progress(10)
        analyzer = load_analyzer()

        # Analyse sémantique
        status.text("🧠 Analyse sémantique de vos réponses...")
        progress.progress(30)
        analyzer.analyze(st.session_state.responses)

        # Scores calculés
        status.text("📊 Calcul des scores par bloc...")
        progress.progress(50)
        results = analyzer.get_results()

        # Génération GPT
        status.text("🤖 Génération du plan de progression (GPT-4o-mini)...")
        progress.progress(70)

        from app.openai_helper import (
            generate_progression_plan,
            generate_professional_bio,
            evaluate_output_quality
        )

        plan = generate_progression_plan(results)
        results['progression_plan'] = plan

        # Évaluation qualité plan
        qualite_plan = evaluate_output_quality(plan, 'plan')
        results['qualite_plan'] = qualite_plan

        status.text("📝 Génération de la bio professionnelle...")
        progress.progress(85)

        bio = generate_professional_bio(results)
        results['professional_bio'] = bio

        # Évaluation qualité bio
        qualite_bio = evaluate_output_quality(bio, 'bio')
        results['qualite_bio'] = qualite_bio

        # Sauvegarde
        status.text("💾 Sauvegarde des résultats...")
        progress.progress(95)
        analyzer.save_results()

        progress.progress(100)
        status.text("✅ Analyse terminée !")

        # Stocker dans session
        st.session_state.analysis_results = results

        st.success("✅ Analyse terminée avec succès !")

        # Aperçu rapide
        col1, col2 = st.columns(2)
        with col1:
            st.metric(
                "Coverage Score",
                f"{results['coverage_score']*100:.0f}%"
            )
        with col2:
            top = results['recommended_jobs'][0]
            st.metric(
                "Métier recommandé",
                top['job_title'],
                f"{top['match_score']:.0f}%"
            )

        # Bouton résultats
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button(
                "📊 Voir les Résultats Complets",
                use_container_width=True,
                type="primary"
            ):
                st.session_state.page = 'resultats'
                st.rerun()

    except Exception as e:
        st.error(f"❌ Erreur lors de l'analyse : {str(e)}")
        st.exception(e)
        if st.button("🔙 Retour au questionnaire"):
            st.session_state.page = 'questionnaire'
            st.rerun()


# ============================================================
# MAIN — Point d'entrée
# ============================================================

def main():
    """Fonction principale — router entre les pages."""
    init_session()
    sidebar()

    page = st.session_state.page

    if page == 'accueil':
        page_accueil()

    elif page == 'questionnaire':
        from app import questionnaire as questionnaire_module
        questionnaire_module.main()


    elif page == 'analyse':
        if not st.session_state.questionnaire_completed:
            st.warning("⚠️ Complète d'abord le questionnaire !")
            if st.button("📝 Aller au questionnaire"):
                st.session_state.page = 'questionnaire'
                st.rerun()
        else:
            page_analyse()

    elif page == 'resultats':
        if st.session_state.analysis_results is None:
            st.warning("⚠️ Aucun résultat disponible.")
            if st.button("🔍 Lancer l'analyse"):
                st.session_state.page = 'analyse'
                st.rerun()
        else:
            from app.results import display_results
            display_results(st.session_state.analysis_results)

    else:
        st.error(f"Page inconnue : {page}")


if __name__ == "__main__":
    main()
