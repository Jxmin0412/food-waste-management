import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sqlite3
import os
from datetime import datetime, timedelta

# Import our modules
from sql_queries import FoodWasteQueries
from crud_operations import CRUDOperations

# Page configuration
st.set_page_config(
    page_title="Food Waste Management System",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .success-message {
        background-color: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #c3e6cb;
    }
    .error-message {
        background-color: #f8d7da;
        color: #721c24;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #f5c6cb;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'database_created' not in st.session_state:
    st.session_state.database_created = False

# Main application
def main():
    st.markdown('<h1 class="main-header">🍽️ Food Waste Management System</h1>', unsafe_allow_html=True)
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox(
        "Choose a page:",
        ["🏠 Dashboard", "📊 SQL Analysis", "🔍 Food Listings", "👥 Providers", "📋 Claims", "➕ Add Records", "✏️ Edit Records", "🗑️ Delete Records"]
    )
    
    # Check if database exists, if not create it
    if not os.path.exists('food_waste_management.db'):
        st.warning("Database not found. Creating database from CSV files...")
        try:
            import database_setup
            database_setup.create_database()
            st.session_state.database_created = True
            st.success("Database created successfully!")
        except Exception as e:
            st.error(f"Error creating database: {str(e)}")
            return
    else:
        st.session_state.database_created = True
    
    if not st.session_state.database_created:
        st.error("Database not available. Please check the setup.")
        return
    
    # Initialize classes
    queries = FoodWasteQueries()
    crud = CRUDOperations()
    
    # Page routing
    if page == "🏠 Dashboard":
        show_dashboard(queries, crud)
    elif page == "📊 SQL Analysis":
        show_sql_analysis(queries)
    elif page == "🔍 Food Listings":
        show_food_listings(crud)
    elif page == "👥 Providers":
        show_providers(crud)
    elif page == "📋 Claims":
        show_claims(crud)
    elif page == "➕ Add Records":
        show_add_records(crud)
    elif page == "✏️ Edit Records":
        show_edit_records(crud)
    elif page == "🗑️ Delete Records":
        show_delete_records(crud)

def show_dashboard(queries, crud):
    """Show main dashboard with key metrics and visualizations"""
    st.header("📊 Dashboard Overview")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    try:
        # Total food available
        total_food = queries.query_5_total_food_available()
        with col1:
            st.metric("Total Food Available", f"{total_food['Total_Food_Available'].iloc[0]:,}")
        
        # Total providers
        providers_count = len(crud.get_providers())
        with col2:
            st.metric("Total Providers", f"{providers_count:,}")
        
        # Total receivers
        receivers_count = len(crud.get_receivers())
        with col3:
            st.metric("Total Receivers", f"{receivers_count:,}")
        
        # Total claims
        claims_count = len(crud.get_claims())
        with col4:
            st.metric("Total Claims", f"{claims_count:,}")
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🍽️ Food Distribution by Provider Type")
            provider_data = queries.query_2_provider_type_contributions()
            fig = px.bar(
                provider_data, 
                x='Provider_Type', 
                y='Total_Quantity',
                title="Food Contributions by Provider Type",
                color='Provider_Type'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("📈 Claim Status Distribution")
            claim_status = queries.query_10_claim_status_percentage()
            fig = px.pie(
                claim_status, 
                values='Count', 
                names='Status',
                title="Food Claim Status Distribution"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Food waste trends
        st.subheader("🚨 Food Waste Analysis by Category")
        waste_trends = queries.query_14_food_waste_trends_by_category()
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.bar(
                waste_trends,
                x='Food_Type',
                y='Claim_Rate',
                color='Meal_Type',
                title="Claim Rate by Food Type and Meal Type"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.scatter(
                waste_trends,
                x='Total_Quantity',
                y='Claim_Rate',
                size='Total_Items',
                color='Food_Type',
                title="Quantity vs Claim Rate Analysis"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Recent activity
        st.subheader("🕒 Recent Food Listings")
        recent_listings = crud.get_food_listings()
        if not recent_listings.empty and 'error' not in recent_listings.columns:
            st.dataframe(recent_listings.head(10), use_container_width=True)
        
    except Exception as e:
        st.error(f"Error loading dashboard: {str(e)}")

def show_sql_analysis(queries):
    """Show all SQL query results"""
    st.header("📊 SQL Analysis Results")
    
    # Query selection
    query_names = [
        "Providers & Receivers by City",
        "Provider Type Contributions",
        "Provider Contact Information",
        "Top Receivers by Claims",
        "Total Food Available",
        "Cities with Most Listings",
        "Common Food Types",
        "Food Claims by Item",
        "Top Providers by Claims",
        "Claim Status Distribution",
        "Average Quantity per Receiver",
        "Meal Type Claims Analysis",
        "Total Donations by Provider",
        "Food Waste Trends by Category",
        "Location-based Distribution Analysis"
    ]
    
    selected_query = st.selectbox("Select a query to view results:", query_names)
    
    if st.button("Execute Selected Query"):
        with st.spinner("Executing query..."):
            try:
                # Execute the selected query
                query_methods = {
                    "Providers & Receivers by City": queries.query_1_providers_receivers_by_city,
                    "Provider Type Contributions": queries.query_2_provider_type_contributions,
                    "Provider Contact Information": queries.query_3_provider_contact_by_city,
                    "Top Receivers by Claims": queries.query_4_top_receivers_by_claims,
                    "Total Food Available": queries.query_5_total_food_available,
                    "Cities with Most Listings": queries.query_6_city_with_most_listings,
                    "Common Food Types": queries.query_7_common_food_types,
                    "Food Claims by Item": queries.query_8_food_claims_by_item,
                    "Top Providers by Claims": queries.query_9_top_provider_by_claims,
                    "Claim Status Distribution": queries.query_10_claim_status_percentage,
                    "Average Quantity per Receiver": queries.query_11_avg_quantity_per_receiver,
                    "Meal Type Claims Analysis": queries.query_12_meal_type_claims,
                    "Total Donations by Provider": queries.query_13_total_donations_by_provider,
                    "Food Waste Trends by Category": queries.query_14_food_waste_trends_by_category,
                    "Location-based Distribution Analysis": queries.query_15_location_based_distribution_analysis
                }
                
                result = query_methods[selected_query]()
                
                if isinstance(result, pd.DataFrame) and not result.empty:
                    st.subheader(f"Results: {selected_query}")
                    st.dataframe(result, use_container_width=True)
                    
                    # Show summary statistics
                    st.subheader("Summary Statistics")
                    st.write(f"Total rows: {len(result)}")
                    st.write(f"Columns: {', '.join(result.columns)}")
                    
                    # Show first few rows as sample
                    if len(result) > 10:
                        st.subheader("Sample Data (First 10 rows)")
                        st.dataframe(result.head(10), use_container_width=True)
                else:
                    st.warning("No results found for this query.")
                    
            except Exception as e:
                st.error(f"Error executing query: {str(e)}")
    
    # Execute all queries option
    if st.button("Execute All Queries"):
        with st.spinner("Executing all queries..."):
            try:
                all_results = queries.get_all_queries_results()
                
                st.subheader("All Query Results")
                for query_name, result in all_results.items():
                    with st.expander(f"📋 {query_name}"):
                        if isinstance(result, pd.DataFrame) and not result.empty:
                            st.dataframe(result, use_container_width=True)
                        else:
                            st.write(result)
                            
            except Exception as e:
                st.error(f"Error executing all queries: {str(e)}")

def show_food_listings(crud):
    """Show food listings with filtering options"""
    st.header("🔍 Food Listings")
    
    # Filters
    col1, col2, col3, col4 = st.columns(4)
    
    cities = crud.get_cities()
    provider_types = crud.get_provider_types()
    food_types = crud.get_food_types()
    meal_types = crud.get_meal_types()
    
    with col1:
        selected_city = st.selectbox("Filter by City", ["All"] + cities)
    with col2:
        selected_provider_type = st.selectbox("Filter by Provider Type", ["All"] + provider_types)
    with col3:
        selected_food_type = st.selectbox("Filter by Food Type", ["All"] + food_types)
    with col4:
        selected_meal_type = st.selectbox("Filter by Meal Type", ["All"] + meal_types)
    
    # Apply filters
    filters = {}
    if selected_city != "All":
        filters['city'] = selected_city
    if selected_provider_type != "All":
        filters['provider_type'] = selected_provider_type
    if selected_food_type != "All":
        filters['food_type'] = selected_food_type
    if selected_meal_type != "All":
        filters['meal_type'] = selected_meal_type
    
    # Get filtered results
    if st.button("Apply Filters") or len(filters) == 0:
        with st.spinner("Loading food listings..."):
            try:
                listings = crud.get_food_listings(filters)
                
                if not listings.empty and 'error' not in listings.columns:
                    st.subheader(f"Food Listings ({len(listings)} items)")
                    st.dataframe(listings, use_container_width=True)
                    
                    # Summary statistics
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total Items", len(listings))
                    with col2:
                        st.metric("Total Quantity", listings['Quantity'].sum())
                    with col3:
                        st.metric("Average Quantity", round(listings['Quantity'].mean(), 2))
                    
                    # Visualizations
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.subheader("Food Distribution by Type")
                        food_dist = listings['Food_Name'].value_counts()
                        fig = px.pie(values=food_dist.values, names=food_dist.index, title="Food Distribution")
                        st.plotly_chart(fig, use_container_width=True)
                    
                    with col2:
                        st.subheader("Quantity by Meal Type")
                        meal_dist = listings.groupby('Meal_Type')['Quantity'].sum()
                        fig = px.bar(x=meal_dist.index, y=meal_dist.values, title="Quantity by Meal Type")
                        st.plotly_chart(fig, use_container_width=True)
                        
                else:
                    st.warning("No food listings found with the selected filters.")
                    
            except Exception as e:
                st.error(f"Error loading food listings: {str(e)}")

def show_providers(crud):
    """Show providers information"""
    st.header("👥 Food Providers")
    
    # City filter
    cities = crud.get_cities()
    selected_city = st.selectbox("Filter by City", ["All"] + cities)
    
    if st.button("Load Providers") or selected_city != "All":
        with st.spinner("Loading providers..."):
            try:
                city_filter = selected_city if selected_city != "All" else None
                providers = crud.get_providers(city_filter)
                
                if not providers.empty and 'error' not in providers.columns:
                    st.subheader(f"Providers ({len(providers)} found)")
                    st.dataframe(providers, use_container_width=True)
                    
                    # Summary statistics
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total Providers", len(providers))
                    with col2:
                        st.metric("Cities Covered", providers['City'].nunique())
                    with col3:
                        st.metric("Provider Types", providers['Type'].nunique())
                    
                    # Visualizations
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.subheader("Providers by Type")
                        type_dist = providers['Type'].value_counts()
                        fig = px.pie(values=type_dist.values, names=type_dist.index, title="Provider Distribution by Type")
                        st.plotly_chart(fig, use_container_width=True)
                    
                    with col2:
                        st.subheader("Providers by City")
                        city_dist = providers['City'].value_counts().head(15)
                        fig = px.bar(x=city_dist.index, y=city_dist.values, title="Top 15 Cities by Provider Count")
                        fig.update_xaxis(tickangle=45)
                        st.plotly_chart(fig, use_container_width=True)
                        
                else:
                    st.warning("No providers found.")
                    
            except Exception as e:
                st.error(f"Error loading providers: {str(e)}")

def show_claims(crud):
    """Show claims information"""
    st.header("📋 Food Claims")
    
    # Status filter
    status_options = ["All", "Pending", "Completed", "Cancelled"]
    selected_status = st.selectbox("Filter by Status", status_options)
    
    if st.button("Load Claims") or selected_status != "All":
        with st.spinner("Loading claims..."):
            try:
                status_filter = selected_status if selected_status != "All" else None
                claims = crud.get_claims(status_filter)
                
                if not claims.empty and 'error' not in claims.columns:
                    st.subheader(f"Claims ({len(claims)} found)")
                    st.dataframe(claims, use_container_width=True)
                    
                    # Summary statistics
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total Claims", len(claims))
                    with col2:
                        if 'Status' in claims.columns:
                            pending_count = len(claims[claims['Status'] == 'Pending'])
                            st.metric("Pending Claims", pending_count)
                    with col3:
                        if 'Status' in claims.columns:
                            completed_count = len(claims[claims['Status'] == 'Completed'])
                            st.metric("Completed Claims", completed_count)
                    
                    # Status distribution chart
                    if 'Status' in claims.columns:
                        st.subheader("Claim Status Distribution")
                        status_dist = claims['Status'].value_counts()
                        fig = px.pie(values=status_dist.values, names=status_dist.index, title="Claim Status Distribution")
                        st.plotly_chart(fig, use_container_width=True)
                        
                else:
                    st.warning("No claims found.")
                    
            except Exception as e:
                st.error(f"Error loading claims: {str(e)}")

def show_add_records(crud):
    """Show forms to add new records"""
    st.header("➕ Add New Records")
    
    # Tab selection
    tab1, tab2, tab3, tab4 = st.tabs(["Food Listing", "Provider", "Receiver", "Claim"])
    
    with tab1:
        st.subheader("Add New Food Listing")
        
        with st.form("add_food_listing"):
            food_name = st.text_input("Food Name")
            quantity = st.number_input("Quantity", min_value=1, value=1)
            expiry_date = st.date_input("Expiry Date", min_value=datetime.now().date())
            provider_id = st.number_input("Provider ID", min_value=1, value=1)
            provider_type = st.selectbox("Provider Type", crud.get_provider_types())
            location = st.selectbox("Location", crud.get_cities())
            food_type = st.selectbox("Food Type", crud.get_food_types())
            meal_type = st.selectbox("Meal Type", crud.get_meal_types())
            
            if st.form_submit_button("Add Food Listing"):
                if food_name and location and food_type and meal_type:
                    result = crud.add_food_listing(
                        food_name, quantity, expiry_date.strftime("%m/%d/%Y"), 
                        provider_id, provider_type, location, food_type, meal_type
                    )
                    
                    if result['success']:
                        st.success(result['message'])
                    else:
                        st.error(result['message'])
                else:
                    st.error("Please fill in all required fields.")
    
    with tab2:
        st.subheader("Add New Provider")
        
        with st.form("add_provider"):
            name = st.text_input("Provider Name")
            provider_type = st.selectbox("Provider Type", ["Restaurant", "Supermarket", "Grocery Store", "Catering Service"])
            address = st.text_area("Address")
            city = st.text_input("City")
            contact = st.text_input("Contact Information")
            
            if st.form_submit_button("Add Provider"):
                if name and provider_type and city and contact:
                    result = crud.add_provider(name, provider_type, address, city, contact)
                    
                    if result['success']:
                        st.success(result['message'])
                    else:
                        st.error(result['message'])
                else:
                    st.error("Please fill in all required fields.")
    
    with tab3:
        st.subheader("Add New Receiver")
        
        with st.form("add_receiver"):
            name = st.text_input("Receiver Name")
            receiver_type = st.selectbox("Receiver Type", ["Individual", "Shelter", "NGO", "Charity"])
            city = st.text_input("City")
            contact = st.text_input("Contact Information")
            
            if st.form_submit_button("Add Receiver"):
                if name and receiver_type and city and contact:
                    result = crud.add_receiver(name, receiver_type, city, contact)
                    
                    if result['success']:
                        st.success(result['message'])
                    else:
                        st.error(result['message'])
                else:
                    st.error("Please fill in all required fields.")
    
    with tab4:
        st.subheader("Add New Claim")
        
        with st.form("add_claim"):
            food_id = st.number_input("Food ID", min_value=1, value=1)
            receiver_id = st.number_input("Receiver ID", min_value=1, value=1)
            status = st.selectbox("Status", ["Pending", "Completed", "Cancelled"])
            
            if st.form_submit_button("Add Claim"):
                if food_id and receiver_id:
                    result = crud.add_claim(food_id, receiver_id, status)
                    
                    if result['success']:
                        st.success(result['message'])
                    else:
                        st.error(result['message'])
                else:
                    st.error("Please fill in all required fields.")

def show_edit_records(crud):
    """Show forms to edit existing records"""
    st.header("✏️ Edit Records")
    
    # Tab selection
    tab1, tab2, tab3 = st.tabs(["Food Listing", "Provider", "Claim Status"])
    
    with tab1:
        st.subheader("Edit Food Listing")
        
        food_id = st.number_input("Food ID to Edit", min_value=1, value=1)
        
        if st.button("Load Food Listing"):
            try:
                conn = crud.get_connection()
                food_data = pd.read_sql_query(f"SELECT * FROM food_listings WHERE Food_ID = {food_id}", conn)
                conn.close()
                
                if not food_data.empty:
                    st.write("Current Data:")
                    st.dataframe(food_data)
                    
                    with st.form("edit_food_listing"):
                        new_quantity = st.number_input("New Quantity", min_value=1, value=int(food_data['Quantity'].iloc[0]))
                        new_expiry = st.date_input("New Expiry Date", value=datetime.strptime(food_data['Expiry_Date'].iloc[0], "%m/%d/%Y").date())
                        new_location = st.selectbox("New Location", crud.get_cities(), index=crud.get_cities().index(food_data['Location'].iloc[0]) if food_data['Location'].iloc[0] in crud.get_cities() else 0)
                        
                        if st.form_submit_button("Update Food Listing"):
                            result = crud.update_food_listing(
                                food_id, 
                                Quantity=new_quantity,
                                Expiry_Date=new_expiry.strftime("%m/%d/%Y"),
                                Location=new_location
                            )
                            
                            if result['success']:
                                st.success(result['message'])
                            else:
                                st.error(result['message'])
                else:
                    st.warning(f"No food listing found with ID {food_id}")
            except Exception as e:
                st.error(f"Error loading food listing: {str(e)}")
    
    with tab2:
        st.subheader("Edit Provider")
        
        provider_id = st.number_input("Provider ID to Edit", min_value=1, value=1)
        
        if st.button("Load Provider"):
            try:
                conn = crud.get_connection()
                provider_data = pd.read_sql_query(f"SELECT * FROM providers WHERE Provider_ID = {provider_id}", conn)
                conn.close()
                
                if not provider_data.empty:
                    st.write("Current Data:")
                    st.dataframe(provider_data)
                    
                    with st.form("edit_provider"):
                        new_name = st.text_input("New Name", value=provider_data['Name'].iloc[0])
                        new_contact = st.text_input("New Contact", value=provider_data['Contact'].iloc[0])
                        
                        if st.form_submit_button("Update Provider"):
                            result = crud.update_provider(
                                provider_id,
                                Name=new_name,
                                Contact=new_contact
                            )
                            
                            if result['success']:
                                st.success(result['message'])
                            else:
                                st.error(result['message'])
                else:
                    st.warning(f"No provider found with ID {provider_id}")
            except Exception as e:
                st.error(f"Error loading provider: {str(e)}")
    
    with tab3:
        st.subheader("Update Claim Status")
        
        claim_id = st.number_input("Claim ID to Update", min_value=1, value=1)
        new_status = st.selectbox("New Status", ["Pending", "Completed", "Cancelled"])
        
        if st.button("Update Claim Status"):
            result = crud.update_claim_status(claim_id, new_status)
            
            if result['success']:
                st.success(result['message'])
            else:
                st.error(result['message'])

def show_delete_records(crud):
    """Show forms to delete records"""
    st.header("🗑️ Delete Records")
    
    # Tab selection
    tab1, tab2, tab3 = st.tabs(["Food Listing", "Provider", "Claim"])
    
    with tab1:
        st.subheader("Delete Food Listing")
        
        food_id = st.number_input("Food ID to Delete", min_value=1, value=1)
        
        if st.button("Delete Food Listing"):
            result = crud.delete_food_listing(food_id)
            
            if result['success']:
                st.success(result['message'])
            else:
                st.error(result['message'])
    
    with tab2:
        st.subheader("Delete Provider")
        
        provider_id = st.number_input("Provider ID to Delete", min_value=1, value=1)
        
        if st.button("Delete Provider"):
            result = crud.delete_provider(provider_id)
            
            if result['success']:
                st.success(result['message'])
            else:
                st.error(result['message'])
    
    with tab3:
        st.subheader("Delete Claim")
        
        claim_id = st.number_input("Claim ID to Delete", min_value=1, value=1)
        
        if st.button("Delete Claim"):
            result = crud.delete_claim(claim_id)
            
            if result['success']:
                st.success(result['message'])
            else:
                st.error(result['message'])

if __name__ == "__main__":
    main() 