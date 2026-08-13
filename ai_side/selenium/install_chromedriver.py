#!/usr/bin/env python3
"""
ChromeDriver Installation Script for Windows
This script helps download and setup ChromeDriver automatically
"""

import os
import sys
import requests
import zipfile
import json
from pathlib import Path

def get_chrome_version():
    """Get installed Chrome version on Windows"""
    try:
        import winreg
        
        # Chrome registry paths
        chrome_paths = [
            r"SOFTWARE\Google\Chrome\BLBeacon",
            r"SOFTWARE\WOW6432Node\Google\Chrome\BLBeacon",
            r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe"
        ]
        
        for path in chrome_paths:
            try:
                key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path)
                version, _ = winreg.QueryValueEx(key, "version")
                winreg.CloseKey(key)
                return version
            except:
                continue
                
        return None
    except ImportError:
        print("❌ winreg module not available. Please install Chrome manually.")
        return None

def get_chromedriver_version():
    """Get the latest ChromeDriver version for the installed Chrome"""
    chrome_version = get_chrome_version()
    
    if not chrome_version:
        print("❌ Could not detect Chrome version. Please install Chrome first.")
        return None
    
    print(f"✅ Detected Chrome version: {chrome_version}")
    
    # Get major version number
    major_version = chrome_version.split('.')[0]
    
    try:
        # Get available ChromeDriver versions
        response = requests.get(f"https://chromedriver.storage.googleapis.com/LATEST_RELEASE_{major_version}")
        
        if response.status_code == 200:
            chromedriver_version = response.text.strip()
            print(f"✅ Found ChromeDriver version: {chromedriver_version}")
            return chromedriver_version
        else:
            print(f"❌ Could not find ChromeDriver for Chrome {major_version}")
            return None
            
    except Exception as e:
        print(f"❌ Error getting ChromeDriver version: {e}")
        return None

def download_chromedriver(version):
    """Download ChromeDriver for Windows"""
    if not version:
        return False
    
    try:
        # Determine system architecture
        if sys.maxsize > 2**32:
            arch = "win32"  # 64-bit
        else:
            arch = "win32"  # 32-bit
        
        url = f"https://chromedriver.storage.googleapis.com/{version}/chromedriver_{arch}.zip"
        print(f"📥 Downloading ChromeDriver from: {url}")
        
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        # Save to temporary file
        zip_path = "chromedriver.zip"
        with open(zip_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print("✅ ChromeDriver downloaded successfully!")
        
        # Extract ChromeDriver
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(".")
        
        # Clean up
        os.remove(zip_path)
        
        # Make sure chromedriver.exe is in the current directory
        chromedriver_path = Path("chromedriver.exe")
        if chromedriver_path.exists():
            print("✅ ChromeDriver extracted successfully!")
            print(f"📍 ChromeDriver location: {chromedriver_path.absolute()}")
            return True
        else:
            print("❌ ChromeDriver extraction failed")
            return False
            
    except Exception as e:
        print(f"❌ Error downloading ChromeDriver: {e}")
        return False

def test_chromedriver():
    """Test if ChromeDriver is working"""
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        
        # Try current directory first
        try:
            driver = webdriver.Chrome(options=chrome_options)
            driver.quit()
            print("✅ ChromeDriver is working correctly!")
            return True
        except:
            pass
        
        # Try PATH
        try:
            driver = webdriver.Chrome(options=chrome_options)
            driver.quit()
            print("✅ ChromeDriver found in PATH and working correctly!")
            return True
        except:
            pass
        
        print("❌ ChromeDriver test failed")
        return False
        
    except ImportError:
        print("❌ Selenium not installed. Please run: pip install selenium")
        return False
    except Exception as e:
        print(f"❌ ChromeDriver test error: {e}")
        return False

def main():
    """Main installation function"""
    print("🚀 ChromeDriver Installation Script")
    print("=" * 40)
    
    # Check if ChromeDriver is already working
    if test_chromedriver():
        print("✅ ChromeDriver is already installed and working!")
        return
    
    # Get ChromeDriver version
    version = get_chromedriver_version()
    if not version:
        print("❌ Cannot proceed without ChromeDriver version")
        return
    
    # Download ChromeDriver
    if download_chromedriver(version):
        # Test installation
        if test_chromedriver():
            print("🎉 ChromeDriver installation successful!")
        else:
            print("⚠️  ChromeDriver installed but not working. Check your Chrome installation.")
    else:
        print("❌ ChromeDriver installation failed")
    
    print("\nManual installation option:")
    print("1. Go to https://chromedriver.chromium.org/")
    print("2. Download ChromeDriver matching your Chrome version")
    print("3. Extract chromedriver.exe to this project directory")

if __name__ == "__main__":
    main()

