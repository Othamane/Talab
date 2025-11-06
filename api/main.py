from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors
from sklearn.metrics.pairwise import cosine_similarity
import os
import psycopg2
from psycopg2.extras import RealDictCursor
import logging
from datetime import datetime
import re

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Talab API - Morocco Education Opportunities", 
    version="1.0.0",
    description="🎓 Talab (طلب) - Votre plateforme intelligente pour l'éducation supérieure au Maroc",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class StudentProfile(BaseModel):
    academic_level: str
    fields_of_interest: List[str]
    preferred_location: str
    languages: List[str]
    nationality: str
    financial_constraints: str

class RecommendationRequest(BaseModel):
    profile: StudentProfile
    result_type: str = "both"  # "scholarships", "opportunities", "both"
    max_results: int = 10

class OpportunityItem(BaseModel):
    id: int
    nom: str
    niveau_academique: str
    domaines_etudes: str
    fournisseur_pays: str
    criteres_eligibilite: str
    lieu_etudes: str
    exigences_linguistiques: str
    couverture_financiere: str
    score: float
    type: str  # "scholarship" or "opportunity"

class RecommendationResponse(BaseModel):
    recommendations: List[OpportunityItem]
    total_count: int
    profile_summary: dict

# Global variables for ML models
scholarships_df = None
opportunities_df = None
combined_df = None
vectorizer = None
nn_model = None
feature_matrix = None

def get_db_connection():
    """Get database connection"""
    try:
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST", "postgres"),
            port=os.getenv("DB_PORT", "5432"),
            database=os.getenv("DB_NAME", "talab_db"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", "postgres")
        )
        return conn
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        return None

def load_data():
    """Load data from CSV files with proper error handling"""
    global scholarships_df, opportunities_df, combined_df
    
    try:
        # Try different paths for CSV files
        csv_paths = [
            "../data/scholarships.csv",
            "data/scholarships.csv", 
            "./data/scholarships.csv"
        ]
        
        scholarships_path = None
        opportunities_path = None
        
        for path in csv_paths:
            if os.path.exists(path):
                scholarships_path = path
                opportunities_path = path.replace("scholarships.csv", "study_opportunities.csv")
                break
        
        if not scholarships_path:
            logger.error("CSV files not found in expected locations")
            return False
        
        logger.info(f"Loading data from: {scholarships_path}")
        
        # Load CSV files with proper encoding and error handling
        try:
            scholarships_df = pd.read_csv(
                scholarships_path,
                encoding='utf-8',
                quotechar='"',
                escapechar='\\',
                on_bad_lines='skip'  # Skip problematic lines
            )
        except Exception as e:
            logger.warning(f"Error with utf-8 encoding, trying latin-1: {e}")
            scholarships_df = pd.read_csv(
                scholarships_path,
                encoding='latin-1',
                quotechar='"',
                escapechar='\\',
                on_bad_lines='skip'
            )
        
        try:
            opportunities_df = pd.read_csv(
                opportunities_path,
                encoding='utf-8',
                quotechar='"',
                escapechar='\\',
                on_bad_lines='skip'
            )
        except Exception as e:
            logger.warning(f"Error with utf-8 encoding, trying latin-1: {e}")
            opportunities_df = pd.read_csv(
                opportunities_path,
                encoding='latin-1',
                quotechar='"',
                escapechar='\\',
                on_bad_lines='skip'
            )
        
        # Verify expected columns exist
        expected_columns = [
            'Nom', 'Niveau Académique', 'Domaine(s) d\'Études', 
            'Fournisseur / Pays', 'Critères d\'Éligibilité', 
            'Lieu d\'Études', 'Exigences Linguistiques', 'Couverture Financière'
        ]
        
        # Check and fix column names
        for df, name in [(scholarships_df, "scholarships"), (opportunities_df, "opportunities")]:
            logger.info(f"{name} columns: {list(df.columns)}")
            missing_cols = set(expected_columns) - set(df.columns)
            if missing_cols:
                logger.warning(f"Missing columns in {name}: {missing_cols}")
                # Add missing columns with empty values
                for col in missing_cols:
                    df[col] = ""
        
        # Add type column
        scholarships_df['type'] = 'scholarship'
        opportunities_df['type'] = 'opportunity'
        
        # Add id column
        scholarships_df['id'] = range(1, len(scholarships_df) + 1)
        opportunities_df['id'] = range(1, len(opportunities_df) + 1)
        
        # Combine dataframes
        combined_df = pd.concat([scholarships_df, opportunities_df], ignore_index=True)
        
        # Clean data
        combined_df = combined_df.fillna("")
        
        logger.info(f"✅ Loaded {len(scholarships_df)} scholarships and {len(opportunities_df)} opportunities")
        logger.info(f"📊 Total opportunities: {len(combined_df)}")
        return True
        
    except Exception as e:
        logger.error(f"❌ Error loading data: {e}")
        logger.error(f"Current working directory: {os.getcwd()}")
        logger.error(f"Available files: {os.listdir('.')}")
        return False

