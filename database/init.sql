-- Create tables for scholarships and study opportunities

CREATE TABLE IF NOT EXISTS scholarships (
    id SERIAL PRIMARY KEY,
    nom VARCHAR(500) NOT NULL,
    niveau_academique VARCHAR(200),
    domaines_etudes TEXT,
    fournisseur_pays VARCHAR(300),
    criteres_eligibilite TEXT,
    lieu_etudes VARCHAR(300),
    exigences_linguistiques VARCHAR(200),
    couverture_financiere TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS study_opportunities (
    id SERIAL PRIMARY KEY,
    nom VARCHAR(500) NOT NULL,
    niveau_academique VARCHAR(200),
    domaines_etudes TEXT,
    fournisseur_pays VARCHAR(300),
    criteres_eligibilite TEXT,
    lieu_etudes VARCHAR(300),
    exigences_linguistiques VARCHAR(200),
    couverture_financiere TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS user_submissions (
    id SERIAL PRIMARY KEY,
    academic_level VARCHAR(100),
    fields_of_interest TEXT,
    preferred_location VARCHAR(200),
    languages TEXT,
    nationality VARCHAR(100),
    financial_constraints VARCHAR(200),
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_scholarships_level ON scholarships(niveau_academique);
CREATE INDEX IF NOT EXISTS idx_scholarships_location ON scholarships(lieu_etudes);
CREATE INDEX IF NOT EXISTS idx_study_opportunities_level ON study_opportunities(niveau_academique);
CREATE INDEX IF NOT EXISTS idx_study_opportunities_location ON study_opportunities(lieu_etudes);