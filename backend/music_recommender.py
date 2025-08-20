# File: backend/music_recommender.py
import spotipy
from spotipy.oauth2 import SpotifyOAuth
import logging
from typing import List, Dict, Optional
import random
from config import settings

logger = logging.getLogger(__name__)

class MusicRecommender:
    def __init__(self):
        """Initialize Spotify client with OAuth"""
        self.scope = "user-read-private user-read-email playlist-read-private user-top-read"
        self.sp_oauth = SpotifyOAuth(
            client_id=settings.SPOTIFY_CLIENT_ID,
            client_secret=settings.SPOTIFY_CLIENT_SECRET,
            redirect_uri=settings.SPOTIFY_REDIRECT_URI,
            scope=self.scope,
            cache_path=".spotify_cache"
        )
        self.sp = None
        
        # Emotion to music mapping
        self.emotion_genres = {
            'happy': ['pop', 'dance', 'funk', 'disco', 'party', 'summer'],
            'sad': ['blues', 'acoustic', 'sad', 'indie-folk', 'singer-songwriter'],
            'angry': ['rock', 'metal', 'punk', 'hard-rock', 'alternative'],
            'fear': ['ambient', 'chill', 'sleep', 'study', 'meditation'],
            'surprise': ['electronic', 'edm', 'experimental', 'synthpop'],
            'disgust': ['alternative', 'indie', 'grunge', 'post-punk'],
            'neutral': ['top40', 'popular', 'chill', 'indie-pop']
        }
        
        # Audio features for emotions
        self.emotion_features = {
            'happy': {'valence': 0.8, 'energy': 0.7, 'danceability': 0.7},
            'sad': {'valence': 0.2, 'energy': 0.3, 'acousticness': 0.7},
            'angry': {'valence': 0.3, 'energy': 0.9, 'loudness': 0.8},
            'fear': {'valence': 0.4, 'energy': 0.2, 'instrumentalness': 0.6},
            'surprise': {'valence': 0.6, 'energy': 0.8, 'danceability': 0.6},
            'disgust': {'valence': 0.3, 'energy': 0.5, 'acousticness': 0.4},
            'neutral': {'valence': 0.5, 'energy': 0.5, 'danceability': 0.5}
        }
    
    def get_auth_url(self) -> str:
        """Get Spotify authorization URL"""
        return self.sp_oauth.get_authorize_url()
    
    async def handle_callback(self, code: str) -> bool:
        """Handle Spotify OAuth callback"""
        try:
            token_info = self.sp_oauth.get_access_token(code)
            if token_info:
                self.sp = spotipy.Spotify(auth=token_info['access_token'])
                return True
            return False
        except Exception as e:
            logger.error(f"Error handling Spotify callback: {str(e)}")
            return False
    
    def _ensure_authenticated(self):
        """Ensure Spotify client is authenticated"""
        if not self.sp:
            token_info = self.sp_oauth.get_cached_token()
            if token_info:
                self.sp = spotipy.Spotify(auth=token_info['access_token'])
            else:
                # For demo purposes, create client without user auth
                # This will only work for certain endpoints
                self.sp = spotipy.Spotify(
                    client_credentials_manager=spotipy.SpotifyClientCredentials(
                        client_id=settings.SPOTIFY_CLIENT_ID,
                        client_secret=settings.SPOTIFY_CLIENT_SECRET
                    )
                )
    
    async def get_recommendations(self, emotion: str, limit: int = 10) -> List[Dict]:
        """Get music recommendations based on emotion"""
        try:
            self._ensure_authenticated()
            
            # Get genres for the emotion
            genres = self.emotion_genres.get(emotion.lower(), self.emotion_genres['neutral'])
            selected_genres = random.sample(genres, min(3, len(genres)))
            
            # Get audio features for the emotion
            features = self.emotion_features.get(emotion.lower(), self.emotion_features['neutral'])
            
            # Search for tracks using genre seeds
            recommendations = []
            
            try:
                # Try to get recommendations using the recommendations endpoint
                results = self.sp.recommendations(
                    seed_genres=selected_genres,
                    limit=limit,
                    target_valence=features.get('valence', 0.5),
                    target_energy=features.get('energy', 0.5),
                    target_danceability=features.get('danceability', 0.5)
                )
                
                for track in results['tracks']:
                    track_info = {
                        'id': track['id'],
                        'name': track['name'],
                        'artist': ', '.join([artist['name'] for artist in track['artists']]),
                        'album': track['album']['name'],
                        'preview_url': track['preview_url'],
                        'external_url': track['external_urls']['spotify'],
                        'image_url': track['album']['images'][0]['url'] if track['album']['images'] else None,
                        'duration_ms': track['duration_ms'],
                        'popularity': track['popularity']
                    }
                    recommendations.append(track_info)
                    
            except Exception as e:
                logger.warning(f"Recommendations API failed, falling back to search: {str(e)}")
                
                # Fallback: Search for tracks with emotion-related terms and valid genres
                search_terms = {
                    'happy': ['pop', 'dance', 'funk', 'disco', 'edm', 'electronic'],
                    'sad': ['sad', 'blues', 'acoustic', 'indie', 'singer-songwriter'],
                    'angry': ['rock', 'metal', 'punk', 'hard-rock', 'alternative'],
                    'fear': ['ambient', 'chill', 'sleep', 'study', 'meditation'],
                    'surprise': ['electronic', 'edm', 'experimental', 'synth-pop'],
                    'disgust': ['alternative', 'indie', 'grunge', 'post-punk'],
                    'neutral': ['pop', 'indie-pop', 'chill', 'acoustic']
                }

                
                terms = search_terms.get(emotion.lower(), search_terms['neutral'])
                search_query = f"genre:{random.choice(selected_genres)} {random.choice(terms)}"
                
                results = self.sp.search(q=search_query, type='track', limit=limit)
                
                for track in results['tracks']['items']:
                    track_info = {
                        'id': track['id'],
                        'name': track['name'],
                        'artist': ', '.join([artist['name'] for artist in track['artists']]),
                        'album': track['album']['name'],
                        'preview_url': track['preview_url'],
                        'external_url': track['external_urls']['spotify'],
                        'image_url': track['album']['images'][0]['url'] if track['album']['images'] else None,
                        'duration_ms': track['duration_ms'],
                        'popularity': track['popularity']
                    }
                    recommendations.append(track_info)
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error getting music recommendations: {str(e)}")
            # Return demo data if API fails
            return self._get_demo_recommendations(emotion, limit)
    
    def _get_demo_recommendations(self, emotion: str, limit: int) -> List[Dict]:
        """Return demo recommendations when API is unavailable"""
        demo_tracks = {
            'happy': [
                {'name': 'Happy', 'artist': 'Pharrell Williams', 'album': 'G I R L'},
                {'name': 'Can\'t Stop the Feeling!', 'artist': 'Justin Timberlake', 'album': 'Trolls'},
                {'name': 'Uptown Funk', 'artist': 'Mark Ronson ft. Bruno Mars', 'album': 'Uptown Special'},
            ],
            'sad': [
                {'name': 'Someone Like You', 'artist': 'Adele', 'album': '21'},
                {'name': 'Hurt', 'artist': 'Johnny Cash', 'album': 'American IV'},
                {'name': 'Mad World', 'artist': 'Gary Jules', 'album': 'Donnie Darko Soundtrack'},
            ],
            'angry': [
                {'name': 'Break Stuff', 'artist': 'Limp Bizkit', 'album': 'Significant Other'},
                {'name': 'Bodies', 'artist': 'Drowning Pool', 'album': 'Sinner'},
                {'name': 'Killing in the Name', 'artist': 'Rage Against the Machine', 'album': 'Rage Against the Machine'},
            ]
        }
        
        tracks = demo_tracks.get(emotion.lower(), demo_tracks.get('happy', []))
        return [
            {
                'id': f'demo_{i}',
                'name': track['name'],
                'artist': track['artist'],
                'album': track['album'],
                'preview_url': None,
                'external_url': '#',
                'image_url': None,
                'duration_ms': 180000,
                'popularity': 75
            }
            for i, track in enumerate(tracks[:limit])
        ]
    
    async def get_user_profile(self) -> Optional[Dict]:
        """Get current user's Spotify profile"""
        try:
            self._ensure_authenticated()
            if hasattr(self.sp, 'current_user'):
                user = self.sp.current_user()
                return {
                    'id': user['id'],
                    'display_name': user.get('display_name', 'User'),
                    'email': user.get('email', ''),
                    'followers': user['followers']['total'],
                    'image_url': user['images'][0]['url'] if user['images'] else None
                }
        except Exception as e:
            logger.error(f"Error getting user profile: {str(e)}")
        return None
    
    def get_playlist_recommendations(self, emotion: str, playlist_id: str) -> List[Dict]:
        """Get recommendations based on a specific playlist"""
        try:
            self._ensure_authenticated()
            
            # Get tracks from playlist
            playlist_tracks = self.sp.playlist_tracks(playlist_id, limit=5)
            track_ids = [track['track']['id'] for track in playlist_tracks['items'] if track['track']]
            
            if track_ids:
                # Get audio features
                features = self.sp.audio_features(track_ids)
                
                # Calculate average features
                avg_features = {}
                for feature in ['valence', 'energy', 'danceability', 'acousticness']:
                    values = [f[feature] for f in features if f and f[feature] is not None]
                    avg_features[feature] = sum(values) / len(values) if values else 0.5
                
                # Get recommendations based on playlist
                recommendations = self.sp.recommendations(
                    seed_tracks=track_ids[:2],
                    limit=10,
                    **{f'target_{k}': v for k, v in avg_features.items()}
                )
                
                return [self._format_track(track) for track in recommendations['tracks']]
                
        except Exception as e:
            logger.error(f"Error getting playlist recommendations: {str(e)}")
        
        return []
    
    def _format_track(self, track: Dict) -> Dict:
        """Format track data for frontend"""
        return {
            'id': track['id'],
            'name': track['name'],
            'artist': ', '.join([artist['name'] for artist in track['artists']]),
            'album': track['album']['name'],
            'preview_url': track['preview_url'],
            'external_url': track['external_urls']['spotify'],
            'image_url': track['album']['images'][0]['url'] if track['album']['images'] else None,
            'duration_ms': track['duration_ms'],
            'popularity': track['popularity']
        }