def preprocess_text(text):
    """Preprocess text for vectorization"""
    if pd.isna(text) or text == "":
        return ""
    
    # Convert to lowercase and remove special characters
    text = str(text).lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text

def create_feature_text(row):
    """Create feature text from row data"""
    features = []
    
    # Add academic level
    if 'Niveau Académique' in row and row['Niveau Académique']:
        features.append(preprocess_text(row['Niveau Académique']))
    
    # Add study fields
    if 'Domaine(s) d\'Études' in row and row['Domaine(s) d\'Études']:
        features.append(preprocess_text(row['Domaine(s) d\'Études']))
    
    # Add location
    if 'Lieu d\'Études' in row and row['Lieu d\'Études']:
        features.append(preprocess_text(row['Lieu d\'Études']))
    
    # Add language requirements
    if 'Exigences Linguistiques' in row and row['Exigences Linguistiques']:
        features.append(preprocess_text(row['Exigences Linguistiques']))
    
    # Add provider/country
    if 'Fournisseur / Pays' in row and row['Fournisseur / Pays']:
        features.append(preprocess_text(row['Fournisseur / Pays']))
    
    return ' '.join(features)

def initialize_ml_models():
    """Initialize ML models for recommendations"""
    global vectorizer, nn_model, feature_matrix, combined_df
    
    try:
        if combined_df is None or len(combined_df) == 0:
            logger.error("No data available for ML model initialization")
            return False
        
        logger.info("🤖 Initializing ML models...")
        
        # Create feature text for each item
        combined_df['feature_text'] = combined_df.apply(create_feature_text, axis=1)
        
        # Initialize TF-IDF vectorizer
        vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2),
            min_df=1,
            max_df=0.8
        )
        
        # Fit vectorizer and transform feature texts
        feature_matrix = vectorizer.fit_transform(combined_df['feature_text'])
        
        # Initialize KNN model
        nn_model = NearestNeighbors(
            n_neighbors=min(20, len(combined_df)),
            metric='cosine',
            algorithm='brute'
        )
        nn_model.fit(feature_matrix)
        
        logger.info("✅ ML models initialized successfully")
        return True
        
    except Exception as e:
        logger.error(f"❌ Error initializing ML models: {e}")
        return False

def create_user_profile_vector(profile: StudentProfile):
    """Create feature vector from user profile"""
    try:
        # Create feature text from user profile
        features = []
        
        # Add academic level
        features.append(preprocess_text(profile.academic_level))
        
        # Add fields of interest
        for field in profile.fields_of_interest:
            features.append(preprocess_text(field))
        
        # Add preferred location
        features.append(preprocess_text(profile.preferred_location))
        
        # Add languages
        for lang in profile.languages:
            features.append(preprocess_text(lang))
        
        # Add nationality
        features.append(preprocess_text(profile.nationality))
        
        user_text = ' '.join(features)
        
        # Transform using the trained vectorizer
        user_vector = vectorizer.transform([user_text])
        
        return user_vector
        
    except Exception as e:
        logger.error(f"Error creating user profile vector: {e}")
        return None

