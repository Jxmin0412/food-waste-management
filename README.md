# 🍽️ Food Waste Management System

A comprehensive end-to-end application for managing food donations, tracking food waste, and optimizing food distribution using SQL analysis and Streamlit interface.

## 🚀 Features

### 📊 **Data Analysis & SQL Queries**
- **15+ Comprehensive SQL Queries** for food waste analysis
- Food provider and receiver analysis by city
- Provider type contribution analysis
- Food claims and distribution efficiency metrics
- Location-based food waste trends
- Meal type and food category analysis

### 🔍 **Advanced Filtering & Search**
- Filter food donations by city, provider type, food type, and meal type
- Real-time search and filtering capabilities
- Geographic location-based filtering
- Provider and receiver contact information lookup

### 💾 **Complete CRUD Operations**
- **Create**: Add new food listings, providers, receivers, and claims
- **Read**: View and search all data with advanced filtering
- **Update**: Modify existing records and claim statuses
- **Delete**: Remove records with integrity checks

### 📈 **Interactive Dashboard**
- Real-time metrics and KPIs
- Interactive charts and visualizations
- Food waste trend analysis
- Distribution efficiency monitoring

### 🎯 **Key Questions Answered**
1. How many food providers and receivers are there in each city?
2. Which type of food provider contributes the most food?
3. What is the contact information of food providers in a specific city?
4. Which receivers have claimed the most food?
5. What is the total quantity of food available from all providers?
6. Which city has the highest number of food listings?
7. What are the most commonly available food types?
8. How many food claims have been made for each food item?
9. Which provider has had the highest number of successful food claims?
10. What percentage of food claims are completed vs. pending vs. cancelled?
11. What is the average quantity of food claimed per receiver?
12. Which meal type is claimed the most?
13. What is the total quantity of food donated by each provider?
14. Food wastage trends based on categories and expiry dates
15. Location-based analysis for food distribution optimization

## 🛠️ Technology Stack

- **Backend**: SQLite Database
- **Frontend**: Streamlit (Python)
- **Data Analysis**: Pandas, SQL
- **Visualization**: Plotly, Matplotlib
- **Data Processing**: Python 3.8+

## 📁 Project Structure

```
food waste management system/
├── data/                          # CSV data files
│   ├── providers_data.csv         # Food provider information
│   ├── receivers_data.csv         # Food receiver information
│   ├── food_listings_data.csv     # Available food items
│   └── claims_data.csv           # Food claim records
├── app.py                        # Main Streamlit application
├── database_setup.py             # Database creation script
├── sql_queries.py                # SQL analysis queries
├── crud_operations.py            # CRUD operations module
├── requirements.txt               # Python dependencies
├── README.md                     # Project documentation
└── food_waste_management.db      # SQLite database (created automatically)
```

## 🚀 Getting Started

Follow these instructions to set up and run the project on your local machine.

### Prerequisites

- Python 3.8 or higher
- `pip` for package installation

### Installation

1.  **Clone the repository:**
    *(Note: If you have downloaded the project as a ZIP file, you can skip this step and navigate to the project directory.)*
    ```bash
    git clone https://github.com/your-username/food-waste-management-system.git
    cd food-waste-management-system
    ```

2.  **Create and activate a virtual environment:**
    A virtual environment is recommended to keep project dependencies isolated.

    -   **On Windows:**
        ```bash
        python -m venv venv
        .\venv\Scripts\activate
        ```
    -   **On macOS and Linux:**
        ```bash
        python3 -m venv venv
        source venv/bin/activate
        ```

3.  **Install the required packages:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Set up the database:**
    Run the following script to create the `food_waste_management.db` file and populate it with the initial data from the `data/` directory.
    ```bash
    python database_setup.py
    ```

### Running the Application

1.  **Start the Streamlit application:**
    ```bash
    streamlit run app.py
    ```

2.  **Access the application:**
    Open your web browser and go to the local URL provided by Streamlit (usually `http://localhost:8501`).

## 📊 Database Schema

### **Providers Table**
- `Provider_ID` (Primary Key)
- `Name` - Provider business name
- `Type` - Restaurant, Supermarket, Grocery Store, Catering Service
- `Address` - Full address
- `City` - City location
- `Contact` - Contact information

