import sqlite3
import pandas as pd
from datetime import datetime

class CRUDOperations:
    def __init__(self, db_path='food_waste_management.db'):
        self.db_path = db_path
    
    def get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_path)
    
    # CREATE Operations
    def add_food_listing(self, food_name, quantity, expiry_date, provider_id, provider_type, location, food_type, meal_type):
        """Add a new food listing"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO food_listings (Food_Name, Quantity, Expiry_Date, Provider_ID, Provider_Type, Location, Food_Type, Meal_Type)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (food_name, quantity, expiry_date, provider_id, provider_type, location, food_type, meal_type))
            
            food_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return {"success": True, "message": f"Food listing added with ID: {food_id}", "food_id": food_id}
        except Exception as e:
            return {"success": False, "message": f"Error adding food listing: {str(e)}"}
    
    def add_provider(self, name, provider_type, address, city, contact):
        """Add a new provider"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO providers (Name, Type, Address, City, Contact)
                VALUES (?, ?, ?, ?, ?)
            ''', (name, provider_type, address, city, contact))
            
            provider_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return {"success": True, "message": f"Provider added with ID: {provider_id}", "provider_id": provider_id}
        except Exception as e:
            return {"success": False, "message": f"Error adding provider: {str(e)}"}
    
    def add_receiver(self, name, receiver_type, city, contact):
        """Add a new receiver"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO receivers (Name, Type, City, Contact)
                VALUES (?, ?, ?, ?)
            ''', (name, receiver_type, city, contact))
            
            receiver_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return {"success": True, "message": f"Receiver added with ID: {receiver_id}", "receiver_id": receiver_id}
        except Exception as e:
            return {"success": False, "message": f"Error adding receiver: {str(e)}"}
    
    def add_claim(self, food_id, receiver_id, status="Pending"):
        """Add a new food claim"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            timestamp = datetime.now().strftime("%m/%d/%Y %H:%M")
            
            cursor.execute('''
                INSERT INTO claims (Food_ID, Receiver_ID, Status, Timestamp)
                VALUES (?, ?, ?, ?)
            ''', (food_id, receiver_id, status, timestamp))
            
            claim_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return {"success": True, "message": f"Claim added with ID: {claim_id}", "claim_id": claim_id}
        except Exception as e:
            return {"success": False, "message": f"Error adding claim: {str(e)}"}
    
    # READ Operations
    def get_food_listings(self, filters=None):
        """Get food listings with optional filters"""
        try:
            conn = self.get_connection()
            
            query = "SELECT * FROM food_listings"
            params = []
            
            if filters:
                conditions = []
                if filters.get('city'):
                    conditions.append("Location = ?")
                    params.append(filters['city'])
                if filters.get('provider_type'):
                    conditions.append("Provider_Type = ?")
                    params.append(filters['provider_type'])
                if filters.get('food_type'):
                    conditions.append("Food_Type = ?")
                    params.append(filters['food_type'])
                if filters.get('meal_type'):
                    conditions.append("Meal_Type = ?")
                    params.append(filters['meal_type'])
                
                if conditions:
                    query += " WHERE " + " AND ".join(conditions)
            
            query += " ORDER BY Expiry_Date ASC"
            
            df = pd.read_sql_query(query, conn, params=params)
            conn.close()
            
            return df
        except Exception as e:
            return pd.DataFrame({"error": [str(e)]})
    
    def get_providers(self, city=None):
        """Get providers with optional city filter"""
        try:
            conn = self.get_connection()
            
            query = "SELECT * FROM providers"
            params = []
            
            if city:
                query += " WHERE City = ?"
                params.append(city)
            
            query += " ORDER BY Name"
            
            df = pd.read_sql_query(query, conn, params=params)
            conn.close()
            
            return df
        except Exception as e:
            return pd.DataFrame({"error": [str(e)]})
    
    def get_receivers(self, city=None):
        """Get receivers with optional city filter"""
        try:
            conn = self.get_connection()
            
            query = "SELECT * FROM receivers"
            params = []
            
            if city:
                query += " WHERE City = ?"
                params.append(city)
            
            query += " ORDER BY Name"
            
            df = pd.read_sql_query(query, conn, params=params)
            conn.close()
            
            return df
        except Exception as e:
            return pd.DataFrame({"error": [str(e)]})
    
    def get_claims(self, status=None):
        """Get claims with optional status filter"""
        try:
            conn = self.get_connection()
            
            query = "SELECT * FROM claims"
            params = []
            
            if status:
                query += " WHERE Status = ?"
                params.append(status)
            
            query += " ORDER BY Timestamp DESC"
            
            df = pd.read_sql_query(query, conn, params=params)
            conn.close()
            
            return df
        except Exception as e:
            return pd.DataFrame({"error": [str(e)]})
    
    # UPDATE Operations
    def update_food_listing(self, food_id, **kwargs):
        """Update food listing fields"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            valid_fields = ['Food_Name', 'Quantity', 'Expiry_Date', 'Provider_Type', 'Location', 'Food_Type', 'Meal_Type']
            update_fields = []
            params = []
            
            for field, value in kwargs.items():
                if field in valid_fields:
                    update_fields.append(f"{field} = ?")
                    params.append(value)
            
            if not update_fields:
                return {"success": False, "message": "No valid fields to update"}
            
            params.append(food_id)
            query = f"UPDATE food_listings SET {', '.join(update_fields)} WHERE Food_ID = ?"
            
            cursor.execute(query, params)
            rows_affected = cursor.rowcount
            
            conn.commit()
            conn.close()
            
            if rows_affected > 0:
                return {"success": True, "message": f"Food listing {food_id} updated successfully"}
            else:
                return {"success": False, "message": f"Food listing {food_id} not found"}
        except Exception as e:
            return {"success": False, "message": f"Error updating food listing: {str(e)}"}
    
    def update_claim_status(self, claim_id, new_status):
        """Update claim status"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('UPDATE claims SET Status = ? WHERE Claim_ID = ?', (new_status, claim_id))
            rows_affected = cursor.rowcount
            
            conn.commit()
            conn.close()
            
            if rows_affected > 0:
                return {"success": True, "message": f"Claim {claim_id} status updated to {new_status}"}
            else:
                return {"success": False, "message": f"Claim {claim_id} not found"}
        except Exception as e:
            return {"success": False, "message": f"Error updating claim status: {str(e)}"}
    
    def update_provider(self, provider_id, **kwargs):
        """Update provider fields"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            valid_fields = ['Name', 'Type', 'Address', 'City', 'Contact']
            update_fields = []
            params = []
            
            for field, value in kwargs.items():
                if field in valid_fields:
                    update_fields.append(f"{field} = ?")
                    params.append(value)
            
            if not update_fields:
                return {"success": False, "message": "No valid fields to update"}
            
            params.append(provider_id)
            query = f"UPDATE providers SET {', '.join(update_fields)} WHERE Provider_ID = ?"
            
            cursor.execute(query, params)
            rows_affected = cursor.rowcount
            
            conn.commit()
            conn.close()
            
            if rows_affected > 0:
                return {"success": True, "message": f"Provider {provider_id} updated successfully"}
            else:
                return {"success": False, "message": f"Provider {provider_id} not found"}
        except Exception as e:
            return {"success": False, "message": f"Error updating provider: {str(e)}"}
    
    # DELETE Operations
    def delete_food_listing(self, food_id):
        """Delete a food listing"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Check if there are any claims for this food
            cursor.execute('SELECT COUNT(*) FROM claims WHERE Food_ID = ?', (food_id,))
            claim_count = cursor.fetchone()[0]
            
            if claim_count > 0:
                return {"success": False, "message": f"Cannot delete food listing {food_id} - it has {claim_count} associated claims"}
            
            cursor.execute('DELETE FROM food_listings WHERE Food_ID = ?', (food_id,))
            rows_affected = cursor.rowcount
            
            conn.commit()
            conn.close()
            
            if rows_affected > 0:
                return {"success": True, "message": f"Food listing {food_id} deleted successfully"}
            else:
                return {"success": False, "message": f"Food listing {food_id} not found"}
        except Exception as e:
            return {"success": False, "message": f"Error deleting food listing: {str(e)}"}
    
    def delete_claim(self, claim_id):
        """Delete a claim"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('DELETE FROM claims WHERE Claim_ID = ?', (claim_id,))
            rows_affected = cursor.rowcount
            
            conn.commit()
            conn.close()
            
            if rows_affected > 0:
                return {"success": True, "message": f"Claim {claim_id} deleted successfully"}
            else:
                return {"success": False, "message": f"Claim {claim_id} not found"}
        except Exception as e:
            return {"success": False, "message": f"Error deleting claim: {str(e)}"}
    
    def delete_provider(self, provider_id):
        """Delete a provider"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Check if provider has food listings
            cursor.execute('SELECT COUNT(*) FROM food_listings WHERE Provider_ID = ?', (provider_id,))
            listing_count = cursor.fetchone()[0]
            
            if listing_count > 0:
                return {"success": False, "message": f"Cannot delete provider {provider_id} - they have {listing_count} food listings"}
            
            cursor.execute('DELETE FROM providers WHERE Provider_ID = ?', (provider_id,))
            rows_affected = cursor.rowcount
            
            conn.commit()
            conn.close()
            
            if rows_affected > 0:
                return {"success": True, "message": f"Provider {provider_id} deleted successfully"}
            else:
                return {"success": False, "message": f"Provider {provider_id} not found"}
        except Exception as e:
            return {"success": False, "message": f"Error deleting provider: {str(e)}"}
    
    # Utility Methods
    def get_cities(self):
        """Get list of all cities"""
        try:
            conn = self.get_connection()
            
            # Get cities from providers
            provider_cities = pd.read_sql_query("SELECT DISTINCT City FROM providers", conn)
            receiver_cities = pd.read_sql_query("SELECT DISTINCT City FROM receivers", conn)
            food_cities = pd.read_sql_query("SELECT DISTINCT Location as City FROM food_listings", conn)
            
            conn.close()
            
            # Combine all cities
            all_cities = pd.concat([provider_cities, receiver_cities, food_cities])
            unique_cities = all_cities['City'].dropna().unique()
            
            return sorted(unique_cities)
        except Exception as e:
            return []
    
    def get_provider_types(self):
        """Get list of provider types"""
        try:
            conn = self.get_connection()
            df = pd.read_sql_query("SELECT DISTINCT Type FROM providers ORDER BY Type", conn)
            conn.close()
            return df['Type'].tolist()
        except Exception as e:
            return []
    
    def get_food_types(self):
        """Get list of food types"""
        try:
            conn = self.get_connection()
            df = pd.read_sql_query("SELECT DISTINCT Food_Type FROM food_listings ORDER BY Food_Type", conn)
            conn.close()
            return df['Food_Type'].tolist()
        except Exception as e:
            return []
    
    def get_meal_types(self):
        """Get list of meal types"""
        try:
            conn = self.get_connection()
            df = pd.read_sql_query("SELECT DISTINCT Meal_Type FROM food_listings ORDER BY Meal_Type", conn)
            conn.close()
            return df['Meal_Type'].tolist()
        except Exception as e:
            return [] 