"""
acc cameo - Plateforme d'Analyse Énergétique
Version 4.1 - HP/HC + Stratégie simplifiée
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import time
import warnings
warnings.filterwarnings('ignore')

# =====================================================
# CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="ACC-Cameo",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# CONSTANTES
# =====================================================

COLORS = {
    'primary': '#0052CC',
    'primary_dark': '#003D99',
    'success': '#00875A',
    'success_light': '#E3FCEF',
    'warning': '#FF8B00',
    'warning_light': '#FFFAE6',
    'danger': '#DE350B',
    'danger_light': '#FFEBE6',
    'dark': '#172B4D',
    'text': '#344563',
    'text_secondary': '#5E6C84',
    'text_muted': '#97A0AF',
    'border': '#DFE1E6',
    'background': '#FAFBFC',
    'white': '#FFFFFF',
    'consumption': '#E84855',
    'production': '#00A878',
    'autoconso': '#0066FF',
    'surplus': '#FFB800',
    'hc': '#6366F1',
    'hp': '#F59E0B',
}

# Facteurs saisonniers corrigés
PROD_FACTORS = {
    1: 0.35, 2: 0.50, 3: 0.70, 4: 0.85, 5: 0.95, 6: 1.00,
    7: 1.00, 8: 0.95, 9: 0.80, 10: 0.55, 11: 0.38, 12: 0.30
}

CONSO_FACTORS = {
    1: 1.35, 2: 1.30, 3: 1.15, 4: 1.00, 5: 0.90, 6: 0.85,
    7: 0.85, 8: 0.85, 9: 0.90, 10: 1.05, 11: 1.20, 12: 1.35
}

MONTHS = ['Jan', 'Fév', 'Mar', 'Avr', 'Mai', 'Juin', 'Juil', 'Août', 'Sep', 'Oct', 'Nov', 'Déc']
MONTHS_FULL = ['Janvier', 'Février', 'Mars', 'Avril', 'Mai', 'Juin',
               'Juillet', 'Août', 'Septembre', 'Octobre', 'Novembre', 'Décembre']
DAYS_IN_MONTH = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

SEASONS = {'Été': [6, 7, 8], 'Automne': [9, 10, 11], 'Hiver': [12, 1, 2], 'Printemps': [3, 4, 5]}

# =====================================================
# STYLES CSS OPTIMISÉS - CONTRASTE GARANTI
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

/* ===== FORCE LIGHT THEME ===== */
:root {
    color-scheme: light !important;
}

[data-theme="dark"], 
[data-testid="stAppViewContainer"],
[data-testid="stHeader"],
.stApp {
    background: #F8F9FA !important;
    background-color: #F8F9FA !important;
}

/* ===== BASE ===== */
.stApp {
    font-family: 'Inter', sans-serif !important;
    background: #F8F9FA !important;
}

/* Force dark text on light background */
.stApp, .stApp *, 
[data-testid="stAppViewContainer"] *,
.main * {
    color: #1a1a2e !important;
}

/* Headers */
h1, h2, h3, h4, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
    font-family: 'JetBrains Mono', monospace !important;
    color: #1a1a2e !important;
    font-weight: 600 !important;
}

/* Paragraphs and text */
p, span, div, label, .stMarkdown p, .stMarkdown span {
    color: #2d3748 !important;
}

/* ===== METRIC CARDS ===== */
.metric-card {
    background: #ffffff !important;
    padding: 1.2rem;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    border: 1px solid #e2e8f0;
    margin-bottom: 0.8rem;
}

.metric-label {
    font-size: 0.72rem !important;
    font-weight: 600 !important;
    color: #64748b !important;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 4px;
}

.metric-value {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 1.65rem !important;
    font-weight: 700 !important;
    color: #0f172a !important;
    line-height: 1.2;
}

.metric-unit {
    font-size: 0.9rem !important;
    font-weight: 500 !important;
    color: #64748b !important;
    margin-left: 2px;
}

.metric-delta {
    font-size: 0.72rem !important;
    font-weight: 600 !important;
    padding: 4px 10px;
    border-radius: 20px;
    display: inline-block;
    margin-top: 6px;
}

.delta-positive { 
    background: #dcfce7 !important; 
    color: #166534 !important; 
}
.delta-negative { 
    background: #fee2e2 !important; 
    color: #991b1b !important; 
}
.delta-neutral { 
    background: #f1f5f9 !important; 
    color: #475569 !important; 
}

/* ===== SIDEBAR - FORCE LIGHT THEME ===== */
section[data-testid="stSidebar"] {
    background: #ffffff !important;
    background-color: #ffffff !important;
}

section[data-testid="stSidebar"] > div {
    background: #ffffff !important;
    background-color: #ffffff !important;
}

section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
    background: #ffffff !important;
}

section[data-testid="stSidebar"] * {
    color: #1e293b !important;
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] .stMarkdown h1,
section[data-testid="stSidebar"] .stMarkdown h2,
section[data-testid="stSidebar"] .stMarkdown h3 {
    color: #0f172a !important;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] div {
    color: #1e293b !important;
}

/* File Uploader in Sidebar */
section[data-testid="stSidebar"] [data-testid="stFileUploader"] {
    background: #f8fafc !important;
    border: 2px dashed #cbd5e1 !important;
    border-radius: 10px !important;
    padding: 1rem !important;
}

section[data-testid="stSidebar"] [data-testid="stFileUploader"] * {
    color: #475569 !important;
}

section[data-testid="stSidebar"] [data-testid="stFileUploader"] button {
    background: #0052CC !important;
    color: #ffffff !important;
    border: none !important;
}

section[data-testid="stSidebar"] [data-testid="stFileUploader"] small {
    color: #64748b !important;
}

/* Uploaded file info */
section[data-testid="stSidebar"] [data-testid="stFileUploaderFile"] {
    background: #f1f5f9 !important;
    border-radius: 8px !important;
}

section[data-testid="stSidebar"] [data-testid="stFileUploaderFile"] * {
    color: #1e293b !important;
}

/* Number inputs in sidebar */
section[data-testid="stSidebar"] input {
    background: #f8fafc !important;
    color: #1e293b !important;
    border: 1px solid #e2e8f0 !important;
}

section[data-testid="stSidebar"] .stNumberInput input {
    color: #1e293b !important;
    background: #ffffff !important;
}

/* Divider in sidebar */
section[data-testid="stSidebar"] hr {
    border-color: #e2e8f0 !important;
    background: #e2e8f0 !important;
}

/* ===== FORM ELEMENTS ===== */
.stSelectbox label, 
.stMultiSelect label, 
.stSlider label,
.stNumberInput label, 
.stRadio label,
.stTextInput label,
.stFileUploader label {
    color: #1e293b !important;
    font-weight: 500 !important;
}

.stSelectbox > div > div,
.stMultiSelect > div > div {
    color: #1e293b !important;
    background: #ffffff !important;
}

/* Radio buttons */
.stRadio > div {
    color: #1e293b !important;
}

.stRadio > div > label {
    color: #1e293b !important;
}

/* Slider values */
.stSlider > div > div > div {
    color: #1e293b !important;
}

/* Number input */
.stNumberInput > div > div > input {
    color: #1e293b !important;
}

/* ===== TABS ===== */
.stTabs [data-baseweb="tab-list"] {
    gap: 0;
    background: #ffffff !important;
    padding: 4px;
    border-radius: 10px;
    border: 1px solid #e2e8f0;
}

.stTabs [data-baseweb="tab"] {
    font-weight: 500 !important;
    padding: 10px 20px;
    border-radius: 8px;
    color: #64748b !important;
    background: transparent !important;
}

.stTabs [aria-selected="true"] {
    background: #0052CC !important;
    color: #ffffff !important;
}

/* ===== BUTTONS ===== */
.stButton > button {
    font-weight: 600 !important;
    padding: 10px 24px;
    border-radius: 8px;
    background: #0052CC !important;
    color: #ffffff !important;
    border: none !important;
}

.stButton > button:hover {
    background: #003d99 !important;
    color: #ffffff !important;
}

/* ===== EXPANDER ===== */
.streamlit-expanderHeader {
    color: #1e293b !important;
    font-weight: 500 !important;
    background: #f8fafc !important;
}

.streamlit-expanderContent {
    background: #ffffff !important;
}

.streamlit-expanderContent * {
    color: #1e293b !important;
}

/* ===== INFO/WARNING/SUCCESS BOXES ===== */
.stAlert {
    background: #f0f9ff !important;
    border: 1px solid #bae6fd !important;
}

.stAlert * {
    color: #0c4a6e !important;
}

/* ===== SEGMENT BOXES ===== */
.segment-box {
    background: #ffffff !important;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 1rem;
    text-align: center;
}

.segment-box * {
    color: #1e293b !important;
}

.segment-title {
    font-weight: 700 !important;
    color: #0f172a !important;
    font-size: 0.9rem;
    margin-bottom: 8px;
}

.segment-value {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 1.1rem !important;
    color: #0052CC !important;
    font-weight: 600 !important;
}

/* ===== ROI CARD ===== */
.roi-card {
    padding: 1.5rem;
    border-radius: 12px;
    text-align: center;
    color: white !important;
}

.roi-card * {
    color: white !important;
}

.roi-card .value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 2.2rem;
    font-weight: 700;
}

.roi-card .label {
    font-size: 0.85rem;
    opacity: 0.9;
}

/* ===== DATAFRAME ===== */
.stDataFrame {
    color: #1e293b !important;
}

.stDataFrame * {
    color: #1e293b !important;
}

/* ===== METRIC (native) ===== */
[data-testid="stMetricValue"] {
    color: #0f172a !important;
}

[data-testid="stMetricLabel"] {
    color: #64748b !important;
}

[data-testid="stMetricDelta"] {
    color: #166534 !important;
}

/* ===== CAPTION ===== */
.stCaption, caption {
    color: #64748b !important;
}

/* ===== DIVIDER ===== */
hr {
    border-color: #e2e8f0 !important;
}

/* ===== FOOTER ===== */
.footer {
    text-align: center;
    padding: 1.5rem;
    margin-top: 2rem;
}

.footer * {
    color: #94a3b8 !important;
}

.footer .brand {
    font-family: 'JetBrains Mono', monospace !important;
    color: #64748b !important;
    font-weight: 500;
}

/* ===== SPINNER ===== */
.stSpinner > div {
    color: #0052CC !important;
}

/* ===== HIDE STREAMLIT BRANDING ===== */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* ===== PLOTLY OVERRIDE ===== */
.js-plotly-plot .plotly .modebar {
    background: transparent !important;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# FONCTIONS UTILITAIRES
# =====================================================

def metric_card(label, value, unit="", delta=None, delta_type="neutral"):
    delta_html = f'<div class="metric-delta delta-{delta_type}">{delta}</div>' if delta else ""
    return f'''<div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}<span class="metric-unit">{unit}</span></div>
        {delta_html}
    </div>'''


def apply_style(fig, height=400, title=None):
    """Style unifié pour tous les graphiques avec texte sombre"""
    fig.update_layout(
        title=dict(text=title, font=dict(family='JetBrains Mono', size=14, color='#0f172a')) if title else None,
        height=height,
        hovermode='x unified',
        plot_bgcolor='#ffffff',
        paper_bgcolor='#ffffff',
        font=dict(family='Inter', color='#1e293b', size=12),
        legend=dict(
            orientation="h", 
            y=1.08, 
            x=0.5, 
            xanchor="center",
            font=dict(color='#1e293b', size=11)
        ),
        margin=dict(l=50, r=20, t=50 if title else 30, b=40)
    )
    fig.update_xaxes(
        showgrid=True, 
        gridcolor='#f1f5f9', 
        linecolor='#e2e8f0',
        tickfont=dict(color='#475569', size=11),
        title_font=dict(color='#1e293b', size=12)
    )
    fig.update_yaxes(
        showgrid=True, 
        gridcolor='#f1f5f9', 
        linecolor='#e2e8f0',
        tickfont=dict(color='#475569', size=11),
        title_font=dict(color='#1e293b', size=12)
    )
    return fig


def get_season(month):
    for s, months in SEASONS.items():
        if month in months:
            return s
    return 'Été'


def is_heure_creuse(hour, hc_ranges):
    """Vérifie si une heure est en HC"""
    for start, end in hc_ranges:
        if start <= end:
            if start <= hour < end:
                return True
        else:  # Plage qui traverse minuit (ex: 22h-6h)
            if hour >= start or hour < end:
                return True
    return False


def parse_single_file(file):
    """Parse un fichier CSV individuel et retourne un DataFrame brut"""
    try:
        df = pd.read_csv(file, sep=';', decimal=',')

        required = ['Instant', 'PRM', 'Valeur', 'Type']
        if not all(c in df.columns for c in required):
            return None, f"Colonnes manquantes dans {file.name}"

        # Ajouter le nom du fichier source
        df['Fichier_Source'] = file.name
        return df, None
    except Exception as e:
        return None, f"Erreur lecture {file.name}: {e}"


def process_dataframe(df):
    """Traite un DataFrame brut : parsing dates, conversion, colonnes dérivées"""
    # Parsing dates
    try:
        df['Instant'] = pd.to_datetime(df['Instant'], format='%d/%m/%Y %H:%M')
    except:
        df['Instant'] = pd.to_datetime(df['Instant'], dayfirst=True)

    # Valeurs numériques
    # Les données "Valeur" sont des puissances moyennes en Watts relevées toutes les 15 minutes
    # Formule de conversion: E(kWh) = P(W) × (15/60) / 1000 = P(W) / 4000
    df['Valeur'] = pd.to_numeric(df['Valeur'].astype(str).str.replace(',', '.'), errors='coerce').fillna(0)
    df['Valeur_kWh'] = df['Valeur'] / 4000

    # Colonnes dérivées
    df['Type_Site'] = np.where(df['PRM'].str.contains('ACC', case=False, na=False), 'ACC', 'Site')
    df['Heure'] = df['Instant'].dt.hour
    df['Jour'] = df['Instant'].dt.date
    df['JourStr'] = df['Instant'].dt.strftime('%d/%m')
    df['Mois'] = df['Instant'].dt.month
    df['JourSemaine'] = df['Instant'].dt.dayofweek
    df['IsWeekend'] = df['JourSemaine'] >= 5
    df['Saison'] = df['Mois'].apply(get_season)

    return df


@st.cache_data(ttl=3600)
def load_data(file):
    """Charge les données d'un seul fichier avec validation"""
    try:
        df, error = parse_single_file(file)
        if error:
            st.error(error)
            return None
        return process_dataframe(df)
    except Exception as e:
        st.error(f"Erreur: {e}")
        return None


