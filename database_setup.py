import sqlite3
import pandas as pd
import os

def create_database():
    """Create SQLite database and tables from CSV data"""
    
    # Create database connection
    conn = sqlite3.connect('food_waste_management.db')
    cursor = conn.cursor()
    
    # Read CSV files
    providers_df = pd.read_csv('data/providers_data.csv')
    receivers_df = pd.read_csv('data/receivers_data.csv')
    food_listings_df = pd.read_csv('data/food_listings_data.csv')
    claims_df = pd.read_csv('data/claims_data.csv')
    
    # Create tables
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS providers (
            Provider_ID INTEGER PRIMARY KEY,
            Name TEXT,
            Type TEXT,
            Address TEXT,
            City TEXT,
            Contact TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS receivers (
            Receiver_ID INTEGER PRIMARY KEY,
            Name TEXT,
            Type TEXT,
            City TEXT,
            Contact TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS food_listings (
            Food_ID INTEGER PRIMARY KEY,
            Food_Name TEXT,
            Quantity INTEGER,
            Expiry_Date TEXT,
            Provider_ID INTEGER,
            Provider_Type TEXT,
            Location TEXT,
            Food_Type TEXT,
            Meal_Type TEXT,
            FOREIGN KEY (Provider_ID) REFERENCES providers (Provider_ID)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS claims (
            Claim_ID INTEGER PRIMARY KEY,
            Food_ID INTEGER,
            Receiver_ID INTEGER,
            Status TEXT,
            Timestamp TEXT,
            FOREIGN KEY (Food_ID) REFERENCES food_listings (Food_ID),
            FOREIGN KEY (Receiver_ID) REFERENCES receivers (Receiver_ID)
        )
    ''')
    
    # Insert data into tables
    providers_df.to_sql('providers', conn, if_exists='replace', index=False)
    receivers_df.to_sql('receivers', conn, if_exists='replace', index=False)
    food_listings_df.to_sql('food_listings', conn, if_exists='replace', index=False)
    claims_df.to_sql('claims', conn, if_exists='replace', index=False)
    
    # Create indexes for better performance
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_provider_city ON providers(City)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_receiver_city ON receivers(City)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_food_provider ON food_listings(Provider_ID)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_claims_food ON claims(Food_ID)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_claims_receiver ON claims(Receiver_ID)')
    
    conn.commit()
    conn.close()
    
    print("Database created successfully!")
    print("Tables: providers, receivers, food_listings, claims")
    print("Indexes created for better query performance")

if __name__ == "__main__":
    create_database() 