def filter_by_eligibility(df, profile: StudentProfile):
    """Filter opportunities based on eligibility criteria"""
    filtered_df = df.copy()
    
    # Filter by academic level (flexible matching)
    if profile.academic_level:
        # Extract key terms from academic level
        level_terms = []
        if "baccalauréat" in profile.academic_level.lower() or "terminale" in profile.academic_level.lower():
            level_terms = ["licence", "baccalauréat", "undergraduate", "bachelor"]
        elif "licence" in profile.academic_level.lower():
            level_terms = ["licence", "master", "bachelor", "graduate"]
        elif "master" in profile.academic_level.lower():
            level_terms = ["master", "doctorat", "graduate", "phd"]
        elif "doctorat" in profile.academic_level.lower():
            level_terms = ["doctorat", "phd", "post"]
        
        if level_terms:
            pattern = '|'.join(level_terms)
            level_mask = filtered_df['Niveau Académique'].str.contains(
                pattern, case=False, na=False
            )
            filtered_df = filtered_df[level_mask]
    
    # Filter by location preference
    if profile.preferred_location and profile.preferred_location.lower() not in ["any", "peu importe"]:
        if profile.preferred_location.lower() in ["morocco", "maroc"]:
            location_mask = filtered_df['Lieu d\'Études'].str.contains(
                'maroc|morocco|casablanca|rabat|fès|meknès|tanger|agadir|oujda', case=False, na=False
            )
        else:  # Étranger
            location_mask = ~filtered_df['Lieu d\'Études'].str.contains(
                'maroc|morocco', case=False, na=False
            )
        filtered_df = filtered_df[location_mask]
    
    # Filter by language compatibility
    if profile.languages:
        lang_patterns = '|'.join([lang.lower() for lang in profile.languages])
        lang_mask = filtered_df['Exigences Linguistiques'].str.contains(
            lang_patterns, case=False, na=False
        )
        # Include entries with no specific language requirements
        no_lang_mask = (filtered_df['Exigences Linguistiques'] == "") | \
                      (filtered_df['Exigences Linguistiques'].str.contains('non spécifié', case=False, na=False))
        filtered_df = filtered_df[lang_mask | no_lang_mask]
    
    return filtered_df

@app.on_event("startup")
async def startup_event():
    """Initialize data and models on startup"""
    logger.info("🎓 Starting Talab API...")
    
    if not load_data():
        logger.error("❌ Failed to load data")
        return
    
    if not initialize_ml_models():
        logger.error("❌ Failed to initialize ML models")
        return
    
    logger.info("✅ Talab API startup complete")

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Talab API - Morocco Education Opportunities",
        "description": "🎓 Talab (طلب) - Votre plateforme intelligente pour l'éducation supérieure au Maroc",
        "version": "1.0.0",
        "status": "active",
        "endpoints": {
            "recommendations": "/recommendations",
            "health": "/health",
            "stats": "/stats",
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "service": "Talab API",
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "data_loaded": combined_df is not None,
        "models_initialized": vectorizer is not None and nn_model is not None,
        "total_opportunities": len(combined_df) if combined_df is not None else 0
    }

