#!/usr/bin/env python3

import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.app import create_app

if __name__ == "__main__":
    app = create_app()
    print("Starting Emotion Recognition Server...")
    print("URL: http://127.0.0.1:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)