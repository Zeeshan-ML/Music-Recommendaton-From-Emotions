# File: backend/main.py
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
import uvicorn
import base64
import numpy as np
import cv2
from io import BytesIO
from PIL import Image
import logging

from emotion_detector import EmotionDetector
from music_recommender import MusicRecommender
from config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Mood Music Recommendation API",
    description="Real-time emotion detection and music recommendation system",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change "*" to specific origin for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
emotion_detector = EmotionDetector()
music_recommender = MusicRecommender()

@app.get("/")
async def root():
    return {"message": "Mood Music Recommendation API is running!"}

@app.post("/detect-emotion")
async def detect_emotion(image_data: dict):
    try:
        # Extract base64 image data
        image_base64 = image_data.get("image", "").split(",")[1]
        image_bytes = base64.b64decode(image_base64)
        
        # Convert to PIL Image
        image = Image.open(BytesIO(image_bytes))
        image_array = np.array(image)
        
        # Convert RGB to BGR for OpenCV
        if len(image_array.shape) == 3:
            image_array = cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)
        
        # Detect emotion
        emotion_result = emotion_detector.detect_emotion(image_array)
        
        if emotion_result:
            return {
                "emotion": str(emotion_result["dominant_emotion"]),
                "confidence": float(emotion_result["confidence"]),
                "all_emotions": {k: float(v) for k, v in emotion_result["all_emotions"].items()}
            }

        else:
            return {"error": "No face detected"}
            
    except Exception as e:
        logger.error(f"Error in emotion detection: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")

@app.get("/recommend-music/{emotion}")
async def recommend_music(emotion: str, limit: int = 10):
    try:
        recommendations = await music_recommender.get_recommendations(emotion, limit)
        return {"recommendations": recommendations}
    except Exception as e:
        logger.error(f"Error getting music recommendations: {str(e)}")
        raise HTTPException(status_code=500, detail="Error getting music recommendations")

@app.get("/auth/spotify")
async def spotify_auth():
    try:
        auth_url = music_recommender.get_auth_url()
        return {"auth_url": auth_url}
    except Exception as e:
        logger.error(f"Error getting Spotify auth URL: {str(e)}")
        raise HTTPException(status_code=500, detail="Error with Spotify authentication")

@app.get("/callback")
async def spotify_callback(code: str):
    try:
        success = await music_recommender.handle_callback(code)
        if success:
            return RedirectResponse(url="http://localhost:3000?auth=success")
        else:
            return RedirectResponse(url="http://localhost:3000?auth=error")
    except Exception as e:
        logger.error(f"Error in Spotify callback: {str(e)}")
        return RedirectResponse(url="http://localhost:3000?auth=error")

@app.get("/user-profile")
async def get_user_profile():
    try:
        profile = await music_recommender.get_user_profile()
        return profile
    except Exception as e:
        logger.error(f"Error getting user profile: {str(e)}")
        raise HTTPException(status_code=500, detail="Error getting user profile")

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "emotion_detector": "ready",
        "music_recommender": "ready"
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )