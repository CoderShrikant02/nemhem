#!/usr/bin/env python
"""
Setup helper script for Minimax + DevStrall Flask Application
Helps with configuration and initial setup
"""

import os
import sys
from pathlib import Path

def create_env_file():
    """Create .env file from template if it doesn't exist"""
    env_file = Path('.env')
    env_example = Path('.env.example')
    
    if env_file.exists():
        print("✓ .env file already exists")
        return
    
    if not env_example.exists():
        print("✗ .env.example not found")
        return
    
    with open(env_example, 'r') as f:
        content = f.read()
    
    with open(env_file, 'w') as f:
        f.write(content)
    
    print("✓ .env file created from template")
    print("⚠️  Please update .env with your actual API keys")

def check_dependencies():
    """Check if all required packages are installed"""
    required = ['flask', 'requests', 'dotenv']
    missing = []
    
    for package in required:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"✗ Missing packages: {', '.join(missing)}")
        print(f"  Install with: pip install -r requirements.txt")
        return False
    
    print("✓ All dependencies installed")
    return True

def validate_env():
    """Check if environment variables are configured"""
    env_file = Path('.env')
    
    if not env_file.exists():
        print("✗ .env file not found")
        return False
    
    from dotenv import load_dotenv
    load_dotenv()
    
    minimax_key = os.getenv('MINIMAX_API_KEY', '')
    devstrall_key = os.getenv('DEVSTRALL_API_KEY', '')
    
    if minimax_key == 'your_minimax_api_key_here' or not minimax_key:
        print("⚠️  Minimax API key not configured")
    else:
        print("✓ Minimax API key configured")
    
    if devstrall_key == 'your_devstrall_api_key_here' or not devstrall_key:
        print("⚠️  DevStrall API key not configured")
    else:
        print("✓ DevStrall API key configured")
    
    return True

def main():
    print("=" * 60)
    print("🚀 Minimax + DevStrall Setup Helper")
    print("=" * 60)
    
    print("\n1️⃣  Checking dependencies...")
    check_dependencies()
    
    print("\n2️⃣  Creating .env file...")
    create_env_file()
    
    print("\n3️⃣  Validating configuration...")
    validate_env()
    
    print("\n" + "=" * 60)
    print("✨ Setup check complete!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Edit .env with your API keys")
    print("2. Run: python app.py")
    print("3. Open: http://localhost:5000")
    print("\nFor more help, see README.md")

if __name__ == '__main__':
    main()
