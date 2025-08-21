#!/usr/bin/env python3
"""
Sample Analysis Script for Food Waste Management System
Demonstrates the SQL queries and data analysis capabilities
"""

import pandas as pd
import sqlite3
from sql_queries import FoodWasteQueries
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

def main():
    """Run sample analysis and display results"""
    print("🍽️ Food Waste Management System - Sample Analysis")
    print("="*60)
    
    # Initialize queries
    queries = FoodWasteQueries()
    
    # Run sample queries and display results
    print("\n📊 Running Sample Analysis...")
    
    # 1. Provider Type Contributions
    print("\n1️⃣ Provider Type Contributions:")
    provider_data = queries.query_2_provider_type_contributions()
    print(provider_data.to_string(index=False))
    
    # 2. Total Food Available
    print("\n2️⃣ Total Food Available:")
    total_food = queries.query_5_total_food_available()
    print(total_food.to_string(index=False))
    
    # 3. Claim Status Distribution
    print("\n3️⃣ Claim Status Distribution:")
    claim_status = queries.query_10_claim_status_percentage()
    print(claim_status.to_string(index=False))
    
    # 4. Top Cities by Food Listings
    print("\n4️⃣ Top Cities by Food Listings:")
    cities_data = queries.query_6_city_with_most_listings()
    print(cities_data.head(10).to_string(index=False))
    
    # 5. Common Food Types
    print("\n5️⃣ Common Food Types:")
    food_types = queries.query_7_common_food_types()
    print(food_types.head(10).to_string(index=False))
    
    # 6. Top Providers by Claims
    print("\n6️⃣ Top Providers by Claims:")
    top_providers = queries.query_9_top_provider_by_claims()
    print(top_providers.head(10).to_string(index=False))
    
    # 7. Food Waste Trends
    print("\n7️⃣ Food Waste Trends by Category:")
    waste_trends = queries.query_14_food_waste_trends_by_category()
    print(waste_trends.head(10).to_string(index=False))
    
    # 8. Location-based Distribution Analysis
    print("\n8️⃣ Location-based Distribution Analysis:")
    location_analysis = queries.query_15_location_based_distribution_analysis()
    print(location_analysis.head(10).to_string(index=False))
    
    # Summary Statistics
    print("\n" + "="*60)
    print("📋 SUMMARY STATISTICS")
    print("="*60)
    
    # Get database connection for additional stats
    conn = queries.get_connection()
    
    # Basic counts
    tables = ['providers', 'receivers', 'food_listings', 'claims']
    for table in tables:
        count = pd.read_sql_query(f"SELECT COUNT(*) as count FROM {table}", conn)['count'].iloc[0]
        print(f"📊 {table.capitalize()}: {count:,} records")
    
    # Food quantity stats
    food_stats = pd.read_sql_query("""
        SELECT 
            COUNT(*) as total_items,
            SUM(Quantity) as total_quantity,
            AVG(Quantity) as avg_quantity,
            MIN(Quantity) as min_quantity,
            MAX(Quantity) as max_quantity
        FROM food_listings
    """, conn)
    
    print(f"\n🍽️ Food Statistics:")
    print(f"   Total Items: {food_stats['total_items'].iloc[0]:,}")
    print(f"   Total Quantity: {food_stats['total_quantity'].iloc[0]:,}")
    print(f"   Average Quantity: {food_stats['avg_quantity'].iloc[0]:.2f}")
    print(f"   Quantity Range: {food_stats['min_quantity'].iloc[0]} - {food_stats['max_quantity'].iloc[0]}")
    
    # Claim efficiency
    claim_efficiency = pd.read_sql_query("""
        SELECT 
            COUNT(*) as total_claims,
            COUNT(CASE WHEN Status = 'Completed' THEN 1 END) as completed_claims,
            COUNT(CASE WHEN Status = 'Pending' THEN 1 END) as pending_claims,
            COUNT(CASE WHEN Status = 'Cancelled' THEN 1 END) as cancelled_claims,
            ROUND(COUNT(CASE WHEN Status = 'Completed' THEN 1 END) * 100.0 / COUNT(*), 2) as completion_rate
        FROM claims
    """, conn)
    
    print(f"\n📋 Claim Efficiency:")
    print(f"   Total Claims: {claim_efficiency['total_claims'].iloc[0]:,}")
    print(f"   Completed: {claim_efficiency['completed_claims'].iloc[0]:,}")
    print(f"   Pending: {claim_efficiency['pending_claims'].iloc[0]:,}")
    print(f"   Cancelled: {claim_efficiency['cancelled_claims'].iloc[0]:,}")
    print(f"   Completion Rate: {claim_efficiency['completion_rate'].iloc[0]}%")
    
    # Geographic coverage
    geographic_stats = pd.read_sql_query("""
        SELECT 
            COUNT(DISTINCT p.City) as provider_cities,
            COUNT(DISTINCT r.City) as receiver_cities,
            COUNT(DISTINCT fl.Location) as food_cities
        FROM providers p
        CROSS JOIN receivers r
        CROSS JOIN food_listings fl
    """, conn)
    
    print(f"\n🌍 Geographic Coverage:")
    print(f"   Cities with Providers: {geographic_stats['provider_cities'].iloc[0]:,}")
    print(f"   Cities with Receivers: {geographic_stats['receiver_cities'].iloc[0]:,}")
    print(f"   Cities with Food Listings: {geographic_stats['food_cities'].iloc[0]:,}")
    
    conn.close()
    
    print("\n" + "="*60)
    print("🎯 Key Insights:")
    print("="*60)
    
    # Analyze the data for insights
    print("1. 🏪 Provider Analysis:")
    if not provider_data.empty:
        top_provider = provider_data.iloc[0]
        print(f"   - {top_provider['Provider_Type']} contributes the most food ({top_provider['Total_Quantity']:,} units)")
    
    print("2. 🍽️ Food Distribution:")
    if not food_types.empty:
        top_food = food_types.iloc[0]
        print(f"   - {top_food['Food_Name']} is the most commonly available food ({top_food['Availability_Count']} listings)")
    
    print("3. 📍 Geographic Insights:")
    if not cities_data.empty:
        top_city = cities_data.iloc[0]
        print(f"   - {top_city['City']} has the most food listings ({top_city['Food_Listings_Count']} items)")
    
    print("4. ⚡ Efficiency Metrics:")
    if not claim_status.empty:
        completed_pct = claim_status[claim_status['Status'] == 'Completed']['Percentage'].iloc[0]
        print(f"   - {completed_pct}% of food claims are successfully completed")
    
    print("5. 🚨 Waste Reduction Opportunities:")
    if not waste_trends.empty:
        low_claim_rate = waste_trends[waste_trends['Claim_Rate'] < 50].head(1)
        if not low_claim_rate.empty:
            item = low_claim_rate.iloc[0]
            print(f"   - {item['Food_Type']} ({item['Meal_Type']}) has low claim rate ({item['Claim_Rate']}%) - potential waste")
    
    print("\n🎉 Analysis complete! Run 'streamlit run app.py' for interactive exploration.")

if __name__ == "__main__":
    main() 