def load_multiple_files(files):
    """Charge et combine plusieurs fichiers CSV

    Args:
        files: Liste de fichiers uploadés

    Returns:
        tuple: (DataFrame combiné, dict avec infos sur les fichiers)
    """
    if not files:
        return None, None

    all_dfs = []
    file_infos = []
    errors = []

    for file in files:
        df, error = parse_single_file(file)
        if error:
            errors.append(error)
            continue

        # Infos sur le fichier
        try:
            temp_df = df.copy()
            temp_df['Instant'] = pd.to_datetime(temp_df['Instant'], dayfirst=True, errors='coerce')
            date_min = temp_df['Instant'].min()
            date_max = temp_df['Instant'].max()
            nb_lignes = len(df)

            file_infos.append({
                'nom': file.name,
                'lignes': nb_lignes,
                'date_debut': date_min.strftime('%d/%m/%Y') if pd.notna(date_min) else 'N/A',
                'date_fin': date_max.strftime('%d/%m/%Y') if pd.notna(date_max) else 'N/A',
            })
        except:
            file_infos.append({
                'nom': file.name,
                'lignes': len(df),
                'date_debut': 'N/A',
                'date_fin': 'N/A',
            })

        all_dfs.append(df)

    # Afficher les erreurs
    for error in errors:
        st.error(error)

    if not all_dfs:
        return None, None

    # Combiner tous les DataFrames
    combined_df = pd.concat(all_dfs, ignore_index=True)

    # Supprimer les doublons (même Instant, PRM, Type)
    combined_df = combined_df.drop_duplicates(subset=['Instant', 'PRM', 'Type'], keep='last')

    # Traiter le DataFrame combiné
    combined_df = process_dataframe(combined_df)

    # Trier par date
    combined_df = combined_df.sort_values('Instant').reset_index(drop=True)

    return combined_df, file_infos


# =====================================================
# FONCTIONS DE CALCUL
# =====================================================

