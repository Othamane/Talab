import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import List, Dict
import os
import json

# Page configuration
st.set_page_config(
    page_title="Talab | طلب - Plateforme d'Éducation Maroc",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API configuration
API_URL = os.getenv("API_URL", "http://localhost:8000")

# Simple but elegant CSS
st.markdown("""
    <style>
    /* Import fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    /* Main styling */
    .main-header {
        text-align: center;
        padding: 1rem 0;
        margin-bottom: 2rem;
        background: linear-gradient(135deg, #C41E3A 0%, #006233 100%);
        color: white;
        border-radius: 10px;
    }
    
    .welcome-box {
        background: linear-gradient(135deg, rgba(196, 30, 58, 0.1) 0%, rgba(0, 98, 51, 0.1) 100%);
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #C41E3A;
        margin: 1rem 0;
    }
    
    .metric-container {
        text-align: center;
        padding: 1rem;
        background: white;
        border-radius: 10px;
        border: 1px solid #e1e5e9;
        margin: 0.5rem 0;
    }
    
    .recommendation-header {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #C41E3A;
        margin: 1rem 0;
    }
    
    .badge {
        padding: 0.3rem 0.6rem;
        border-radius: 15px;
        font-size: 0.8rem;
        font-weight: 600;
        margin: 0.2rem;
        display: inline-block;
    }
    
    .badge-scholarship {
        background: #28a745;
        color: white;
    }
    
    .badge-opportunity {
        background: #fd7e14;
        color: white;
    }
    
    .badge-score {
        background: #C41E3A;
        color: white;
    }
    
    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stApp > header {display: none;}
    </style>
""", unsafe_allow_html=True)

def call_api(endpoint: str, method: str = "GET", data: dict = None):
    """Make API call with error handling"""
    try:
        url = f"{API_URL}{endpoint}"
        
        if method == "GET":
            response = requests.get(url, timeout=10)
        elif method == "POST":
            response = requests.post(url, json=data, timeout=30)
        else:
            return None
        
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"🚨 Erreur API: {response.status_code}")
            return None
            
    except requests.exceptions.ConnectionError:
        st.error("🔌 Impossible de se connecter à l'API. Vérifiez que le backend est démarré.")
        return None
    except requests.exceptions.Timeout:
        st.error("⏱️ Délai d'attente dépassé. Veuillez réessayer.")
        return None
    except Exception as e:
        st.error(f"❌ Erreur: {str(e)}")
        return None

def display_recommendation_card(rec: dict, index: int):
    """Display a recommendation card using Streamlit components"""
    
    # Create a container with border
    container = st.container()
    
    with container:
        # Header row
        col1, col2, col3 = st.columns([3, 1, 1])
        
        with col1:
            if rec['type'] == 'scholarship':
                st.markdown(f"### 💰 {rec['nom']}")
            else:
                st.markdown(f"### 🎓 {rec['nom']}")
        
        with col2:
            # Type badge
            if rec['type'] == 'scholarship':
                st.markdown('<span class="badge badge-scholarship">💰 BOURSE</span>', unsafe_allow_html=True)
            else:
                st.markdown('<span class="badge badge-opportunity">🎓 FORMATION</span>', unsafe_allow_html=True)
        
        with col3:
            # Score badge
            score_percentage = int(rec['score'] * 100)
            st.markdown(f'<span class="badge badge-score">🎯 {score_percentage}%</span>', unsafe_allow_html=True)
        
        # Content in two columns
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**📚 Niveau Académique:**")
            st.write(rec['niveau_academique'])
            
            st.markdown("**🔬 Domaines d'Études:**")
            domaines_text = rec['domaines_etudes'][:150] + "..." if len(rec['domaines_etudes']) > 150 else rec['domaines_etudes']
            st.write(domaines_text)
            
            st.markdown("**📍 Lieu d'Études:**")
            st.write(rec['lieu_etudes'])
        
        with col2:
            st.markdown("**🏛️ Fournisseur:**")
            fournisseur_text = rec['fournisseur_pays'][:100] + "..." if len(rec['fournisseur_pays']) > 100 else rec['fournisseur_pays']
            st.write(fournisseur_text)
            
            st.markdown("**🌐 Langues Requises:**")
            st.write(rec['exigences_linguistiques'] if rec['exigences_linguistiques'] else "Non spécifié")
            
            st.markdown("**💰 Financement:**")
            finance_text = rec['couverture_financiere'][:100] + "..." if len(rec['couverture_financiere']) > 100 else rec['couverture_financiere']
            st.write(finance_text)
        
        # Expandable section for criteria
        with st.expander("📋 Critères d'éligibilité détaillés"):
            st.write(rec['criteres_eligibilite'])
        
        # Separator
        st.divider()