### **Receivers Table**
- `Receiver_ID` (Primary Key)
- `Name` - Receiver name
- `Type` - Individual, Shelter, NGO, Charity
- `City` - City location
- `Contact` - Contact information

### **Food Listings Table**
- `Food_ID` (Primary Key)
- `Food_Name` - Name of food item
- `Quantity` - Available quantity
- `Expiry_Date` - Expiration date
- `Provider_ID` (Foreign Key)
- `Provider_Type` - Type of provider
- `Location` - City location
- `Food_Type` - Vegetarian, Non-Vegetarian, Vegan
- `Meal_Type` - Breakfast, Lunch, Dinner, Snacks

### **Claims Table**
- `Claim_ID` (Primary Key)
- `Food_ID` (Foreign Key)
- `Receiver_ID` (Foreign Key)
- `Status` - Pending, Completed, Cancelled
- `Timestamp` - Claim timestamp

## 🎯 Application Features

### **🏠 Dashboard**
- Key performance indicators
- Food distribution charts
- Waste trend analysis
- Recent activity overview

### **📊 SQL Analysis**
- Execute individual queries
- View all query results
- Interactive data exploration
- Export capabilities

### **🔍 Food Listings**
- Advanced filtering options
- Real-time search
- Quantity analysis
- Geographic distribution

### **👥 Providers & Receivers**
- Contact information lookup
- Geographic filtering
- Type-based analysis
- Performance metrics

### **📋 Claims Management**
- Status tracking
- Claim processing
- Efficiency metrics
- Historical analysis

### **➕ Add Records**
- New food listings
- Provider registration
- Receiver registration
- Claim creation

### **✏️ Edit Records**
- Update food information
- Modify provider details
- Change claim statuses
- Data validation

### **🗑️ Delete Records**
- Safe deletion with integrity checks
- Dependency validation
- Audit trail

## 📈 Key Analytics

### **Food Waste Analysis**
- Claim rate by food type
- Geographic distribution efficiency
- Provider performance metrics
- Receiver demand patterns

### **Distribution Optimization**
- Location-based analysis
- Provider-receiver matching
- Route optimization insights
- Capacity planning

### **Trend Analysis**
- Seasonal patterns
- Food type preferences
- Provider contribution trends
- Claim success rates

## 🔧 Customization

### **Adding New Queries**
1. Add new method in `sql_queries.py`
2. Update the query list in `app.py`
3. Add visualization if needed

### **Modifying Data Structure**
1. Update database schema in `database_setup.py`
2. Modify CRUD operations accordingly
3. Update Streamlit forms

### **Adding New Features**
1. Create new page function in `app.py`
2. Add navigation item
3. Implement functionality

## 🚀 Deployment

### **Cloud Deployment**
1. **Streamlit Cloud**: Upload to GitHub and connect
2. **Heroku**: Use Procfile and requirements.txt
3. **AWS/GCP**: Containerize with Docker

### **Production Considerations**
- Use PostgreSQL for production
- Implement user authentication
- Add data validation
- Set up monitoring and logging

## 📊 Sample Queries

### **Provider Analysis**
```sql
SELECT 
    p.Type,
    COUNT(*) as Provider_Count,
    SUM(fl.Quantity) as Total_Food_Contributed
FROM providers p
JOIN food_listings fl ON p.Provider_ID = fl.Provider_ID
GROUP BY p.Type
ORDER BY Total_Food_Contributed DESC;
```

### **Geographic Distribution**
```sql
SELECT 
    fl.Location,
    COUNT(DISTINCT fl.Provider_ID) as Providers,
    COUNT(DISTINCT r.Receiver_ID) as Receivers,
    SUM(fl.Quantity) as Total_Food
FROM food_listings fl
LEFT JOIN receivers r ON fl.Location = r.City
GROUP BY fl.Location
ORDER BY Total_Food DESC;
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the documentation
- Review the code examples

## 🔮 Future Enhancements

- **Machine Learning**: Predictive analytics for food demand
- **Mobile App**: React Native or Flutter mobile application
- **API Integration**: RESTful API for third-party integrations
- **Real-time Updates**: WebSocket for live data updates
- **Advanced Analytics**: Business intelligence dashboard
- **Multi-language Support**: Internationalization
- **Blockchain**: Transparent donation tracking
- **IoT Integration**: Smart inventory management

---

**Built with ❤️ for reducing food waste and improving food distribution efficiency**