def extrapolate_annual(df, source_month, tarif):
    """Extrapolation annuelle corrigée

    Type 'Consommation' dans le CSV = consommation TOTALE (autoconso + complément réseau)
    """
    # Filtrer uniquement le compteur global ACC00000669 pour éviter les doublons
    df_global = df[df['PRM'].str.upper() == 'ACC00000669']
    if df_global.empty:
        df_global = df[df['Type_Site'] == 'ACC']

    # Consommation totale (Type "Consommation" dans le CSV = total, pas soutirage)
    df_conso = df_global[df_global['Type'] == 'Consommation']
    # Autoconsommation du CSV
    df_autoconso = df_global[df_global['Type'] == 'Autoconsommation']
    # Production
    df_p = df_global[df_global['Type'] == 'Production']

    # Moyennes journalières du mois source
    conso_jour = df_conso.groupby('Jour')['Valeur_kWh'].sum().mean() if not df_conso.empty else 0
    autoconso_jour = df_autoconso.groupby('Jour')['Valeur_kWh'].sum().mean() if not df_autoconso.empty else 0
    prod_jour = df_p.groupby('Jour')['Valeur_kWh'].sum().mean() if not df_p.empty else 0
    
    # Normaliser par le facteur du mois source
    base_conso = conso_jour / CONSO_FACTORS.get(source_month, 1.0)
    base_prod = prod_jour / PROD_FACTORS.get(source_month, 1.0)
    
    result = {'months': MONTHS, 'conso': [], 'prod': [], 'conso_cost': [], 'prod_value': []}
    
    for m in range(1, 13):
        c_month = base_conso * CONSO_FACTORS[m] * DAYS_IN_MONTH[m-1]
        p_month = base_prod * PROD_FACTORS[m] * DAYS_IN_MONTH[m-1]
        
        result['conso'].append(c_month)
        result['prod'].append(p_month)
        result['conso_cost'].append(c_month * tarif)
        result['prod_value'].append(p_month * tarif)
    
    result['total_conso'] = sum(result['conso'])
    result['total_prod'] = sum(result['prod'])
    
    # Ratio d'autoconsommation réel observé dans les données CSV
    total_autoconso_obs = df_autoconso['Valeur_kWh'].sum()
    total_prod_obs = df_p['Valeur_kWh'].sum()
    ratio_auto = (total_autoconso_obs / total_prod_obs) if total_prod_obs > 0 else 0.90

    # Autoconsommation estimée par mois (ratio réel × min entre conso et prod)
    autoconso = []
    for i in range(12):
        ac = min(result['conso'][i], result['prod'][i]) * ratio_auto
        autoconso.append(ac)
    
    result['autoconso'] = autoconso
    result['total_autoconso'] = sum(autoconso)
    result['taux_auto'] = (result['total_autoconso'] / result['total_prod'] * 100) if result['total_prod'] > 0 else 0
    result['taux_autosuff'] = (result['total_autoconso'] / result['total_conso'] * 100) if result['total_conso'] > 0 else 0
    
    # Économies
    surplus = [max(0, result['prod'][i] - autoconso[i]) for i in range(12)]
    result['surplus'] = surplus
    result['total_surplus'] = sum(surplus)
    result['tarif_used'] = tarif

    return result


def calculate_roi_25_years(economies_annuelles, investissement, degradation_pv=0.005, inflation_elec=0.02):
    """Calcule le ROI sur 25 ans avec dégradation PV et inflation électricité"""
    cumul = [-investissement]
    
    for year in range(1, 26):
        # Dégradation production PV: -0.5%/an
        factor_pv = (1 - degradation_pv) ** year
        # Inflation électricité: +2%/an
        factor_elec = (1 + inflation_elec) ** year
        
        eco_year = economies_annuelles * factor_pv * factor_elec
        cumul.append(cumul[-1] + eco_year)
    
    # Temps de retour
    temps_retour = None
    for i, val in enumerate(cumul):
        if val >= 0:
            temps_retour = i
            break
    
    return {
        'annees': list(range(26)),
        'cumul': cumul,
        'temps_retour': temps_retour,
        'benefice_25ans': cumul[-1],
        'roi_percent': (cumul[-1] / investissement * 100) if investissement > 0 else 0
    }


# =====================================================
# INTERFACE
# =====================================================

st.title("Analyse Énergétique ACC")
st.caption("Optimisation de l'autoconsommation collective")

# Session state
if 'df' not in st.session_state:
    st.session_state.df = None
    st.session_state.predictions = None
    st.session_state.hc_ranges = [(22, 6)]

# Sidebar
with st.sidebar:
    st.header("Configuration")
    
    st.subheader("Données")
    st.markdown("""
    <style>
    section[data-testid="stSidebar"] [data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"]::before {
        content: "Glissez-déposez vos fichiers ici";
        display: block;
        text-align: center;
        color: #64748b !important;
        font-size: 0.9rem;
        padding: 0.5rem;
    }
    section[data-testid="stSidebar"] [data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] > div:first-child > div:first-child {
        visibility: hidden;
        height: 0;
        margin: 0;
        padding: 0;
    }
    </style>
    """, unsafe_allow_html=True)

    files = st.file_uploader(
        "Fichiers CSV",
        type=['csv'],
        accept_multiple_files=True,
        help="Format: Instant;PRM;Valeur;Type. Vous pouvez charger plusieurs fichiers (ex: un par mois)."
    )
    
    st.divider()
    
    # ===== TARIFICATION HP/HC =====
    st.subheader("Tarification")
    
    col1, col2 = st.columns(2)
    tarif_hp = col1.number_input("HP €/kWh", value=0.1840, format="%.4f", help="Heures Pleines")
    tarif_hc = col2.number_input("HC €/kWh", value=0.1470, format="%.4f", help="Heures Creuses")
    tarif_vente = st.number_input("Vente surplus €/kWh", value=0.1000, format="%.4f")
    
    # Configuration plages HC
    st.markdown("**Plages Heures Creuses**")
    
    hc_mode = st.radio("Type", ["Nuit (22h-6h)", "Midi+Nuit", "Personnalisé"], 
                       horizontal=True, label_visibility="collapsed")
    
    if hc_mode == "Nuit (22h-6h)":
        hc_ranges = [(22, 6)]
    elif hc_mode == "Midi+Nuit":
        hc_ranges = [(22, 6), (12, 14)]
    else:
        col1, col2 = st.columns(2)
        hc_start = col1.selectbox("Début HC", range(24), index=22, format_func=lambda x: f"{x:02d}h")
        hc_end = col2.selectbox("Fin HC", range(24), index=6, format_func=lambda x: f"{x:02d}h")
        hc_ranges = [(hc_start, hc_end)]
    
    st.session_state.hc_ranges = hc_ranges
    
    # Aperçu 24h
    hours_html = ""
    for h in range(24):
        if is_heure_creuse(h, hc_ranges):
            hours_html += f'<span style="display:inline-block;width:22px;font-size:0.6rem;padding:2px;margin:1px;background:#6366F1;color:white;border-radius:3px;text-align:center;">{h:02d}</span>'
        else:
            hours_html += f'<span style="display:inline-block;width:22px;font-size:0.6rem;padding:2px;margin:1px;background:#F59E0B;color:white;border-radius:3px;text-align:center;">{h:02d}</span>'
    st.markdown(hours_html, unsafe_allow_html=True)
    st.caption("🟪 HC · 🟨 HP")
    
    st.divider()
    
    st.subheader("Installation")
    capacite = st.number_input("Capacité kWc", value=250, step=10)
    cout_total = st.number_input("Investissement €", value=100000, step=5000)
    cout_kwc = st.number_input("Coût extension €/kWc", value=1200, step=100, help="Coût par kWc pour extension de capacité")


