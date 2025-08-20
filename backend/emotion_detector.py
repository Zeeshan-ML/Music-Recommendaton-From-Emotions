# File: backend/emotion_detector.py
import cv2
import numpy as np
from deepface import DeepFace
import logging

logger = logging.getLogger(__name__)

class EmotionDetector:
    def __init__(self):
        """Initialize the emotion detector with DeepFace"""
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.emotion_labels = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']
        
    def detect_faces(self, image):
        """Detect faces in the image using OpenCV"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30)
        )
        return faces
    
    def detect_emotion(self, image):
        """
        Detect emotion from image using DeepFace
        Returns: dict with dominant emotion, confidence, and all emotions
        """
        try:
            # Detect faces first
            faces = self.detect_faces(image)
            
            if len(faces) == 0:
                logger.warning("No faces detected in image")
                return None
            
            # Use the first detected face
            x, y, w, h = faces[0]
            face_roi = image[y:y+h, x:x+w]
            
            # Analyze emotion using DeepFace
            result = DeepFace.analyze(
                face_roi,
                actions=['emotion'],
                enforce_detection=False,
                silent=True
            )
            
            # Handle both single result and list of results
            if isinstance(result, list):
                result = result[0]
            
            emotions = result['emotion']
            dominant_emotion = result['dominant_emotion']
            
            # Calculate confidence (normalize to 0-1)
            confidence = emotions[dominant_emotion] / 100.0
            
            # Normalize all emotions to sum to 1
            total = sum(emotions.values())
            normalized_emotions = {k: v/total for k, v in emotions.items()}
            
            return {
                'dominant_emotion': dominant_emotion.lower(),
                'confidence': round(confidence, 3),
                'all_emotions': {k.lower(): round(v, 3) for k, v in normalized_emotions.items()},
                'face_coordinates': {'x': int(x), 'y': int(y), 'w': int(w), 'h': int(h)}
            }
            
        except Exception as e:
            logger.error(f"Error in emotion detection: {str(e)}")
            return None
    
    def process_video_frame(self, frame):
        """Process a single video frame for real-time detection"""
        try:
            # Resize frame for faster processing
            small_frame = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
            
            # Detect emotion
            emotion_result = self.detect_emotion(small_frame)
            
            if emotion_result:
                # Scale back coordinates
                coords = emotion_result['face_coordinates']
                coords['x'] *= 2
                coords['y'] *= 2
                coords['w'] *= 2
                coords['h'] *= 2
                
                # Draw rectangle around face
                cv2.rectangle(
                    frame,
                    (coords['x'], coords['y']),
                    (coords['x'] + coords['w'], coords['y'] + coords['h']),
                    (0, 255, 0),
                    2
                )
                
                # Add emotion label
                label = f"{emotion_result['dominant_emotion']}: {emotion_result['confidence']:.2f}"
                cv2.putText(
                    frame,
                    label,
                    (coords['x'], coords['y'] - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    (0, 255, 0),
                    2
                )
            
            return frame, emotion_result
            
        except Exception as e:
            logger.error(f"Error processing video frame: {str(e)}")
            return frame, None
    
    def get_emotion_color(self, emotion):
        """Get color code for emotion visualization"""
        emotion_colors = {
            'happy': (0, 255, 255),      # Yellow
            'sad': (255, 0, 0),          # Blue
            'angry': (0, 0, 255),        # Red
            'fear': (128, 0, 128),       # Purple
            'surprise': (0, 255, 0),     # Green
            'disgust': (0, 128, 128),    # Olive
            'neutral': (128, 128, 128)   # Gray
        }
        return emotion_colors.get(emotion, (255, 255, 255))
    
    def create_emotion_bar_chart(self, emotions, width=400, height=200):
        """Create a visual bar chart of emotions"""
        chart = np.zeros((height, width, 3), dtype=np.uint8)
        
        if not emotions:
            return chart
        
        # Sort emotions by value
        sorted_emotions = sorted(emotions.items(), key=lambda x: x[1], reverse=True)
        
        bar_width = width // len(sorted_emotions)
        max_height = height - 40
        
        for i, (emotion, value) in enumerate(sorted_emotions):
            x = i * bar_width
            bar_height = int(value * max_height)
            y = height - bar_height - 20
            
            color = self.get_emotion_color(emotion)
            
            # Draw bar
            cv2.rectangle(chart, (x, y), (x + bar_width - 2, height - 20), color, -1)
            
            # Add label
            cv2.putText(
                chart,
                emotion[:4],
                (x + 5, height - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.4,
                (255, 255, 255),
                1
            )
            
            # Add value
            cv2.putText(
                chart,
                f"{value:.2f}",
                (x + 5, y - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.3,
                (255, 255, 255),
                1
            )
        
        return chart