def main():
    """Main Talab application"""
    
    # App header
    st.markdown("""
        <div class="main-header">
            <h1>🎓 Talab | طلب</h1>
            <p>Votre plateforme intelligente pour l'éducation supérieure au Maroc</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Welcome message
    st.markdown("""
        <div class="welcome-box">
            <h3 style="margin: 0; color: #C41E3A;">🎯 Marhaban! مرحباً بك في طلب</h3>
            <p style="margin: 0.5rem 0 0 0;">
                Découvrez les <strong>meilleures opportunités d'éducation</strong> qui correspondent parfaitement à votre profil grâce à notre intelligence artificielle.
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # Sidebar for user input
    with st.sidebar:
        st.markdown("### 📝 Votre Profil")
        
        # Academic level
        academic_level = st.selectbox(
            "🎓 Niveau académique",
            [
                "Baccalauréat (Terminale)",
                "Licence (Undergraduate)",
                "Master (Graduate)", 
                "Doctorat (PhD)",
                "Professionnel (Formation continue)"
            ]
        )
        
        # Fields of interest
        st.markdown("#### 🔬 Domaines d'intérêt")
        
        fields_options = [
            "Sciences", "Ingénierie", "Médecine", "Droit", "Économie", 
            "Commerce", "Gestion", "Finance", "Informatique", "Architecture",
            "Sciences Humaines", "Lettres", "Langues", "Arts", "Tourisme",
            "Agriculture", "Développement Durable", "Communication",
            "Administration", "Télécommunications", "Transport", "Logistique"
        ]
        
        # Use multiselect for easier selection
        fields_of_interest = st.multiselect(
            "Sélectionnez vos domaines d'intérêt:",
            fields_options,
            default=[]
        )
        
        # Other field input
        other_field = st.text_input("Autre domaine:")
        if other_field.strip():
            fields_of_interest.append(other_field.strip())
        
        st.divider()
        
        # Preferred location
        preferred_location = st.radio(
            "🌍 Lieu d'études préféré",
            ["Maroc", "Étranger", "Peu importe"]
        )
        
        # Languages
        st.markdown("#### 🗣️ Langues maîtrisées")
        languages = st.multiselect(
            "Sélectionnez vos langues:",
            ["Français", "Anglais", "Arabe", "Espagnol", "Allemand", "Italien"],
            default=["Français"]
        )
        
        other_language = st.text_input("Autre langue:")
        if other_language.strip():
            languages.append(other_language.strip())
        
        st.divider()
        
        # Nationality
        nationality = st.selectbox(
            "🇲🇦 Nationalité",
            ["Marocaine", "Française", "Tunisienne", "Algérienne", "Autre"]
        )
        
        # Financial constraints
        financial_constraints = st.selectbox(
            "💰 Situation financière",
            [
                "Budget très limité (besoin de financement complet)",
                "Budget modéré (peut contribuer partiellement)",
                "Budget flexible",
                "Aucune contrainte financière"
            ]
        )
        
        st.divider()
        
        # Advanced options
        with st.expander("⚙️ Options avancées"):
            result_type = st.selectbox(
                "Type de résultats",
                ["both", "scholarships", "opportunities"],
                format_func=lambda x: {
                    "both": "Tout (Bourses + Formations)",
                    "scholarships": "💰 Bourses uniquement", 
                    "opportunities": "🎓 Formations uniquement"
                }[x]
            )
            
            max_results = st.slider("Nombre de résultats", 5, 50, 15)
        
        # Submit button
        submit_button = st.button(
            "🔍 Obtenir mes Recommandations",
            type="primary",
            use_container_width=True
        )
    
    # Main content
    if submit_button:
        # Validation
        if not fields_of_interest:
            st.error("⚠️ Veuillez sélectionner au moins un domaine d'intérêt.")
            return
        
        if not languages:
            st.error("⚠️ Veuillez sélectionner au moins une langue.")
            return
        
        # Prepare request
        profile_data = {
            "academic_level": academic_level,
            "fields_of_interest": fields_of_interest,
            "preferred_location": preferred_location,
            "languages": languages,
            "nationality": nationality,
            "financial_constraints": financial_constraints
        }
        
        request_data = {
            "profile": profile_data,
            "result_type": result_type,
            "max_results": max_results
        }
        
        # Show loading
        with st.spinner("🔍 Talab analyse votre profil et recherche les meilleures opportunités..."):
            response = call_api("/recommendations", "POST", request_data)
        
        if response:
            recommendations = response.get("recommendations", [])
            total_count = response.get("total_count", 0)
            
            if recommendations:
                # Success message
                st.success(f"🎉 Excellent! Talab a trouvé **{len(recommendations)}** recommandations sur **{total_count}** opportunités!")
                
                # Summary metrics
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.markdown(f"""
                        <div class="metric-container">
                            <h2 style="margin: 0; color: #C41E3A;">{len(recommendations)}</h2>
                            <p style="margin: 0;">📋 Résultats</p>
                        </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    scholarship_count = sum(1 for r in recommendations if r['type'] == 'scholarship')
                    st.markdown(f"""
                        <div class="metric-container">
                            <h2 style="margin: 0; color: #28a745;">{scholarship_count}</h2>
                            <p style="margin: 0;">💰 Bourses</p>
                        </div>
                    """, unsafe_allow_html=True)
                
                with col3:
                    opportunity_count = sum(1 for r in recommendations if r['type'] == 'opportunity')
                    st.markdown(f"""
                        <div class="metric-container">
                            <h2 style="margin: 0; color: #fd7e14;">{opportunity_count}</h2>
                            <p style="margin: 0;">🎓 Formations</p>
                        </div>
                    """, unsafe_allow_html=True)
                
                with col4:
                    avg_score = sum(r['score'] for r in recommendations) / len(recommendations)
                    st.markdown(f"""
                        <div class="metric-container">
                            <h2 style="margin: 0; color: #C41E3A;">{int(avg_score * 100)}%</h2>
                            <p style="margin: 0;">🎯 Compatibilité</p>
                        </div>
                    """, unsafe_allow_html=True)
                
                st.divider()
                
                # Search and filter options
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    search_filter = st.text_input("🔎 Rechercher dans les résultats:", placeholder="Tapez un nom, pays, domaine...")
                with col2:
                    sort_option = st.selectbox(
                        "📊 Trier par:",
                        ["score", "name"],
                        format_func=lambda x: {"score": "🎯 Compatibilité", "name": "📝 Nom"}[x]
                    )
                
                # Apply filters
                filtered_recs = recommendations
                if search_filter:
                    search_lower = search_filter.lower()
                    filtered_recs = [
                        r for r in recommendations 
                        if search_lower in r['nom'].lower() or 
                           search_lower in r['domaines_etudes'].lower() or
                           search_lower in r['lieu_etudes'].lower()
                    ]
                
                # Sort
                if sort_option == "name":
                    filtered_recs = sorted(filtered_recs, key=lambda x: x['nom'])
                else:
                    filtered_recs = sorted(filtered_recs, key=lambda x: x['score'], reverse=True)
                
                # Display results
                if filtered_recs:
                    st.markdown(f"### 📋 {len(filtered_recs)} recommandations trouvées")
                    
                    for i, rec in enumerate(filtered_recs):
                        display_recommendation_card(rec, i)
                else:
                    st.warning("🤷‍♂️ Aucun résultat ne correspond à votre recherche.")
                
                # Export option
                if st.button("📄 Télécharger en CSV"):
                    df = pd.DataFrame(recommendations)
                    csv = df.to_csv(index=False)
                    st.download_button(
                        label="⬇️ Télécharger le fichier",
                        data=csv,
                        file_name=f"talab_recommendations_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.csv",
                        mime="text/csv"
                    )
            else:
                st.warning("🤔 Aucune recommandation trouvée. Essayez d'élargir vos critères de recherche.")
    
    else:
        # Welcome screen
        st.markdown("### 📊 Découvrez l'Écosystème Talab")
        
        # Get stats
        with st.spinner("📊 Chargement des statistiques..."):
            stats = call_api("/stats")
        
        if stats:
            # Display stats
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown(f"""
                    <div class="metric-container">
                        <h2 style="margin: 0; color: #28a745;">{stats.get('total_scholarships', 0)}</h2>
                        <p style="margin: 0;">💰 Bourses disponibles</p>
                    </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                    <div class="metric-container">
                        <h2 style="margin: 0; color: #fd7e14;">{stats.get('total_opportunities', 0)}</h2>
                        <p style="margin: 0;">🎓 Formations disponibles</p>
                    </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown(f"""
                    <div class="metric-container">
                        <h2 style="margin: 0; color: #C41E3A;">{stats.get('total_items', 0)}</h2>
                        <p style="margin: 0;">📚 Total d'opportunités</p>
                    </div>
                """, unsafe_allow_html=True)
            
            # Charts
            if "academic_levels" in stats and stats["academic_levels"]:
                levels_data = stats["academic_levels"]
                fig = px.pie(
                    values=list(levels_data.values()),
                    names=list(levels_data.keys()),
                    title="📚 Distribution par Niveau Académique",
                    color_discrete_sequence=['#C41E3A', '#006233', '#FFD700', '#fd7e14']
                )
                st.plotly_chart(fig, use_container_width=True)
        
        # Instructions
        st.markdown("""
            <div class="welcome-box">
                <h3 style="color: #C41E3A;">🚀 Comment utiliser Talab?</h3>
                <ol>
                    <li><strong>Remplissez votre profil</strong> dans la barre latérale</li>
                    <li><strong>Cliquez sur "Chercher"</strong> pour obtenir des recommandations</li>
                    <li><strong>Explorez les résultats</strong> triés par compatibilité</li>
                    <li><strong>Exportez vos favoris</strong> en CSV</li>
                </ol>
            </div>
        """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()