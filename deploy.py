#!/usr/bin/env python3
"""
Deployment script for Food Waste Management System
Automates the setup and deployment process
"""

import os
import sys
import subprocess
import sqlite3
import pandas as pd

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version}")
    return True

def install_requirements():
    """Install required packages"""
    print("📦 Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing requirements: {e}")
        return False

def check_data_files():
    """Check if required data files exist"""
    print("📁 Checking data files...")
    required_files = [
        "data/providers_data.csv",
        "data/receivers_data.csv", 
        "data/food_listings_data.csv",
        "data/claims_data.csv"
    ]
    
    missing_files = []
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
    
    if missing_files:
        print(f"❌ Missing data files: {missing_files}")
        return False
    
    print("✅ All data files found")
    return True

def create_database():
    """Create the SQLite database"""
    print("🗄️ Creating database...")
    try:
        import database_setup
        database_setup.create_database()
        
        # Verify database creation
        if os.path.exists('food_waste_management.db'):
            print("✅ Database created successfully")
            return True
        else:
            print("❌ Database file not found after creation")
            return False
    except Exception as e:
        print(f"❌ Error creating database: {e}")
        return False

def test_database_connection():
    """Test database connection and basic queries"""
    print("🔍 Testing database connection...")
    try:
        conn = sqlite3.connect('food_waste_management.db')
        cursor = conn.cursor()
        
        # Test basic queries
        tables = ['providers', 'receivers', 'food_listings', 'claims']
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"   📊 {table}: {count} records")
        
        conn.close()
        print("✅ Database connection and queries working")
        return True
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

def test_streamlit_app():
    """Test if Streamlit app can be imported"""
    print("🧪 Testing Streamlit app...")
    try:
        # Test imports
        import app
        print("✅ Streamlit app imports successfully")
        return True
    except Exception as e:
        print(f"❌ Streamlit app test failed: {e}")
        return False

def run_health_check():
    """Run comprehensive health check"""
    print("\n🏥 Running health check...")
    
    checks = [
        ("Python Version", check_python_version),
        ("Data Files", check_data_files),
        ("Requirements Installation", install_requirements),
        ("Database Creation", create_database),
        ("Database Connection", test_database_connection),
        ("Streamlit App", test_streamlit_app)
    ]
    
    results = []
    for check_name, check_func in checks:
        print(f"\n🔍 {check_name}...")
        try:
            result = check_func()
            results.append((check_name, result))
        except Exception as e:
            print(f"❌ {check_name} failed with error: {e}")
            results.append((check_name, False))
    
    # Summary
    print("\n" + "="*50)
    print("📋 DEPLOYMENT SUMMARY")
    print("="*50)
    
    passed = 0
    total = len(results)
    
    for check_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {check_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 Overall: {passed}/{total} checks passed")
    
    if passed == total:
        print("🎉 Deployment successful! You can now run:")
        print("   streamlit run app.py")
        return True
    else:
        print("⚠️  Some checks failed. Please review the errors above.")
        return False

def main():
    """Main deployment function"""
    print("🚀 Food Waste Management System - Deployment Script")
    print("="*60)
    
    success = run_health_check()
    
    if success:
        print("\n🎊 Deployment completed successfully!")
        print("\n📖 Next steps:")
        print("1. Run: streamlit run app.py")
        print("2. Open browser to: http://localhost:8501")
        print("3. Explore the dashboard and features")
    else:
        print("\n💥 Deployment failed. Please fix the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main() 