📌 Overview

This project is a real-time emotion detection system that uses deep learning and computer vision techniques to classify human emotions from live video streams. The application is deployed as a web app using Flask, enabling real-time predictions and emotion logging.

🚀 Features
🎥 Real-time emotion detection from live video streams
🧠 Deep learning model using CNN for emotion classification
👤 Face detection and preprocessing using OpenCV
🌐 Web-based interface built with Flask
🗂️ Emotion prediction logging using SQLite database
💬 Real-time monitoring support for applications like cyberbullying detection
🧠 Model & Implementation

Built using Convolutional Neural Networks (CNN)
Implemented emotion prediction using TensorFlow/Keras
Used OpenCV for face detection and image preprocessing
Integrated backend with Flask for real-time inference
Stored prediction logs in SQLite database
🛠️ Tech Stack
Programming Language: Python
Framework: Flask
Deep Learning: TensorFlow, Keras
Computer Vision: OpenCV
Database: SQLite

# Clone the repository
git clone https://github.com/your-username/emotion-detection.git

# Navigate to project folder
cd emotion-detection

# Create virtual environment
python -m venv venv

# Activate environment
# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py

📊 How It Works
Capture video stream from webcam
Detect faces using OpenCV
Preprocess the detected face
Pass it to CNN model for emotion prediction
Display emotion in real-time and store logs in database

🔮 Applications
Social media monitoring (cyberbullying detection)
Human-computer interaction
Mental health analysis
Smart surveillance systems
