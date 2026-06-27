"""
AISCA - Styles CSS
Design professionnel mode clair avec couleurs modernes
"""

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

/* Global */
* {
    font-family: 'Inter', sans-serif;
}

/* Fond principal */
.main .block-container {
    padding: 2rem 3rem;
    max-width: 1200px;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
    padding: 1.5rem 1rem;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

[data-testid="stSidebar"] .stButton > button {
    background: rgba(255,255,255,0.15) !important;
    border: 1px solid rgba(255,255,255,0.3) !important;
    color: white !important;
    border-radius: 10px !important;
    font-weight: 500 !important;
    transition: all 0.2s ease !important;
    width: 100% !important;
    margin: 3px 0 !important;
}

[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(255,255,255,0.25) !important;
    transform: translateX(4px) !important;
}

/* Titre principal */
h1 {
    background: linear-gradient(135deg, #667eea, #764ba2);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 2.5rem !important;
    font-weight: 700 !important;
}

h2, h3 {
    color: #2d3748 !important;
    font-weight: 600 !important;
}

/* Cards métriques */
[data-testid="metric-container"] {
    background: white;
    border-radius: 16px;
    padding: 1.2rem !important;
    box-shadow: 0 4px 20px rgba(102,126,234,0.12);
    border: 1px solid rgba(102,126,234,0.15);
    transition: transform 0.2s ease;
}

[data-testid="metric-container"]:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 25px rgba(102,126,234,0.2);
}

[data-testid="stMetricLabel"] {
    font-size: 0.85rem !important;
    color: #718096 !important;
    font-weight: 500 !important;
}

[data-testid="stMetricValue"] {
    font-size: 1.8rem !important;
    font-weight: 700 !important;
    color: #667eea !important;
}

/* Bouton principal */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #667eea, #764ba2) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.75rem 2rem !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 4px 15px rgba(102,126,234,0.4) !important;
}

.stButton > button[kind="primary"]:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(102,126,234,0.5) !important;
}

/* Boutons secondaires */
.stButton > button:not([kind="primary"]) {
    border-radius: 10px !important;
    border: 1.5px solid #667eea !important;
    color: #667eea !important;
    font-weight: 500 !important;
    transition: all 0.2s ease !important;
}

.stButton > button:not([kind="primary"]):hover {
    background: #667eea !important;
    color: white !important;
}

/* Zones de texte */
.stTextArea textarea {
    border-radius: 12px !important;
    border: 1.5px solid #e2e8f0 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.95rem !important;
    transition: border-color 0.2s ease !important;
    padding: 1rem !important;
}

.stTextArea textarea:focus {
    border-color: #667eea !important;
    box-shadow: 0 0 0 3px rgba(102,126,234,0.15) !important;
}

/* Checkboxes */
.stCheckbox {
    background: white;
    border-radius: 10px;
    padding: 0.5rem 0.75rem;
    border: 1px solid #e2e8f0;
    margin: 3px 0;
    transition: all 0.2s ease;
}

.stCheckbox:hover {
    border-color: #667eea;
    background: #f7f8ff;
}

/* Sliders */
.stSlider [data-baseweb="slider"] {
    margin-top: 0.5rem;
}

/* Messages */
.stSuccess {
    border-radius: 12px !important;
    border-left: 4px solid #48bb78 !important;
}

.stWarning {
    border-radius: 12px !important;
    border-left: 4px solid #ed8936 !important;
}

.stInfo {
    border-radius: 12px !important;
    border-left: 4px solid #667eea !important;
}

.stError {
    border-radius: 12px !important;
    border-left: 4px solid #fc8181 !important;
}

/* Expanders */
.streamlit-expanderHeader {
    background: white !important;
    border-radius: 12px !important;
    border: 1px solid #e2e8f0 !important;
    font-weight: 600 !important;
    color: #2d3748 !important;
    padding: 0.75rem 1rem !important;
}

.streamlit-expanderHeader:hover {
    border-color: #667eea !important;
    color: #667eea !important;
}

/* Progress bar */
.stProgress > div > div {
    background: linear-gradient(90deg, #667eea, #764ba2) !important;
    border-radius: 10px !important;
}

/* Selectbox */
.stSelectbox select {
    border-radius: 10px !important;
    border: 1.5px solid #e2e8f0 !important;
}

/* Séparateur */
hr {
    border: none !important;
    border-top: 1px solid #e2e8f0 !important;
    margin: 1.5rem 0 !important;
}

/* Cacher footer Streamlit */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
.stDeployButton {display: none;}

/* Cards info page accueil */
.stInfo {
    background: linear-gradient(135deg, #f0f4ff, #f8f0ff) !important;
    border: 1px solid rgba(102,126,234,0.2) !important;
}
</style>
"""
