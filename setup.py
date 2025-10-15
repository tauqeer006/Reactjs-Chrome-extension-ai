#!/usr/bin/env python3
"""
Setup script for News Detection Project
This script helps install dependencies and set up the environment
"""

import subprocess
import sys
import os

def install_python_dependencies():
    """Install Python dependencies from requirements.txt"""
    print("Installing Python dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Python dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing Python dependencies: {e}")
        return False

def install_node_dependencies():
    """Install Node.js dependencies for React app"""
    print("Installing Node.js dependencies...")
    react_app_path = os.path.join("React App")
    
    if not os.path.exists(react_app_path):
        print(f"❌ React App directory not found: {react_app_path}")
        return False
    
    try:
        os.chdir(react_app_path)
        subprocess.check_call(["npm", "install"])
        print("✅ Node.js dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing Node.js dependencies: {e}")
        return False
    except FileNotFoundError:
        print("❌ npm not found. Please install Node.js and npm first.")
        return False
    finally:
        os.chdir("..")

def download_nltk_data():
    """Download required NLTK data"""
    print("Downloading NLTK data...")
    try:
        import nltk
        nltk.download('punkt', quiet=True)
        nltk.download('stopwords', quiet=True)
        nltk.download('wordnet', quiet=True)
        print("✅ NLTK data downloaded successfully!")
        return True
    except Exception as e:
        print(f"❌ Error downloading NLTK data: {e}")
        return False

def check_chrome_driver():
    """Check if Chrome driver is available"""
    print("Checking Chrome driver availability...")
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        
        driver = webdriver.Chrome(options=chrome_options)
        driver.quit()
        print("✅ Chrome driver is working correctly!")
        return True
    except Exception as e:
        print(f"⚠️  Chrome driver issue: {e}")
        print("Please install Chrome and ChromeDriver:")
        print("1. Install Google Chrome browser")
        print("2. Download ChromeDriver from: https://chromedriver.chromium.org/")
        print("3. Add ChromeDriver to your PATH or place it in the project directory")
        return False

def main():
    """Main setup function"""
    print("🚀 Setting up News Detection Project...")
    print("=" * 50)
    
    success_count = 0
    total_checks = 4
    
    # Install Python dependencies
    if install_python_dependencies():
        success_count += 1
    
    # Install Node.js dependencies
    if install_node_dependencies():
        success_count += 1
    
    # Download NLTK data
    if download_nltk_data():
        success_count += 1
    
    # Check Chrome driver
    if check_chrome_driver():
        success_count += 1
    
    print("=" * 50)
    print(f"Setup completed: {success_count}/{total_checks} checks passed")
    
    if success_count == total_checks:
        print("🎉 All dependencies installed successfully!")
        print("\nNext steps:")
        print("1. Start the Python API: python main.py")
        print("2. Build the React app: cd 'React App' && npm run build")
        print("3. Load the extension in your browser")
    else:
        print("⚠️  Some issues were encountered. Please resolve them before running the application.")

if __name__ == "__main__":
    main()