@app.post("/recommendations", response_model=RecommendationResponse)
async def get_recommendations(request: RecommendationRequest):
    """Get personalized recommendations for a student"""
    try:
        profile = request.profile
        
        # Validate models are initialized
        if vectorizer is None or nn_model is None or combined_df is None:
            raise HTTPException(status_code=500, detail="ML models not initialized")
        
        # Create user profile vector
        user_vector = create_user_profile_vector(profile)
        if user_vector is None:
            raise HTTPException(status_code=400, detail="Could not process user profile")
        
        # Filter data based on result type
        if request.result_type == "scholarships":
            working_df = combined_df[combined_df['type'] == 'scholarship'].copy()
        elif request.result_type == "opportunities":
            working_df = combined_df[combined_df['type'] == 'opportunity'].copy()
        else:
            working_df = combined_df.copy()
        
        # Apply eligibility filters
        filtered_df = filter_by_eligibility(working_df, profile)
        
        if len(filtered_df) == 0:
            return RecommendationResponse(
                recommendations=[],
                total_count=0,
                profile_summary={
                    "academic_level": profile.academic_level,
                    "fields_count": len(profile.fields_of_interest),
                    "preferred_location": profile.preferred_location,
                    "languages_count": len(profile.languages)
                }
            )
        
        # Get indices of filtered items
        filtered_indices = filtered_df.index.tolist()
        
        # Calculate similarity scores
        similarities = cosine_similarity(user_vector, feature_matrix[filtered_indices]).flatten()
        
        # Add similarity scores to dataframe
        filtered_df = filtered_df.copy()
        filtered_df['similarity_score'] = similarities
        
        # Sort by similarity score
        filtered_df = filtered_df.sort_values('similarity_score', ascending=False)
        
        # Limit results
        top_results = filtered_df.head(request.max_results)
        
        # Convert to response format
        recommendations = []
        for _, row in top_results.iterrows():
            recommendations.append(OpportunityItem(
                id=int(row['id']),
                nom=row['Nom'],
                niveau_academique=row['Niveau Académique'],
                domaines_etudes=row['Domaine(s) d\'Études'],
                fournisseur_pays=row['Fournisseur / Pays'],
                criteres_eligibilite=row['Critères d\'Éligibilité'],
                lieu_etudes=row['Lieu d\'Études'],
                exigences_linguistiques=row['Exigences Linguistiques'],
                couverture_financiere=row['Couverture Financière'],
                score=float(row['similarity_score']),
                type=row['type']
            ))
        
        return RecommendationResponse(
            recommendations=recommendations,
            total_count=len(filtered_df),
            profile_summary={
                "academic_level": profile.academic_level,
                "fields_count": len(profile.fields_of_interest),
                "preferred_location": profile.preferred_location,
                "languages_count": len(profile.languages),
                "total_matches": len(filtered_df)
            }
        )
        
    except Exception as e:
        logger.error(f"Error generating recommendations: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.post("/submit-profile")
async def submit_profile(profile: StudentProfile):
    """Submit user profile for analytics (optional)"""
    try:
        conn = get_db_connection()
        if conn is None:
            return {"status": "warning", "message": "Profile not saved - database unavailable"}
        
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO user_submissions 
                (academic_level, fields_of_interest, preferred_location, languages, nationality, financial_constraints)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                profile.academic_level,
                ', '.join(profile.fields_of_interest),
                profile.preferred_location,
                ', '.join(profile.languages),
                profile.nationality,
                profile.financial_constraints
            ))
        
        conn.commit()
        conn.close()
        
        return {"status": "success", "message": "Profile submitted successfully"}
        
    except Exception as e:
        logger.error(f"Error submitting profile: {e}")
        return {"status": "error", "message": "Failed to submit profile"}

@app.get("/stats")
async def get_stats():
    """Get basic statistics about the data"""
    try:
        if combined_df is None:
            raise HTTPException(status_code=500, detail="Data not loaded")
        
        stats = {
            "service": "Talab API",
            "total_scholarships": len(scholarships_df) if scholarships_df is not None else 0,
            "total_opportunities": len(opportunities_df) if opportunities_df is not None else 0,
            "total_items": len(combined_df),
            "academic_levels": combined_df['Niveau Académique'].value_counts().to_dict(),
            "locations": combined_df['Lieu d\'Études'].value_counts().head(10).to_dict(),
            "providers": combined_df['Fournisseur / Pays'].value_counts().head(10).to_dict()
        }
        
        return stats
        
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail="Failed to get statistics")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 