#!/usr/bin/env python3
"""
OS Scheduling Evaluator Launcher
Run this script to start the Streamlit application
"""

import subprocess
import sys
import os

def main():
    """Launch the Streamlit application"""
    
    # Check if we're in the right directory
    if not os.path.exists('src/app.py'):
        print("❌ Error: app.py not found in src/ directory")
        print("Please run this script from the project root directory")
        sys.exit(1)
    
    # Change to src directory
    os.chdir('src')
    
    print("🚀 Starting OS Scheduling Evaluator...")
    print("📱 The application will open in your browser")
    print("🔗 URL: http://localhost:8501")
    print("⏹️  Press Ctrl+C to stop the application")
    print("-" * 50)
    
    try:
        # Run streamlit
        subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"], check=True)
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error running application: {e}")
        sys.exit(1)
    except FileNotFoundError:
        print("❌ Error: streamlit not found")
        print("Please install dependencies: pip install -r requirements.txt")
        sys.exit(1)

if __name__ == "__main__":
    main() 