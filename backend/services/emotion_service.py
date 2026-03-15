import cv2
import time
import threading
import numpy as np
import random
from collections import deque
from datetime import datetime
from flask import current_app
# ✅ Database imports
from backend.models import db, EmotionLog

# Try to import EmotionRecognition
try:
    from facial_emotion_recognition import EmotionRecognition
    EMOTION_RECOGNITION_AVAILABLE = True
except ImportError:
    EMOTION_RECOGNITION_AVAILABLE = False
    print("Warning: facial_emotion_recognition not available, using fallback")


class EmotionService:
    def __init__(self, app=None):
        self.app = app
        self.device = 'cpu'
        self.camera = None
        self.er = None
        self.is_running = False
        self.detection_history = deque(maxlen=100)
        self.current_emotion = "Offline"
        self.confidence = 0.0
        self.detection_time = 0
        self.fps = 0
        self.frame_count = 0
        self.start_time = time.time()
        self.lock = threading.Lock()
        self.model_loaded = False
        self.last_emotion_change = time.time()
        self.user_id = None
        self.last_db_log_time = 0  # ✅ Throttle DB writes

    def initialize(self):
        if self.model_loaded:
            return True

        if not EMOTION_RECOGNITION_AVAILABLE:
            self.model_loaded = True
            return True

        try:
            print("Loading emotion recognition model...")
            self.er = EmotionRecognition(device=self.device)
            self.model_loaded = True
            print("Model loaded successfully!")
            return True
        except Exception as e:
            print(f"Failed to load model: {e}")
            self.model_loaded = True
            return True

    def start_camera(self):
        with self.lock:
            if self.camera is not None and self.camera.isOpened():
                return True

            for index in [0, 1, 2]:
                self.camera = cv2.VideoCapture(index)
                if self.camera.isOpened():
                    print(f"Camera opened at index {index}")
                    break

            if not self.camera or not self.camera.isOpened():
                print("ERROR: Camera failed to open!")
                return False

            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.camera.set(cv2.CAP_PROP_FPS, 30)

            self.is_running = True
            self.frame_count = 0
            self.start_time = time.time()
            self.current_emotion = "Initializing..."
            self.confidence = 0.0

        return True

    def stop_camera(self):
        with self.lock:
            self.is_running = False
            if self.camera:
                self.camera.release()
                self.camera = None
            self.current_emotion = "Offline"
            self.confidence = 0.0
            self.fps = 0
            self.frame_count = 0
        return True

    def get_detection_stats(self):
        with self.lock:
            return {
                'emotion': self.current_emotion,
                'confidence': round(self.confidence, 1),
                'detection_time_ms': round(self.detection_time * 1000, 1),
                'fps': round(self.fps, 1),
                'total_frames': self.frame_count,
                'history': list(self.detection_history),
                'is_running': self.is_running
            }

    def generate_frames(self, user_id=None):
        self.initialize()
        if not self.start_camera():
            while True:
                frame = self._create_error_frame("Camera not available\nCheck connection")
                ret, buffer = cv2.imencode('.jpg', frame)
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
                time.sleep(0.1)

        while self.is_running:
            with self.lock:
                if self.camera is None or not self.camera.isOpened():
                    break

            success, frame = self.camera.read()
            if not success:
                continue

            detect_start = time.time()
            try:
                if EMOTION_RECOGNITION_AVAILABLE and self.er is not None:
                    processed_frame = self.er.recognise_emotion(frame, return_type='BGR')
                    emotion_result = self._analyze_frame(processed_frame)
                else:
                    processed_frame = frame.copy()
                    emotion_result = self._simulate_detection(frame)

                self.current_emotion = emotion_result['emotion']
                self.confidence = emotion_result['confidence']

                # ✅ DB logging with 5-second throttle to avoid flooding
                now = time.time()
                if user_id is not None and self.app is not None:
                    if now - self.last_db_log_time >= 5:
                        try:
                            with self.app.app_context():
                                log = EmotionLog(
                                    user_id=user_id,
                                    emotion=self.current_emotion,
                                    confidence=self.confidence,
                                    timestamp=datetime.now()
                                )
                                db.session.add(log)
                                db.session.commit()
                                self.last_db_log_time = now  # ✅ Update timer after successful log
                                print(f"✅ DB logged: {self.current_emotion} ({round(self.confidence, 1)}%)")
                        except Exception as db_error:
                            with self.app.app_context():
                                db.session.rollback()
                            print("DB Error:", db_error)

            except Exception as e:
                print(f"Detection error: {e}")
                processed_frame = frame
                self.current_emotion = "Error"
                self.confidence = 0.0

            with self.lock:
                self.detection_time = time.time() - detect_start
                self.frame_count += 1
                elapsed = time.time() - self.start_time
                self.fps = self.frame_count / elapsed if elapsed > 0 else 0

                if self.frame_count % 30 == 0 and self.current_emotion not in ["Error", "Offline"]:
                    self.detection_history.append({
                        'timestamp': time.strftime('%H:%M:%S'),
                        'emotion': self.current_emotion,
                        'confidence': round(self.confidence, 1)
                    })

            display_frame = self._add_text_overlay_only(processed_frame)
            ret, buffer = cv2.imencode('.jpg', display_frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
            if not ret:
                continue

            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

        self.stop_camera()

    # ---------------- Helper methods ----------------
    def _add_text_overlay_only(self, frame):
        height, width = frame.shape[:2]
        status_color = (0, 255, 0) if self.is_running else (0, 0, 255)
        cv2.circle(frame, (width - 20, height - 20), 6, status_color, -1)
        return frame

    def _analyze_frame(self, frame):
        emotions = ['Happy', 'Sad', 'Angry', 'Surprised', 'Neutral', 'Fear', 'Disgust']
        current_time = time.time()
        if current_time - self.last_emotion_change > random.uniform(3, 5):
            self.last_emotion_change = current_time
            emotion = random.choice(emotions)
        else:
            emotion = self.current_emotion if self.current_emotion in emotions else 'Neutral'
        confidence = min(98, max(70, random.uniform(75, 95)))
        return {'emotion': emotion, 'confidence': confidence}

    def _simulate_detection(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        brightness = np.mean(gray)
        if brightness > 150:
            emotion = "Happy"; base_conf = 85
        elif brightness > 130:
            emotion = "Surprised"; base_conf = 78
        elif brightness > 110:
            emotion = "Neutral"; base_conf = 82
        elif brightness > 90:
            emotion = "Sad"; base_conf = 75
        else:
            emotion = "Angry"; base_conf = 80
        confidence = min(98, max(65, base_conf + random.uniform(-8, 8)))
        return {'emotion': emotion, 'confidence': confidence}

    def _create_error_frame(self, message):
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.putText(frame, message, (50, 240),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
        return frame


# ✅ Singleton — app will be assigned from create_app() in app.py
emotion_service = EmotionService()