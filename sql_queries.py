import sqlite3
import pandas as pd

class FoodWasteQueries:
    def __init__(self, db_path='food_waste_management.db'):
        self.db_path = db_path
    
    def get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_path)
    
    def query_1_providers_receivers_by_city(self):
        """1. How many food providers and receivers are there in each city?"""
        query = """
        SELECT 
            p.City,
            COUNT(DISTINCT p.Provider_ID) as Provider_Count,
            COUNT(DISTINCT r.Receiver_ID) as Receiver_Count
        FROM providers p
        LEFT JOIN receivers r ON p.City = r.City
        GROUP BY p.City
        UNION
        SELECT 
            r.City,
            COUNT(DISTINCT p.Provider_ID) as Provider_Count,
            COUNT(DISTINCT r.Receiver_ID) as Receiver_Count
        FROM receivers r
        LEFT JOIN providers p ON r.City = p.City
        WHERE r.City NOT IN (SELECT City FROM providers)
        ORDER BY Provider_Count DESC, Receiver_Count DESC
        """
        return pd.read_sql_query(query, self.get_connection())
    
    def query_2_provider_type_contributions(self):
        """2. Which type of food provider contributes the most food?"""
        query = """
        SELECT 
            fl.Provider_Type,
            COUNT(*) as Food_Listings_Count,
            SUM(fl.Quantity) as Total_Quantity,
            AVG(fl.Quantity) as Avg_Quantity
        FROM food_listings fl
        GROUP BY fl.Provider_Type
        ORDER BY Total_Quantity DESC
        """
        return pd.read_sql_query(query, self.get_connection())
    
    def query_3_provider_contact_by_city(self):
        """3. What is the contact information of food providers in a specific city?"""
        query = """
        SELECT 
            Name,
            Type,
            Address,
            City,
            Contact
        FROM providers
        ORDER BY City, Name
        """
        return pd.read_sql_query(query, self.get_connection())
    
    def query_4_top_receivers_by_claims(self):
        """4. Which receivers have claimed the most food?"""
        query = """
        SELECT 
            r.Name,
            r.Type,
            r.City,
            COUNT(c.Claim_ID) as Total_Claims,
            COUNT(CASE WHEN c.Status = 'Completed' THEN 1 END) as Completed_Claims,
            COUNT(CASE WHEN c.Status = 'Pending' THEN 1 END) as Pending_Claims,
            COUNT(CASE WHEN c.Status = 'Cancelled' THEN 1 END) as Cancelled_Claims
        FROM receivers r
        LEFT JOIN claims c ON r.Receiver_ID = c.Receiver_ID
        GROUP BY r.Receiver_ID, r.Name, r.Type, r.City
        ORDER BY Total_Claims DESC
        LIMIT 20
        """
        return pd.read_sql_query(query, self.get_connection())
    
    def query_5_total_food_available(self):
        """5. What is the total quantity of food available from all providers?"""
        query = """
        SELECT 
            SUM(Quantity) as Total_Food_Available,
            COUNT(*) as Total_Food_Items,
            AVG(Quantity) as Average_Quantity_Per_Item
        FROM food_listings
        """
        return pd.read_sql_query(query, self.get_connection())
    
    def query_6_city_with_most_listings(self):
        """6. Which city has the highest number of food listings?"""
        query = """
        SELECT 
            Location as City,
            COUNT(*) as Food_Listings_Count,
            SUM(Quantity) as Total_Quantity
        FROM food_listings
        GROUP BY Location
        ORDER BY Food_Listings_Count DESC
        LIMIT 15
        """
        return pd.read_sql_query(query, self.get_connection())
    
    def query_7_common_food_types(self):
        """7. What are the most commonly available food types?"""
        query = """
        SELECT 
            Food_Name,
            COUNT(*) as Availability_Count,
            SUM(Quantity) as Total_Quantity,
            AVG(Quantity) as Avg_Quantity
        FROM food_listings
        GROUP BY Food_Name
        ORDER BY Availability_Count DESC, Total_Quantity DESC
        """
        return pd.read_sql_query(query, self.get_connection())
    
    def query_8_food_claims_by_item(self):
        """8. How many food claims have been made for each food item?"""
        query = """
        SELECT 
            fl.Food_Name,
            COUNT(c.Claim_ID) as Total_Claims,
            COUNT(CASE WHEN c.Status = 'Completed' THEN 1 END) as Completed_Claims,
            COUNT(CASE WHEN c.Status = 'Pending' THEN 1 END) as Pending_Claims,
            COUNT(CASE WHEN c.Status = 'Cancelled' THEN 1 END) as Cancelled_Claims,
            fl.Quantity as Available_Quantity
        FROM food_listings fl
        LEFT JOIN claims c ON fl.Food_ID = c.Food_ID
        GROUP BY fl.Food_ID, fl.Food_Name, fl.Quantity
        ORDER BY Total_Claims DESC
        """
        return pd.read_sql_query(query, self.get_connection())
    
    def query_9_top_provider_by_claims(self):
        """9. Which provider has had the highest number of successful food claims?"""
        query = """
        SELECT 
            p.Name,
            p.Type,
            p.City,
            COUNT(c.Claim_ID) as Total_Claims,
            COUNT(CASE WHEN c.Status = 'Completed' THEN 1 END) as Successful_Claims,
            COUNT(CASE WHEN c.Status = 'Pending' THEN 1 END) as Pending_Claims,
            COUNT(CASE WHEN c.Status = 'Cancelled' THEN 1 END) as Cancelled_Claims,
            ROUND(COUNT(CASE WHEN c.Status = 'Completed' THEN 1 END) * 100.0 / COUNT(c.Claim_ID), 2) as Success_Rate
        FROM providers p
        JOIN food_listings fl ON p.Provider_ID = fl.Provider_ID
        LEFT JOIN claims c ON fl.Food_ID = c.Food_ID
        GROUP BY p.Provider_ID, p.Name, p.Type, p.City
        HAVING Total_Claims > 0
        ORDER BY Successful_Claims DESC, Success_Rate DESC
        LIMIT 20
        """
        return pd.read_sql_query(query, self.get_connection())
    
    def query_10_claim_status_percentage(self):
        """10. What percentage of food claims are completed vs. pending vs. cancelled?"""
        query = """
        SELECT 
            Status,
            COUNT(*) as Count,
            ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM claims), 2) as Percentage
        FROM claims
        GROUP BY Status
        ORDER BY Count DESC
        """
        return pd.read_sql_query(query, self.get_connection())
    
    def query_11_avg_quantity_per_receiver(self):
        """11. What is the average quantity of food claimed per receiver?"""
        query = """
        SELECT 
            r.Type as Receiver_Type,
            COUNT(DISTINCT r.Receiver_ID) as Receiver_Count,
            COUNT(c.Claim_ID) as Total_Claims,
            ROUND(AVG(fl.Quantity), 2) as Avg_Quantity_Claimed,
            SUM(fl.Quantity) as Total_Quantity_Claimed
        FROM receivers r
        LEFT JOIN claims c ON r.Receiver_ID = c.Receiver_ID
        LEFT JOIN food_listings fl ON c.Food_ID = fl.Food_ID
        GROUP BY r.Type
        ORDER BY Avg_Quantity_Claimed DESC
        """
        return pd.read_sql_query(query, self.get_connection())
    
    def query_12_meal_type_claims(self):
        """12. Which meal type (breakfast, lunch, dinner, snacks) is claimed the most?"""
        query = """
        SELECT 
            fl.Meal_Type,
            COUNT(c.Claim_ID) as Total_Claims,
            COUNT(CASE WHEN c.Status = 'Completed' THEN 1 END) as Completed_Claims,
            COUNT(CASE WHEN c.Status = 'Pending' THEN 1 END) as Pending_Claims,
            COUNT(CASE WHEN c.Status = 'Cancelled' THEN 1 END) as Cancelled_Claims,
            SUM(fl.Quantity) as Total_Quantity_Available,
            ROUND(COUNT(c.Claim_ID) * 100.0 / (SELECT COUNT(*) FROM claims), 2) as Claim_Percentage
        FROM food_listings fl
        LEFT JOIN claims c ON fl.Food_ID = c.Food_ID
        GROUP BY fl.Meal_Type
        ORDER BY Total_Claims DESC
        """
        return pd.read_sql_query(query, self.get_connection())
    
    def query_13_total_donations_by_provider(self):
        """13. What is the total quantity of food donated by each provider?"""
        query = """
        SELECT 
            p.Name,
            p.Type,
            p.City,
            COUNT(fl.Food_ID) as Food_Items_Donated,
            SUM(fl.Quantity) as Total_Quantity_Donated,
            AVG(fl.Quantity) as Avg_Quantity_Per_Item
        FROM providers p
        LEFT JOIN food_listings fl ON p.Provider_ID = fl.Provider_ID
        GROUP BY p.Provider_ID, p.Name, p.Type, p.City
        ORDER BY Total_Quantity_Donated DESC
        LIMIT 20
        """
        return pd.read_sql_query(query, self.get_connection())
    
    def query_14_food_waste_trends_by_category(self):
        """14. Food wastage trends based on categories and expiry dates"""
        query = """
        SELECT 
            fl.Food_Type,
            fl.Meal_Type,
            COUNT(*) as Total_Items,
            SUM(fl.Quantity) as Total_Quantity,
            COUNT(CASE WHEN c.Status = 'Completed' THEN 1 END) as Claimed_Items,
            COUNT(CASE WHEN c.Status IS NULL THEN 1 END) as Unclaimed_Items,
            ROUND(COUNT(CASE WHEN c.Status = 'Completed' THEN 1 END) * 100.0 / COUNT(*), 2) as Claim_Rate
        FROM food_listings fl
        LEFT JOIN claims c ON fl.Food_ID = c.Food_ID
        GROUP BY fl.Food_Type, fl.Meal_Type
        ORDER BY Claim_Rate ASC, Total_Quantity DESC
        """
        return pd.read_sql_query(query, self.get_connection())
    
    def query_15_location_based_distribution_analysis(self):
        """15. Location-based analysis for food distribution optimization"""
        query = """
        SELECT 
            fl.Location as City,
            COUNT(DISTINCT fl.Provider_ID) as Provider_Count,
            COUNT(DISTINCT r.Receiver_ID) as Receiver_Count,
            COUNT(fl.Food_ID) as Food_Items_Available,
            SUM(fl.Quantity) as Total_Quantity_Available,
            COUNT(c.Claim_ID) as Total_Claims,
            COUNT(CASE WHEN c.Status = 'Completed' THEN 1 END) as Completed_Claims,
            ROUND(COUNT(CASE WHEN c.Status = 'Completed' THEN 1 END) * 100.0 / NULLIF(COUNT(c.Claim_ID), 0), 2) as Distribution_Efficiency
        FROM food_listings fl
        LEFT JOIN claims c ON fl.Food_ID = c.Food_ID
        LEFT JOIN receivers r ON r.City = fl.Location
        GROUP BY fl.Location
        ORDER BY Total_Quantity_Available DESC
        LIMIT 20
        """
        return pd.read_sql_query(query, self.get_connection())
    
    def get_all_queries_results(self):
        """Execute all queries and return results"""
        results = {}
        
        queries = [
            ("Providers & Receivers by City", self.query_1_providers_receivers_by_city),
            ("Provider Type Contributions", self.query_2_provider_type_contributions),
            ("Provider Contact Information", self.query_3_provider_contact_by_city),
            ("Top Receivers by Claims", self.query_4_top_receivers_by_claims),
            ("Total Food Available", self.query_5_total_food_available),
            ("Cities with Most Listings", self.query_6_city_with_most_listings),
            ("Common Food Types", self.query_7_common_food_types),
            ("Food Claims by Item", self.query_8_food_claims_by_item),
            ("Top Providers by Claims", self.query_9_top_provider_by_claims),
            ("Claim Status Distribution", self.query_10_claim_status_percentage),
            ("Average Quantity per Receiver", self.query_11_avg_quantity_per_receiver),
            ("Meal Type Claims Analysis", self.query_12_meal_type_claims),
            ("Total Donations by Provider", self.query_13_total_donations_by_provider),
            ("Food Waste Trends by Category", self.query_14_food_waste_trends_by_category),
            ("Location-based Distribution Analysis", self.query_15_location_based_distribution_analysis)
        ]
        
        for name, query_func in queries:
            try:
                results[name] = query_func()
            except Exception as e:
                results[name] = f"Error executing {name}: {str(e)}"
        
        return results 