# Main
if files:
    with st.spinner("Chargement des fichiers..."):
        # Charger un ou plusieurs fichiers
        if len(files) == 1:
            df = load_data(files[0])
            file_infos = [{'nom': files[0].name, 'lignes': len(df) if df is not None else 0}]
        else:
            df, file_infos = load_multiple_files(files)

    if df is not None:
        st.session_state.df = df

        # Afficher les informations sur les fichiers chargés (seulement si plusieurs fichiers)
        if len(files) > 1 and file_infos:
            with st.expander(f"📁 {len(files)} fichiers chargés", expanded=False):
                # Tableau récapitulatif
                df_files = pd.DataFrame(file_infos)
                # Renommer les colonnes si elles existent
                col_mapping = {'nom': 'Fichier', 'lignes': 'Lignes', 'date_debut': 'Début', 'date_fin': 'Fin'}
                df_files = df_files.rename(columns=col_mapping)
                st.dataframe(df_files, use_container_width=True, hide_index=True)

                # Période totale
                date_min = df['Instant'].min()
                date_max = df['Instant'].max()
                total_lignes = len(df)
                st.markdown(f"""
                **Période totale :** {date_min.strftime('%d/%m/%Y')} → {date_max.strftime('%d/%m/%Y')}
                **Total :** {total_lignes:,} enregistrements (doublons supprimés)
                """)

        # Agrégats - Filtrer UNIQUEMENT le compteur global ACC00000669 pour éviter les doublons
        # (les compteurs individuels + le global = double comptage)
        df_acc = df[df['PRM'].str.upper() == 'ACC00000669']

        # Si pas de données avec ACC00000669, fallback sur tous les PRM contenant "ACC"
        if df_acc.empty:
            df_acc = df[df['Type_Site'] == 'ACC']

        # Type "Consommation" dans le CSV = consommation TOTALE du site (autoconso + complément réseau)
        c_tot = df_acc[df_acc['Type'] == 'Consommation']['Valeur_kWh'].sum()
        p_tot = df_acc[df_acc['Type'] == 'Production']['Valeur_kWh'].sum()
        a_tot = df_acc[df_acc['Type'] == 'Autoconsommation']['Valeur_kWh'].sum()
        s_tot = df_acc[df_acc['Type'] == 'Surplus']['Valeur_kWh'].sum()

        # Si pas d'autoconso dans CSV, estimer (90% du minimum)
        if a_tot == 0 and p_tot > 0:
            a_tot = min(c_tot, p_tot) * 0.90

        # Soutirage réseau = Consommation totale - Autoconsommation
        soutirage_tot = c_tot - a_tot

        # SC = autoconso/production (taux d'autoconsommation)
        # AP = autoconso/consommation_site (taux d'autosuffisance)
        taux_sc = (a_tot / p_tot * 100) if p_tot > 0 else 0
        taux_ap = (a_tot / c_tot * 100) if c_tot > 0 else 0

        nb_j = max(1, (df['Jour'].max() - df['Jour'].min()).days + 1)
        
        # Calcul économies avec HP/HC (tarif moyen pondéré par kWh)
        df_c = df_acc[df_acc['Type'] == 'Consommation'].copy()
        df_c['is_HC'] = df_c['Heure'].apply(lambda h: is_heure_creuse(h, hc_ranges))
        df_c['tarif'] = np.where(df_c['is_HC'], tarif_hc, tarif_hp)
        # Tarif moyen pondéré par l'énergie consommée (pas par le nombre d'intervalles)
        total_kwh = df_c['Valeur_kWh'].sum()
        tarif_moyen = (df_c['tarif'] * df_c['Valeur_kWh']).sum() / total_kwh if total_kwh > 0 else tarif_hp
        # Économies = autoconsommation × tarif moyen pondéré + surplus vendu
        eco = a_tot * tarif_moyen + s_tot * tarif_vente
        
        # KPIs
        cols = st.columns(4)
        cols[0].markdown(metric_card("Consommation Site", f"{c_tot:,.0f}", "kWh", f"Soutirage: {soutirage_tot:,.0f} kWh", "neutral"), unsafe_allow_html=True)
        cols[1].markdown(metric_card("Production", f"{p_tot:,.0f}", "kWh", f"Autoconso: {a_tot:,.0f} kWh", "positive"), unsafe_allow_html=True)

        if p_tot > c_tot:
            cols[2].markdown(metric_card("Taux Autoconso.", f"{taux_sc:.0f}", "%", f"Autosuff: {taux_ap:.0f}%", "positive" if taux_sc >= 70 else "negative"), unsafe_allow_html=True)
        else:
            cols[2].markdown(metric_card("Autosuffisance", f"{taux_ap:.0f}", "%", f"Autoconso: {taux_sc:.0f}%", "positive" if taux_ap >= 30 else "negative"), unsafe_allow_html=True)
        cols[3].markdown(metric_card("Économies", f"{eco:,.0f}", "€", f"{nb_j} jours", "positive"), unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Tabs
        tab1, tab2, tab3 = st.tabs(["Bilan", "Prédictions", "Stratégie"])
        
        # ==================== TAB 1: BILAN (identique v4.0 + HP/HC) ====================
        with tab1:
            st.markdown("### Filtres")
            c1, c2, c3 = st.columns(3)
            
            sites = df['PRM'].unique().tolist()
            sites_sel = c1.multiselect("Sites", sites, default=[s for s in sites if 'ACC' in str(s)][:3] or sites[:1])
            
            dt_min, dt_max = pd.to_datetime(df['Jour'].min()), pd.to_datetime(df['Jour'].max())
            dates = c2.slider("Période", dt_min.to_pydatetime(), dt_max.to_pydatetime(), (dt_min.to_pydatetime(), dt_max.to_pydatetime()), format="DD/MM")
            
            types = df['Type'].unique().tolist()
            types_sel = c3.multiselect("Types", types, default=[t for t in ['Consommation', 'Production'] if t in types])
            
            # Comparer sur la date (Jour) pour inclure toute la journée de fin (dates[1] = minuit)
            date_start = dates[0].date() if hasattr(dates[0], 'date') else dates[0]
            date_end = dates[1].date() if hasattr(dates[1], 'date') else dates[1]
            df_f = df[(df['PRM'].isin(sites_sel)) & (df['Jour'] >= date_start) & (df['Jour'] <= date_end) & (df['Type'].isin(types_sel))] if sites_sel and types_sel else pd.DataFrame()
            
            if not df_f.empty:
                st.divider()
                st.markdown("### Courbes de Charge")
                
                fig = go.Figure()
                for t in df_f['Type'].unique():
                    d = df_f[df_f['Type'] == t].groupby('Instant')['Valeur_kWh'].sum().reset_index().sort_values('Instant')
                    color = {'Consommation': COLORS['consumption'], 'Production': COLORS['production'], 'Surplus': COLORS['surplus'], 'Autoconsommation': COLORS['autoconso'], 'Complement': COLORS['hc']}.get(t, '#888')
                    fig.add_trace(go.Scatter(x=d['Instant'], y=d['Valeur_kWh'], name=t, line=dict(color=color, width=2),
                                            fill='tozeroy' if t == 'Production' else None, fillcolor='rgba(0,168,120,0.1)' if t == 'Production' else None))
                apply_style(fig, 420)
                fig.update_yaxes(title_text="kWh")
                st.plotly_chart(fig, use_container_width=True)
                
                # Profils
                st.divider()
                st.markdown("### Profils")
                
                unit = st.radio("Affichage", ['kWh', '€'], horizontal=True, label_visibility="collapsed")
                show_euro = (unit == '€')
                
                t1, t2 = st.tabs(["Consommation", "Production"])
                
                with t1:
                    df_c = df_f[df_f['Type'] == 'Consommation']
                    if not df_c.empty:
                        c1, c2 = st.columns(2)
                        
                        with c1:
                            heat = df_c.pivot_table('Valeur_kWh', 'Heure', 'JourStr', 'sum').fillna(0)
                            if show_euro:
                                for h in heat.index:
                                    t_h = tarif_hc if is_heure_creuse(h, hc_ranges) else tarif_hp
                                    heat.loc[h] = heat.loc[h] * t_h
                            # Tri chronologique des colonnes (DD/MM peut trier mal sur multi-mois)
                            date_order = df_c.drop_duplicates('JourStr').sort_values('Instant')['JourStr'].tolist()
                            heat = heat[[c for c in date_order if c in heat.columns]]
                            nb_days_heat = heat.shape[1]
                            if nb_days_heat > 45:
                                heat = heat.iloc[:, :45]
                                st.caption(f"Heatmap limitée aux 45 premiers jours ({nb_days_heat} jours au total)")
                            fig_h = go.Figure(go.Heatmap(z=heat.values, x=list(heat.columns), y=list(heat.index),
                                colorscale=[[0,'#FFF5F5'],[0.5,'#FC8181'],[1,'#742A2A']],
                                colorbar=dict(title=unit), hovertemplate='%{x} %{y}h: %{z:.1f}'+unit+'<extra></extra>'))
                            apply_style(fig_h, 350, "Heatmap")
                            fig_h.update_xaxes(tickangle=45)
                            st.plotly_chart(fig_h, use_container_width=True)

                        with c2:
                            prof = df_c.groupby('Heure')['Valeur_kWh'].mean()
                            if show_euro:
                                prof = prof * pd.Series({h: tarif_hc if is_heure_creuse(h, hc_ranges) else tarif_hp for h in range(24)})
                            # Couleurs HP/HC pour le profil horaire
                            colors_bar = [COLORS['hc'] if is_heure_creuse(h, hc_ranges) else COLORS['hp'] for h in range(24)]
                            fig_b = go.Figure(go.Bar(x=prof.index, y=prof.values, marker_color=colors_bar))
                            apply_style(fig_b, 350, "Profil horaire (HP/HC)")
                            fig_b.update_yaxes(title_text=unit)
                            st.plotly_chart(fig_b, use_container_width=True)
                        
                        # Résumé HP/HC
                        df_c_hphc = df_c.copy()
                        df_c_hphc['is_HC'] = df_c_hphc['Heure'].apply(lambda h: is_heure_creuse(h, hc_ranges))
                        hc_kwh = df_c_hphc[df_c_hphc['is_HC']]['Valeur_kWh'].sum()
                        hp_kwh = df_c_hphc[~df_c_hphc['is_HC']]['Valeur_kWh'].sum()
                        
                        col1, col2, col3 = st.columns(3)
                        col1.markdown(metric_card("Conso HC", f"{hc_kwh:,.0f}", "kWh", f"{hc_kwh*tarif_hc:.0f} €", "positive"), unsafe_allow_html=True)
                        col2.markdown(metric_card("Conso HP", f"{hp_kwh:,.0f}", "kWh", f"{hp_kwh*tarif_hp:.0f} €", "neutral"), unsafe_allow_html=True)
                        col3.markdown(metric_card("Coût total", f"{hc_kwh*tarif_hc + hp_kwh*tarif_hp:,.0f}", "€", f"Moy: {(hc_kwh*tarif_hc + hp_kwh*tarif_hp)/(hc_kwh+hp_kwh):.4f} €/kWh" if (hc_kwh+hp_kwh) > 0 else "", "neutral"), unsafe_allow_html=True)
                
                with t2:
                    df_p = df_f[df_f['Type'] == 'Production']
                    if not df_p.empty:
                        c1, c2 = st.columns(2)
                        
                        with c1:
                            heat = df_p.pivot_table('Valeur_kWh', 'Heure', 'JourStr', 'sum').fillna(0)
                            if show_euro:
                                for h in heat.index:
                                    t_h = tarif_hc if is_heure_creuse(h, hc_ranges) else tarif_hp
                                    heat.loc[h] = heat.loc[h] * t_h
                            date_order_p = df_p.drop_duplicates('JourStr').sort_values('Instant')['JourStr'].tolist()
                            heat = heat[[c for c in date_order_p if c in heat.columns]]
                            nb_days_heat = heat.shape[1]
                            if nb_days_heat > 45:
                                heat = heat.iloc[:, :45]
                                st.caption(f"Heatmap limitée aux 45 premiers jours ({nb_days_heat} jours au total)")
                            fig_h = go.Figure(go.Heatmap(z=heat.values, x=list(heat.columns), y=list(heat.index),
                                colorscale=[[0,'#FFFFF0'],[0.5,'#F6E05E'],[1,'#C05621']],
                                colorbar=dict(title=unit), hovertemplate='%{x} %{y}h: %{z:.1f}'+unit+'<extra></extra>'))
                            apply_style(fig_h, 350, "Heatmap")
                            fig_h.update_xaxes(tickangle=45)
                            st.plotly_chart(fig_h, use_container_width=True)

                        with c2:
                            prof = df_p.groupby('Heure')['Valeur_kWh'].mean()
                            if show_euro:
                                prof = prof * pd.Series({h: tarif_hc if is_heure_creuse(h, hc_ranges) else tarif_hp for h in range(24)})
                            fig_b = go.Figure(go.Bar(x=prof.index, y=prof.values, marker_color=prof.values,
                                marker_colorscale=[[0,'#FEFCBF'],[1,'#C05621']]))
                            apply_style(fig_b, 350, "Profil horaire")
                            fig_b.update_yaxes(title_text=unit)
                            st.plotly_chart(fig_b, use_container_width=True)
                    else:
                        st.info("Pas de données de production")
                # ===== SYNTHÈSE PAR SITE =====
                st.divider()
                st.markdown("### Synthèse par Site")

                df_sites = df[df['Type_Site'] == 'Site']
                if not df_sites.empty:
                    site_summary = []
                    for prm in sorted(df_sites['PRM'].unique()):
                        prm_data = df_sites[df_sites['PRM'] == prm]
                        conso_s = prm_data[prm_data['Type'] == 'Consommation']['Valeur_kWh'].sum()
                        auto_s = prm_data[prm_data['Type'] == 'Autoconsommation']['Valeur_kWh'].sum()
                        comp_s = prm_data[prm_data['Type'] == 'Complement']['Valeur_kWh'].sum()
                        prod_s = prm_data[prm_data['Type'] == 'Production']['Valeur_kWh'].sum()
                        surplus_s = prm_data[prm_data['Type'] == 'Surplus']['Valeur_kWh'].sum()
                        taux_as_s = (auto_s / conso_s * 100) if conso_s > 0 else 0
                        site_summary.append({
                            'PRM': prm,
                            'Conso (kWh)': round(conso_s, 1),
                            'Autoconso (kWh)': round(auto_s, 1),
                            'Complément (kWh)': round(comp_s, 1),
                            'Production (kWh)': round(prod_s, 1),
                            'Surplus (kWh)': round(surplus_s, 1),
                            'Autosuffisance (%)': round(taux_as_s, 1),
                        })
                    df_site_summary = pd.DataFrame(site_summary)
                    st.dataframe(
                        df_site_summary.style.format({
                            'Conso (kWh)': '{:,.0f}',
                            'Autoconso (kWh)': '{:,.0f}',
                            'Complément (kWh)': '{:,.0f}',
                            'Production (kWh)': '{:,.0f}',
                            'Surplus (kWh)': '{:,.0f}',
                            'Autosuffisance (%)': '{:.1f}',
                        }),
                        use_container_width=True, hide_index=True
                    )

                    # Export CSV
                    csv_sites = df_site_summary.to_csv(index=False, sep=';', decimal=',')
                    st.download_button("Exporter synthèse sites (CSV)", csv_sites, "synthese_sites.csv", "text/csv")

                # ===== TENDANCE MULTI-MOIS =====
                mois_uniques = sorted(df['Mois'].unique())
                if len(mois_uniques) > 1:
                    st.divider()
                    st.markdown("### Tendance Mensuelle")
                    trend_data = []
                    for mois in mois_uniques:
                        df_m = df_acc[df_acc['Mois'] == mois]
                        nb_j_m = df_m['Jour'].nunique()
                        c_m = df_m[df_m['Type'] == 'Consommation']['Valeur_kWh'].sum()
                        p_m = df_m[df_m['Type'] == 'Production']['Valeur_kWh'].sum()
                        a_m = df_m[df_m['Type'] == 'Autoconsommation']['Valeur_kWh'].sum()
                        taux_m = (a_m / c_m * 100) if c_m > 0 else 0
                        trend_data.append({
                            'Mois': MONTHS_FULL[mois - 1],
                            'Jours': nb_j_m,
                            'Conso (kWh)': c_m,
                            'Production (kWh)': p_m,
                            'Autoconso (kWh)': a_m,
                            'Autosuffisance (%)': taux_m,
                        })
                    df_trend = pd.DataFrame(trend_data)

                    fig_trend = go.Figure()
                    fig_trend.add_trace(go.Bar(x=df_trend['Mois'], y=df_trend['Conso (kWh)'], name='Consommation', marker_color=COLORS['consumption'], opacity=0.7))
                    fig_trend.add_trace(go.Bar(x=df_trend['Mois'], y=df_trend['Production (kWh)'], name='Production', marker_color=COLORS['production'], opacity=0.7))
                    fig_trend.add_trace(go.Scatter(x=df_trend['Mois'], y=df_trend['Autoconso (kWh)'], name='Autoconso.', line=dict(color=COLORS['autoconso'], width=3), mode='lines+markers'))
                    apply_style(fig_trend, 350, "Évolution mensuelle")
                    fig_trend.update_layout(barmode='group')
                    fig_trend.update_yaxes(title_text="kWh")
                    st.plotly_chart(fig_trend, use_container_width=True)

                    st.dataframe(df_trend.style.format({
                        'Conso (kWh)': '{:,.0f}',
                        'Production (kWh)': '{:,.0f}',
                        'Autoconso (kWh)': '{:,.0f}',
                        'Autosuffisance (%)': '{:.1f}',
                    }), use_container_width=True, hide_index=True)

            else:
                st.warning("Sélectionnez des filtres valides")

        # ==================== TAB 2: PRÉDICTIONS (EXACTEMENT comme v4.0) ====================
        with tab2:
            st.markdown("### Prédictions Annuelles")
            st.info("Extrapolez vos données mensuelles sur l'année entière grâce aux facteurs saisonniers.")
            
            c1, c2 = st.columns(2)
            
            with c1:
                detected = int(df['Mois'].mode().iloc[0]) if len(df['Mois'].unique()) > 0 else 9
                source = st.selectbox("Mois des données", range(1, 13), index=detected-1, format_func=lambda x: MONTHS_FULL[x-1])
            
            with c2:
                st.metric("Jours détectés", nb_j)
                st.metric("Mois détecté", MONTHS_FULL[detected-1])
            
            # Facteurs saisonniers avec bon contraste
            with st.expander("Facteurs saisonniers"):
                c1, c2 = st.columns(2)
                
                with c1:
                    st.markdown("<p style='font-weight:600; color:#0f172a; margin-bottom:8px;'>Production PV</p>", unsafe_allow_html=True)
                    for m, f in PROD_FACTORS.items():
                        pct = int(f * 100)
                        st.markdown(f"""
                        <div style="display:flex; align-items:center; padding:3px 0; font-family:monospace; font-size:0.85rem;">
                            <span style="width:40px; color:#0f172a; font-weight:500;">{MONTHS[m-1]}</span>
                            <div style="height:10px; width:{pct}px; border-radius:5px; background:linear-gradient(90deg, #FCD34D, #F59E0B); margin:0 10px;"></div>
                            <span style="color:#1e293b; font-weight:500;">{f:.2f}</span>
                        </div>
                        """, unsafe_allow_html=True)
                
                with c2:
                    st.markdown("<p style='font-weight:600; color:#0f172a; margin-bottom:8px;'>Consommation</p>", unsafe_allow_html=True)
                    for m, f in CONSO_FACTORS.items():
                        pct = int(f * 95)
                        st.markdown(f"""
                        <div style="display:flex; align-items:center; padding:3px 0; font-family:monospace; font-size:0.85rem;">
                            <span style="width:40px; color:#0f172a; font-weight:500;">{MONTHS[m-1]}</span>
                            <div style="height:10px; width:{pct}px; border-radius:5px; background:linear-gradient(90deg, #60A5FA, #2563EB); margin:0 10px;"></div>
                            <span style="color:#1e293b; font-weight:500;">{f:.2f}</span>
                        </div>
                        """, unsafe_allow_html=True)
            
            if st.button("Générer les prédictions", type="primary"):
                with st.spinner("Calcul en cours..."):
                    progress = st.progress(0)
                    for i in range(100):
                        time.sleep(0.01)
                        progress.progress(i + 1)
                    
                    # Tarif moyen pondéré HP/HC (basé sur le profil de consommation)
                    df_c_pred = df_acc[df_acc['Type'] == 'Consommation'].copy()
                    if not df_c_pred.empty:
                        df_c_pred['tarif'] = df_c_pred['Heure'].apply(
                            lambda h: tarif_hc if is_heure_creuse(h, hc_ranges) else tarif_hp)
                        tarif_blend = (df_c_pred['tarif'] * df_c_pred['Valeur_kWh']).sum() / df_c_pred['Valeur_kWh'].sum() if df_c_pred['Valeur_kWh'].sum() > 0 else tarif_hp
                    else:
                        tarif_blend = tarif_hp
                    preds = extrapolate_annual(df, source, tarif_blend)

                    st.session_state.predictions = preds
                    progress.empty()
                    st.success("Terminé !")
            
            if st.session_state.predictions:
                preds = st.session_state.predictions
                
                st.divider()
                st.markdown("### Résultats Annuels")
                
                # Utiliser les coûts déjà calculés avec le tarif mixte dans extrapolate_annual
                tarif_pred = preds.get('tarif_used', tarif_hp)
                eco_an = preds['total_autoconso'] * tarif_pred + preds['total_surplus'] * tarif_vente
                retour = cout_total / eco_an if eco_an > 0 else float('inf')
                
                cols = st.columns(4)
                cols[0].markdown(metric_card("Conso. annuelle", f"{preds['total_conso']:,.0f}", "kWh", f"{preds['total_conso']/365:.0f}/j", "neutral"), unsafe_allow_html=True)
                cols[1].markdown(metric_card("Prod. annuelle", f"{preds['total_prod']:,.0f}", "kWh", f"{preds['total_prod']/365:.0f}/j", "positive"), unsafe_allow_html=True)
                cols[2].markdown(metric_card("Autoconso.", f"{preds['taux_auto']:.0f}", "%", f"{preds['total_autoconso']:,.0f} kWh", "positive"), unsafe_allow_html=True)
                cols[3].markdown(metric_card("Économies", f"{eco_an:,.0f}", "€/an", f"Retour: {retour:.1f} ans", "positive"), unsafe_allow_html=True)
                
                # Graphique
                st.divider()
                fig = go.Figure()
                fig.add_trace(go.Bar(x=MONTHS, y=preds['conso'], name='Consommation', marker_color=COLORS['consumption'], opacity=0.7))
                fig.add_trace(go.Bar(x=MONTHS, y=preds['prod'], name='Production', marker_color=COLORS['production'], opacity=0.7))
                fig.add_trace(go.Scatter(x=MONTHS, y=preds['autoconso'], name='Autoconso.', line=dict(color=COLORS['autoconso'], width=3), mode='lines+markers'))
                apply_style(fig, 400, "Projection Mensuelle")
                fig.update_layout(barmode='group')
                fig.update_yaxes(title_text="kWh")
                st.plotly_chart(fig, use_container_width=True)
                
                # Saisons
                st.divider()
                st.markdown("### Par Saison")
                cols = st.columns(4)
                for i, (s, ms) in enumerate(SEASONS.items()):
                    c = sum(preds['conso'][m-1] for m in ms)
                    p = sum(preds['prod'][m-1] for m in ms)
                    ac = sum(preds['autoconso'][m-1] for m in ms)
                    # Taux d'autosuffisance = autoconsommation / consommation
                    taux_autosuff = (ac / c * 100) if c > 0 else 0
                    cols[i].markdown(f"""
                    <div class="segment-box">
                        <div class="segment-title">{s}</div>
                        <div>Conso: <b>{c:,.0f}</b> kWh</div>
                        <div>Prod: <b>{p:,.0f}</b> kWh</div>
                        <div class="segment-value">Autosuff: {taux_autosuff:.0f}%</div>
                    </div>
                    """, unsafe_allow_html=True)

                # Export prédictions
                df_pred_export = pd.DataFrame({
                    'Mois': MONTHS_FULL,
                    'Conso (kWh)': [round(v, 1) for v in preds['conso']],
                    'Production (kWh)': [round(v, 1) for v in preds['prod']],
                    'Autoconso (kWh)': [round(v, 1) for v in preds['autoconso']],
                    'Surplus (kWh)': [round(v, 1) for v in preds['surplus']],
                })
                csv_pred = df_pred_export.to_csv(index=False, sep=';', decimal=',')
                st.download_button("Exporter prédictions (CSV)", csv_pred, "predictions_annuelles.csv", "text/csv")

        # ==================== TAB 3: STRATÉGIE (REFAIT) ====================
        with tab3:
            st.markdown("### Étude de Dimensionnement")
            st.info("Visualisez l'impact du redimensionnement PV sur vos données réelles et calculez le ROI sur 25 ans.")
            
            # Slider k en haut
            st.markdown("#### Facteur de dimensionnement")
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                k = st.slider("Facteur k", 0.3, 3.0, 1.0, 0.05, 
                             help="k=1: capacité actuelle, k=0.5: réduction 50%, k=2: doublement")
            
            with col2:
                new_cap = k * capacite
                st.markdown(f"""
                <div style="text-align:center; padding:12px; background:#f8fafc; border-radius:8px; border:1px solid #e2e8f0;">
                    <div style="font-size:0.75rem; color:#64748b;">Nouvelle capacité</div>
                    <div style="font-size:1.4rem; font-weight:700; color:#0052CC;">{new_cap:.0f} kWc</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                # Investissement
                if k > 1:
                    invest = cout_total + (k - 1) * capacite * cout_kwc
                elif k < 1:
                    invest = cout_total * k
                else:
                    invest = cout_total
                st.markdown(f"""
                <div style="text-align:center; padding:12px; background:#f8fafc; border-radius:8px; border:1px solid #e2e8f0;">
                    <div style="font-size:0.75rem; color:#64748b;">Investissement</div>
                    <div style="font-size:1.4rem; font-weight:700; color:#0f172a;">{invest:,.0f} €</div>
                </div>
                """, unsafe_allow_html=True)
            
            st.divider()
            
            # ===== COURBE DE CHARGE RÉELLE avec Production × k =====
            st.markdown("#### Courbe de Charge avec Production Simulée")

            # Utiliser les données ACC réelles
            df_strat = df_acc.copy()

            # Agréger par Instant - Consommation totale (Type "Consommation" dans le CSV = total)
            df_conso_strat = df_strat[df_strat['Type'] == 'Consommation'].groupby('Instant')['Valeur_kWh'].sum().reset_index()
            df_conso_strat.columns = ['Instant', 'Consommation_Site']

            # Production du CSV
            df_p_strat = df_strat[df_strat['Type'] == 'Production'].groupby('Instant')['Valeur_kWh'].sum().reset_index()
            df_p_strat.columns = ['Instant', 'Production']

            # Fusionner les données
            df_merged = df_conso_strat.merge(df_p_strat, on='Instant', how='outer').fillna(0).sort_values('Instant')

            # Appliquer k à la production
            df_merged['Production_k'] = df_merged['Production'] * k

            # Recalculer autoconsommation avec la nouvelle production
            # Autoconsommation = min(Production × k, Consommation_Site)
            df_merged['Autoconsommation'] = np.minimum(df_merged['Consommation_Site'], df_merged['Production_k'])
            df_merged['Surplus'] = np.maximum(0, df_merged['Production_k'] - df_merged['Autoconsommation'])
            df_merged['Import'] = np.maximum(0, df_merged['Consommation_Site'] - df_merged['Autoconsommation'])
            
            # Graphique principal
            fig_strat = go.Figure()

            # Consommation Site (totale = autoconsommation + complément réseau)
            fig_strat.add_trace(go.Scatter(
                x=df_merged['Instant'],
                y=df_merged['Consommation_Site'],
                name='Consommation Site',
                line=dict(color=COLORS['consumption'], width=2),
                hovertemplate='%{x}<br>Consommation Site: %{y:.1f} kWh<extra></extra>'
            ))
            
            # Production × k
            fig_strat.add_trace(go.Scatter(
                x=df_merged['Instant'], 
                y=df_merged['Production_k'],
                name=f'Production (k={k:.2f})',
                line=dict(color=COLORS['production'], width=2),
                fill='tozeroy',
                fillcolor='rgba(0, 168, 120, 0.15)',
                hovertemplate='%{x}<br>Production: %{y:.1f} kWh<extra></extra>'
            ))
            
            # Autoconsommation (zone remplie)
            fig_strat.add_trace(go.Scatter(
                x=df_merged['Instant'], 
                y=df_merged['Autoconsommation'],
                name='Autoconsommation',
                line=dict(color=COLORS['autoconso'], width=2, dash='dot'),
                fill='tozeroy',
                fillcolor='rgba(0, 102, 255, 0.2)',
                hovertemplate='%{x}<br>Autoconso: %{y:.1f} kWh<extra></extra>'
            ))
            
            apply_style(fig_strat, 420, f"Courbe de charge avec production × {k:.2f}")
            fig_strat.update_yaxes(title_text="kWh")
            st.plotly_chart(fig_strat, use_container_width=True)
            
            # ===== MÉTRIQUES SUR LA PÉRIODE =====
            st.divider()
            st.markdown("#### Analyse sur la période")
            
            # Calculs sur les données réelles
            total_conso_site_period = df_merged['Consommation_Site'].sum()
            total_prod_k_period = df_merged['Production_k'].sum()
            total_autoconso_period = df_merged['Autoconsommation'].sum()
            total_surplus_period = df_merged['Surplus'].sum()
            total_import_period = df_merged['Import'].sum()

            # Taux d'autoconsommation = Autoconsommation / Production
            # Taux d'autosuffisance = Autoconsommation / Consommation Site
            taux_autoconso_k = (total_autoconso_period / total_prod_k_period * 100) if total_prod_k_period > 0 else 0
            taux_autosuff_k = (total_autoconso_period / total_conso_site_period * 100) if total_conso_site_period > 0 else 0

            # Calcul des coûts avec HP/HC
            df_merged['Heure'] = pd.to_datetime(df_merged['Instant']).dt.hour
            df_merged['tarif'] = df_merged['Heure'].apply(lambda h: tarif_hc if is_heure_creuse(h, hc_ranges) else tarif_hp)

            # Coût sans PV = consommation site × tarif (tout serait importé)
            # Coût avec PV = import réseau × tarif
            cout_sans_pv = (df_merged['Consommation_Site'] * df_merged['tarif']).sum()
            cout_avec_pv = (df_merged['Import'] * df_merged['tarif']).sum()
            revenu_surplus = total_surplus_period * tarif_vente
            economies_period = cout_sans_pv - cout_avec_pv + revenu_surplus
            
            cols = st.columns(4)
            cols[0].markdown(metric_card("Production (k)", f"{total_prod_k_period:,.0f}", "kWh",
                                        f"× {k:.2f}", "positive"), unsafe_allow_html=True)
            cols[1].markdown(metric_card("Taux Autoconso.", f"{taux_autoconso_k:.0f}", "%",
                                        f"{total_autoconso_period:,.0f} kWh",
                                        "positive" if taux_autoconso_k >= 70 else "negative"), unsafe_allow_html=True)
            cols[2].markdown(metric_card("Autosuffisance", f"{taux_autosuff_k:.0f}", "%",
                                        f"Import: {total_import_period:,.0f} kWh",
                                        "positive" if taux_autosuff_k >= 30 else "neutral"), unsafe_allow_html=True)
            cols[3].markdown(metric_card("Économies période", f"{economies_period:,.0f}", "€",
                                        f"Surplus: {revenu_surplus:,.0f} €", "positive"), unsafe_allow_html=True)
            
            # ===== EXTRAPOLATION ANNUELLE =====
            st.divider()
            st.markdown("#### Projection annuelle")

            # Extrapolation avec facteurs saisonniers (comme Tab 2)
            source_month = int(df['Mois'].mode().iloc[0]) if len(df['Mois'].unique()) > 0 else 9

            # Moyennes journalières sur la période
            prod_jour_k = total_prod_k_period / nb_j
            autoconso_jour = total_autoconso_period / nb_j
            surplus_jour = total_surplus_period / nb_j
            eco_jour = economies_period / nb_j

            # Normaliser par le facteur du mois source pour obtenir une base
            base_prod = prod_jour_k / PROD_FACTORS.get(source_month, 1.0)
            base_eco = eco_jour / ((PROD_FACTORS.get(source_month, 1.0) + CONSO_FACTORS.get(source_month, 1.0)) / 2)

            # Extrapoler chaque mois puis sommer
            prod_annuelle = sum(base_prod * PROD_FACTORS[m] * DAYS_IN_MONTH[m-1] for m in range(1, 13))

            # Pour autoconso et surplus, utiliser le ratio observé sur la période
            ratio_autoconso = (total_autoconso_period / total_prod_k_period) if total_prod_k_period > 0 else 0.9
            autoconso_annuelle = prod_annuelle * ratio_autoconso
            surplus_annuel = prod_annuelle * (1 - ratio_autoconso)

            # Économies annuelles avec facteurs saisonniers
            eco_annuelle = sum(base_eco * ((PROD_FACTORS[m] + CONSO_FACTORS[m]) / 2) * DAYS_IN_MONTH[m-1] for m in range(1, 13))
            
            cols = st.columns(4)
            cols[0].markdown(metric_card("Production annuelle", f"{prod_annuelle:,.0f}", "kWh/an",
                                        f"{prod_annuelle/365:.0f} kWh/j", "positive"), unsafe_allow_html=True)
            cols[1].markdown(metric_card("Autoconsommation", f"{autoconso_annuelle:,.0f}", "kWh/an",
                                        f"{taux_autoconso_k:.0f}% du PV", "positive"), unsafe_allow_html=True)
            cols[2].markdown(metric_card("Surplus vendu", f"{surplus_annuel:,.0f}", "kWh/an",
                                        f"{surplus_annuel * tarif_vente:,.0f} €", "neutral"), unsafe_allow_html=True)
            cols[3].markdown(metric_card("Économies annuelles", f"{eco_annuelle:,.0f}", "€/an",
                                        f"Retour: {invest/eco_annuelle:.1f} ans" if eco_annuelle > 0 else "N/A", "positive"), unsafe_allow_html=True)
            
            # ===== ROI 25 ANS =====
            st.divider()
            st.markdown("#### Rentabilité sur 25 ans")
            
            roi = calculate_roi_25_years(eco_annuelle, invest)
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                retour_str = f"{roi['temps_retour']}" if roi['temps_retour'] else ">25"
                st.markdown(metric_card("Temps de retour", retour_str, "ans",
                                       "Rentable" if roi['temps_retour'] and roi['temps_retour'] <= 12 else "Long terme",
                                       "positive" if roi['temps_retour'] and roi['temps_retour'] <= 12 else "negative"), 
                           unsafe_allow_html=True)
            
            with col2:
                st.markdown(metric_card("Investissement", f"{invest:,.0f}", "€",
                                       f"{invest/new_cap:,.0f} €/kWc" if new_cap > 0 else "", "neutral"), 
                           unsafe_allow_html=True)
            
            with col3:
                benefice_color = "#00875A" if roi['benefice_25ans'] > 0 else "#DE350B"
                st.markdown(f"""
                <div class="roi-card" style="background:linear-gradient(135deg, {benefice_color}, {benefice_color}dd);">
                    <div class="label">Bénéfice net 25 ans</div>
                    <div class="value">{roi['benefice_25ans']:,.0f} €</div>
                    <div class="label">ROI: {roi['roi_percent']:.0f}%</div>
                </div>
                """, unsafe_allow_html=True)
            
            # Graphique ROI
            fig_roi = go.Figure()
            
            fig_roi.add_hline(y=0, line_dash="dash", line_color="#94a3b8")
            
            colors_cumul = [COLORS['danger'] if v < 0 else COLORS['success'] for v in roi['cumul']]
            
            fig_roi.add_trace(go.Scatter(
                x=roi['annees'], y=roi['cumul'],
                mode='lines+markers',
                name='Bénéfice cumulé',
                line=dict(color=COLORS['primary'], width=3),
                marker=dict(size=6, color=colors_cumul),
                fill='tozeroy',
                fillcolor='rgba(0, 135, 90, 0.1)'
            ))
            
            if roi['temps_retour']:
                fig_roi.add_vline(x=roi['temps_retour'], line_dash="dot", line_color=COLORS['success'],
                                 annotation_text=f"Retour: {roi['temps_retour']} ans", 
                                 annotation_position="top")
            
            apply_style(fig_roi, 320, "Évolution du bénéfice cumulé")
            fig_roi.update_xaxes(title_text="Années", dtick=5)
            fig_roi.update_yaxes(title_text="€")
            st.plotly_chart(fig_roi, use_container_width=True)
            
            # ===== COMPARAISON MULTI-K =====
            st.divider()
            st.markdown("#### Comparaison des scénarios")
            
            k_values = [0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5]
            comparison = []
            
            for k_test in k_values:
                # Recalcul pour chaque k
                prod_k_test = df_merged['Production'] * k_test
                autoconso_k_test = np.minimum(df_merged['Consommation_Site'], prod_k_test)
                surplus_k_test = np.maximum(0, prod_k_test - autoconso_k_test)
                import_k_test = np.maximum(0, df_merged['Consommation_Site'] - autoconso_k_test)

                total_prod_test = prod_k_test.sum()
                total_autoconso_test = autoconso_k_test.sum()
                total_surplus_test = surplus_k_test.sum()

                taux_ac = (total_autoconso_test / total_prod_test * 100) if total_prod_test > 0 else 0

                cout_avec_pv_test = (import_k_test * df_merged['tarif']).sum()
                eco_test = cout_sans_pv - cout_avec_pv_test + total_surplus_test * tarif_vente

                # Extrapolation annuelle avec facteurs saisonniers
                eco_jour_test = eco_test / nb_j
                base_eco_test = eco_jour_test / ((PROD_FACTORS.get(source_month, 1.0) + CONSO_FACTORS.get(source_month, 1.0)) / 2)
                eco_an_test = sum(base_eco_test * ((PROD_FACTORS[m] + CONSO_FACTORS[m]) / 2) * DAYS_IN_MONTH[m-1] for m in range(1, 13))

                inv_test = cout_total if k_test == 1 else (cout_total + (k_test - 1) * capacite * cout_kwc if k_test > 1 else cout_total * k_test)
                r_test = calculate_roi_25_years(eco_an_test, inv_test)
                
                comparison.append({
                    'k': k_test,
                    'Capacité (kWc)': k_test * capacite,
                    'Invest. (€)': inv_test,
                    'Autoconso (%)': taux_ac,
                    'Éco/an (€)': eco_an_test,
                    'Retour (ans)': r_test['temps_retour'] if r_test['temps_retour'] else 99,
                    'Bénéf. 25 ans (€)': r_test['benefice_25ans']
                })
            
            df_comp = pd.DataFrame(comparison)
            
            # Graphique comparaison
            fig_comp = make_subplots(specs=[[{"secondary_y": True}]])
            
            fig_comp.add_trace(go.Bar(
                x=[f"k={c['k']}" for c in comparison],
                y=df_comp['Bénéf. 25 ans (€)'],
                name='Bénéfice 25 ans',
                marker_color=[COLORS['success'] if v > 0 else COLORS['danger'] for v in df_comp['Bénéf. 25 ans (€)']],
                opacity=0.8
            ), secondary_y=False)
            
            fig_comp.add_trace(go.Scatter(
                x=[f"k={c['k']}" for c in comparison],
                y=df_comp['Autoconso (%)'],
                name='Taux autoconso.',
                line=dict(color=COLORS['autoconso'], width=3),
                mode='lines+markers'
            ), secondary_y=True)
            
            apply_style(fig_comp, 320)
            fig_comp.update_yaxes(title_text="Bénéfice 25 ans (€)", secondary_y=False)
            fig_comp.update_yaxes(title_text="Autoconsommation (%)", secondary_y=True, range=[0, 105])
            st.plotly_chart(fig_comp, use_container_width=True)
            
            # Tableau
            df_display = df_comp.copy()
            df_display['Retour (ans)'] = df_display['Retour (ans)'].apply(lambda x: f"{x:.0f}" if x < 99 else ">25")
            
            st.dataframe(df_display.style.format({
                'k': '{:.2f}',
                'Capacité (kWc)': '{:.0f}',
                'Invest. (€)': '{:,.0f}',
                'Autoconso (%)': '{:.0f}',
                'Éco/an (€)': '{:,.0f}',
                'Bénéf. 25 ans (€)': '{:,.0f}'
            }), use_container_width=True, hide_index=True)
            
            # Recommandation
            best_idx = df_comp['Bénéf. 25 ans (€)'].idxmax()
            best = df_comp.iloc[best_idx]
            
            st.success(f"""
            **Recommandation:** Le scénario optimal est **k = {best['k']:.2f}** ({best['Capacité (kWc)']:.0f} kWc)
            avec un bénéfice sur 25 ans de **{best['Bénéf. 25 ans (€)']:,.0f} €** et un taux d'autoconsommation de **{best['Autoconso (%)']:.0f}%**.
            """)

            # Export comparaison scénarios
            csv_strat = df_display.to_csv(index=False, sep=';', decimal=',')
            st.download_button("Exporter comparaison scénarios (CSV)", csv_strat, "comparaison_scenarios.csv", "text/csv")

else:
    st.markdown("---")
    c1, c2 = st.columns([2, 1])

    with c1:
        st.markdown("## Bienvenue")
        st.markdown("""
        Analysez et optimisez votre autoconsommation collective.

        **Fonctionnalités :**
        - Visualisation des courbes de charge avec HP/HC
        - Profils consommation & production (heatmaps)
        - Prédictions annuelles intelligentes
        - Étude de dimensionnement avec ROI 25 ans

        **Chargement des données :**
        - Chargez un ou plusieurs fichiers CSV
        - Les fichiers sont automatiquement combinés
        - Les doublons sont supprimés
        """)

    with c2:
        st.markdown("### Format attendu")
        st.caption("Valeur = Puissance moyenne (W) sur 15 min")
        st.dataframe(pd.DataFrame({
            'Instant': ['01/09/2025 00:00', '01/09/2025 00:15'],
            'PRM': ['ACC00000669', 'ACC00000669'],
            'Valeur': [26476, 25890],
            'Type': ['Consommation', 'Production']
        }), hide_index=True)
        st.caption("Conversion : E(kWh) = Valeur / 4000")

# Footer
st.markdown("---")
st.markdown('<div class="footer"><span class="brand">CAMEO, en collaboration avec le Master Énergie de l\'Université de Montpellier</span></div>', unsafe_allow_html=True)