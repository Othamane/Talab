#!/usr/bin/env python3
"""
Data loading script to populate the database with CSV data
"""

import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
import os
import sys
import time

def wait_for_db(max_retries=30):
    """Wait for database to be ready"""
    for i in range(max_retries):
        try:
            conn = psycopg2.connect(
                host=os.getenv("DB_HOST", "postgres"),
                port=os.getenv("DB_PORT", "5432"),
                database=os.getenv("DB_NAME", "education_app"),
                user=os.getenv("DB_USER", "postgres"),
                password=os.getenv("DB_PASSWORD", "postgres")
            )
            conn.close()
            print("Database is ready!")
            return True
        except psycopg2.OperationalError:
            print(f"Waiting for database... ({i+1}/{max_retries})")
            time.sleep(2)
    
    print("Database not ready after maximum retries")
    return False

def load_csv_to_db(csv_file, table_name, conn):
    """Load CSV data into database table"""
    try:
        # Read CSV
        df = pd.read_csv(csv_file)
        print(f"Loading {len(df)} records from {csv_file} to {table_name}")
        
        # Prepare data for insertion
        columns = [
            'nom', 'niveau_academique', 'domaines_etudes', 'fournisseur_pays',
            'criteres_eligibilite', 'lieu_etudes', 'exigences_linguistiques', 'couverture_financiere'
        ]
        
        # Map CSV columns to database columns
        csv_columns = [
            'Nom', 'Niveau Académique', 'Domaine(s) d\'Études', 'Fournisseur / Pays',
            'Critères d\'Éligibilité', 'Lieu d\'Études', 'Exigences Linguistiques', 'Couverture Financière'
        ]
        
        # Prepare values for insertion
        values = []
        for _, row in df.iterrows():
            value_tuple = tuple(str(row[col]) if pd.notna(row[col]) else '' for col in csv_columns)
            values.append(value_tuple)
        
        # Insert data
        with conn.cursor() as cursor:
            # Clear existing data
            cursor.execute(f"DELETE FROM {table_name}")
            
            # Insert new data
            insert_query = f"""
                INSERT INTO {table_name} 
                ({', '.join(columns)}) 
                VALUES %s
            """
            
            execute_values(cursor, insert_query, values, template=None, page_size=1000)
            
        conn.commit()
        print(f"Successfully loaded {len(values)} records into {table_name}")
        return True
        
    except Exception as e:
        print(f"Error loading data into {table_name}: {e}")
        conn.rollback()
        return False

def main():
    """Main function"""
    print("Starting data loading process...")
    
    # Wait for database
    if not wait_for_db():
        sys.exit(1)
    
    try:
        # Connect to database
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST", "postgres"),
            port=os.getenv("DB_PORT", "5432"),
            database=os.getenv("DB_NAME", "education_app"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", "postgres")
        )
        
        # Load scholarships data
        scholarships_file = "/app/data/scholarships.csv"
        if os.path.exists(scholarships_file):
            load_csv_to_db(scholarships_file, "scholarships", conn)
        else:
            print(f"Scholarships file not found: {scholarships_file}")
        
        # Load study opportunities data
        opportunities_file = "/app/data/study_opportunities.csv"
        if os.path.exists(opportunities_file):
            load_csv_to_db(opportunities_file, "study_opportunities", conn)
        else:
            print(f"Study opportunities file not found: {opportunities_file}")
        
        conn.close()
        print("Data loading completed successfully!")
        
    except Exception as e:
        print(f"Error in data loading process: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()