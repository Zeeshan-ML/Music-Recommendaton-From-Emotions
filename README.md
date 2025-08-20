<!-- File: c:\Users\zeesh\Downloads\README_MOOD_MUSIC.md -->
# 🎵 Mood Music Recommendation System

This project detects **human emotions from facial expressions** and recommends **music from Spotify** that matches the detected mood.  
It combines **Computer Vision + Emotion Recognition + Music Recommendation** for a personalized music experience.  

---

## 📌 Overview
- Detect emotions in real-time using **OpenCV + DeepFace**.  
- Recommend mood-based playlists/tracks using **Spotify API**.  
- Backend powered by **FastAPI**.  
- Frontend built with **HTML, CSS, JavaScript**.  

---

## 🔧 Tech Stack & Tools

### 📸 Facial Emotion Detection
- **OpenCV** → Real-time webcam access & face detection  
- **DeepFace** → Pretrained deep learning model for emotion recognition  

### 🎵 Music Recommendation
- **spotipy** → Spotify Web API wrapper  
- **Spotify Developer API** → Playlist & track recommendations  

### 🌐 Backend
- **FastAPI** → RESTful API framework  

### 💻 Frontend
- **HTML, CSS, JavaScript** → User interface for capturing images & displaying music recommendations  

### 🗃 Dataset
- ❌ No dataset required (uses pretrained DeepFace model)  

---

## 📂 Project Structure
```
frontend/                 # UI (HTML, CSS, JavaScript)
backend/
│── main.py               # FastAPI app entry point
│── emotion_detector.py   # Facial emotion detection (DeepFace + OpenCV)
│── music_recommender.py  # Spotify integration & recommendation logic
│── config.py             # Spotify API credentials
requirements.txt          # Backend dependencies
```

---

## ⚙️ Installation & Setup

### 1️⃣ Clone the repository
```bash
git clone https://github.com/Zeeshan-ML/Music-Recommendaton-From-Emotions.git
cd Music-Recommendation-From-Emotions
cd backend
```

### 2️⃣ Install dependencies
```bash
pip install -r requirements.txt
```

### 3️⃣ Configure Spotify API Keys
Create a `config.py` file inside `backend/` with your credentials:
```python
from pydantic import BaseSettings

class Settings(BaseSettings):
    SPOTIFY_CLIENT_ID: str = "your-client-id"
    SPOTIFY_CLIENT_SECRET: str = "your-client-secret"
    SPOTIFY_REDIRECT_URI: str = "http://localhost:8000/callback"

settings = Settings()
```
👉 Get credentials from [Spotify Developer Dashboard](https://developer.spotify.com/dashboard/).

### 4️⃣ Run Backend (FastAPI server)
```bash
python main.py
```
API will run at: [http://localhost:8000](http://localhost:8000)

### 5️⃣ Run Frontend
Navigate to `frontend/` and start a simple HTTP server:
```bash
python -m http.server 3000
```
Frontend will run at: [http://localhost:3000](http://localhost:3000)

---

## 🚀 API Endpoints

### 🔹 Root – Health Check
`GET /`  
```json
{"message": "Mood Music Recommendation API is running!"}
```

### 🔹 Detect Emotion from Image
`POST /detect-emotion`  
Request body:
```json
{
  "image": "data:image/jpeg;base64,/9j/4AAQSk..."
}
```
Response:
```json
{
  "emotion": "happy",
  "confidence": 0.92,
  "all_emotions": {
    "happy": 0.92,
    "sad": 0.03,
    "neutral": 0.05
  }
}
```

### 🔹 Get Music Recommendations
`GET /recommend-music/{emotion}?limit=10`  
Example:
```http
GET /recommend-music/happy?limit=5
```
Response:
```json
{
  "recommendations": [
    {
      "id": "3AJwUDP919kvQ9QcozQPxg",
      "name": "Happy",
      "artist": "Pharrell Williams",
      "album": "G I R L",
      "preview_url": "https://p.scdn.co/mp3-preview/...",
      "external_url": "https://open.spotify.com/track/3AJwUDP...",
      "image_url": "https://i.scdn.co/image/...",
      "duration_ms": 233713,
      "popularity": 85
    }
  ]
}
```

### 🔹 Spotify Authentication
- `GET /auth/spotify` → Returns Spotify login URL  
- `GET /callback?code=XYZ` → Handles Spotify OAuth login  
- `GET /user-profile` → Fetches Spotify user profile  

### 🔹 Health Check
`GET /health`  
```json
{
  "status": "healthy",
  "emotion_detector": "ready",
  "music_recommender": "ready"
}
```

---

## 🧠 Core Modules

### 📍 `emotion_detector.py`
- Uses DeepFace to analyze emotions.  
- Detects: angry, disgust, fear, happy, sad, surprise, neutral.  
- Returns:
  - Dominant emotion  
  - Confidence level  
  - Probability distribution of all emotions  

### 📍 `music_recommender.py`
- Uses Spotify API to fetch music recommendations.  
- Maps **emotions → genres** (e.g., happy → pop, dance, funk).  
- Provides:
  - `get_recommendations(emotion)` – Get tracks  
  - `get_user_profile()` – Fetch user info  
  - `get_playlist_recommendations(emotion, playlist_id)` – Playlist-based recommendations  

---

## 🎯 Example Workflow
1. User uploads/captures a face image via the frontend.  
2. Backend `/detect-emotion` detects the emotion (e.g., *happy*).  
3. Call `/recommend-music/happy` → Returns recommended tracks.  
4. Songs are displayed with preview links & album images.  
5. User can log in with Spotify for **personalized music**.  

---

## 🙌 Acknowledgements
- [DeepFace](https://github.com/serengil/deepface)  
- [Spotify Developer API](https://developer.spotify.com/documentation/web-api/)  
- [FastAPI](https://fastapi.tiangolo.com/)  

