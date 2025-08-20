// File: frontend/static/js/app.js
class MoodTunesApp {
    constructor() {
        this.video = document.getElementById('video');
        this.canvas = document.getElementById('canvas');
        this.ctx = this.canvas.getContext('2d');
        this.isDetecting = false;
        this.detectionInterval = null;
        this.currentEmotion = null;
        this.currentAudio = null;
        
        // API endpoints
        this.API_BASE = 'http://localhost:8000';
        
        // Emotion to emoji mapping
        this.emotionEmojis = {
            'happy': '😄',
            'sad': '😢',
            'angry': '😠',
            'fear': '😨',
            'surprise': '😲',
            'disgust': '🤢',
            'neutral': '😐'
        };
        
        // Emotion colors
        this.emotionColors = {
            'happy': '#FFD700',
            'sad': '#4169E1',
            'angry': '#FF4500',
            'fear': '#8A2BE2',
            'surprise': '#00FF00',
            'disgust': '#808000',
            'neutral': '#808080'
        };
        
        this.initializeApp();
    }
    
    initializeApp() {
        this.setupEventListeners();
        this.initializeEmotionChart();
        this.checkAuthStatus();
    }
    
    setupEventListeners() {
        // Camera controls
        document.getElementById('startCamera').addEventListener('click', () => this.startCamera());
        document.getElementById('stopCamera').addEventListener('click', () => this.stopCamera());
        document.getElementById('captureEmotion').addEventListener('click', () => this.captureAndAnalyze());
        
        // Spotify auth
        document.getElementById('spotifyAuth').addEventListener('click', () => this.authenticateSpotify());
        
        // Music player controls
        document.getElementById('playPause').addEventListener('click', () => this.togglePlayPause());
        document.getElementById('closePlayer').addEventListener('click', () => this.closePlayer());
        
        // Load more music
        document.getElementById('loadMore').addEventListener('click', () => this.loadMoreMusic());
    }
    
    async startCamera() {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ 
                video: { 
                    width: 640, 
                    height: 480 
                } 
            });
            
            this.video.srcObject = stream;
            this.video.play();
            
            // Update UI
            document.getElementById('startCamera').disabled = true;
            document.getElementById('stopCamera').disabled = false;
            document.getElementById('captureEmotion').disabled = false;
            
            // Start continuous detection
            this.startContinuousDetection();
            
            this.showToast('Camera started successfully!', 'success');
            
        } catch (error) {
            console.error('Error accessing camera:', error);
            this.showToast('Error accessing camera. Please check permissions.', 'error');
        }
    }
    
    stopCamera() {
        if (this.video.srcObject) {
            const tracks = this.video.srcObject.getTracks();
            tracks.forEach(track => track.stop());
            this.video.srcObject = null;
        }
        
        this.stopContinuousDetection();
        
        // Update UI
        document.getElementById('startCamera').disabled = false;
        document.getElementById('stopCamera').disabled = true;
        document.getElementById('captureEmotion').disabled = true;
        
        // Reset emotion display
        this.updateEmotionDisplay(null);
        this.updateEmotionChart({});
        
        this.showToast('Camera stopped', 'info');
    }
    
    startContinuousDetection() {
        this.isDetecting = true;
        this.detectionInterval = setInterval(() => {
            if (this.isDetecting && this.video.readyState === 4) {
                this.detectEmotionFromVideo();
            }
        }, 2000); // Detect every 2 seconds
    }
    
    stopContinuousDetection() {
        this.isDetecting = false;
        if (this.detectionInterval) {
            clearInterval(this.detectionInterval);
            this.detectionInterval = null;
        }
    }
    
    async detectEmotionFromVideo() {
        if (!this.video || this.video.readyState !== 4) return;
        
        try {
            // Capture frame from video
            this.canvas.width = this.video.videoWidth;
            this.canvas.height = this.video.videoHeight;
            this.ctx.drawImage(this.video, 0, 0);
            
            const imageData = this.canvas.toDataURL('image/jpeg', 0.8);
            
            // Send to API for emotion detection
            const response = await fetch(`${this.API_BASE}/detect-emotion`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ image: imageData })
            });
            
            if (response.ok) {
                const result = await response.json();
                if (result.emotion) {
                    this.currentEmotion = result.emotion;
                    this.updateEmotionDisplay(result);
                    this.updateEmotionChart(result.all_emotions || {});
                }
            }
            
        } catch (error) {
            console.error('Error detecting emotion:', error);
        }
    }
    
    async captureAndAnalyze() {
        if (!this.video || this.video.readyState !== 4) {
            this.showToast('Camera not ready. Please wait.', 'error');
            return;
        }
        
        this.showLoading('Analyzing your mood...');
        
        try {
            // Capture current frame
            this.canvas.width = this.video.videoWidth;
            this.canvas.height = this.video.videoHeight;
            this.ctx.drawImage(this.video, 0, 0);
            
            const imageData = this.canvas.toDataURL('image/jpeg', 0.8);
            
            // Detect emotion
            const emotionResponse = await fetch(`${this.API_BASE}/detect-emotion`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ image: imageData })
            });
            
            if (!emotionResponse.ok) {
                throw new Error('Failed to detect emotion');
            }
            
            const emotionResult = await emotionResponse.json();
            
            if (emotionResult.error) {
                throw new Error(emotionResult.error);
            }
            
            this.currentEmotion = emotionResult.emotion;
            this.updateEmotionDisplay(emotionResult);
            this.updateEmotionChart(emotionResult.all_emotions || {});
            
            // Get music recommendations
            await this.getMusicRecommendations(emotionResult.emotion);
            
        } catch (error) {
            console.error('Error in capture and analyze:', error);
            this.showToast(error.message || 'Error analyzing mood', 'error');
        } finally {
            this.hideLoading();
        }
    }
    
    async getMusicRecommendations(emotion) {
        try {
            this.showLoading('Finding perfect songs for your mood...');
            
            const response = await fetch(`${this.API_BASE}/recommend-music/${emotion}?limit=12`);
            
            if (!response.ok) {
                throw new Error('Failed to get music recommendations');
            }
            
            const result = await response.json();
            this.displayMusicRecommendations(result.recommendations, emotion);
            
        } catch (error) {
            console.error('Error getting music recommendations:', error);
            this.showToast('Error getting music recommendations', 'error');
        } finally {
            this.hideLoading();
        }
    }
    
    displayMusicRecommendations(tracks, emotion) {
        const musicSection = document.getElementById('musicSection');
        const musicGrid = document.getElementById('musicGrid');
        const moodIndicator = document.getElementById('moodIndicator');
        
        // Update mood indicator
        const moodEmoji = document.querySelector('.mood-emoji');
        const moodText = document.querySelector('.mood-text');
        
        moodEmoji.textContent = this.emotionEmojis[emotion] || '🎵';
        moodText.textContent = `${emotion} mood`;
        
        // Clear existing tracks
        musicGrid.innerHTML = '';
        
        // Display tracks
        tracks.forEach((track, index) => {
            const trackCard = this.createTrackCard(track, index);
            musicGrid.appendChild(trackCard);
        });
        
        // Show music section
        musicSection.style.display = 'block';
        musicSection.scrollIntoView({ behavior: 'smooth' });
        
        this.showToast(`Found ${tracks.length} songs for your ${emotion} mood!`, 'success');
    }
    
    createTrackCard(track, index) {
        const card = document.createElement('div');
        card.className = 'music-card';
        card.style.animationDelay = `${index * 0.1}s`;
        
        const imageUrl = track.image_url || 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjAwIiBoZWlnaHQ9IjIwMCIgdmlld0JveD0iMCAwIDIwMCAyMDAiIGZpbGw9Im5vbmUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+CjxyZWN0IHdpZHRoPSIyMDAiIGhlaWdodD0iMjAwIiBmaWxsPSJ1cmwoI3BhaW50MF9saW5lYXJfMF8xKSIvPgo8cGF0aCBkPSJNMTAwIDUwQzEyNy42MTQgNTAgMTUwIDcyLjM4NTggMTUwIDEwMEMxNTAgMTI3LjYxNCAxMjcuNjE0IDE1MCAxMDAgMTUwQzcyLjM4NTggMTUwIDUwIDEyNy42MTQgNTAgMTAwQzUwIDcyLjM4NTggNzIuMzg1OCA1MCAxMDAgNTBaIiBmaWxsPSJ3aGl0ZSIgZmlsbC1vcGFjaXR5PSIwLjMiLz4KPGRlZnM+CjxsaW5lYXJHcmFkaWVudCBpZD0icGFpbnQwX2xpbmVhcl8wXzEiIHgxPSIwIiB5MT0iMCIgeDI9IjIwMCIgeTI9IjIwMCIgZ3JhZGllbnRVbml0cz0idXNlclNwYWNlT25Vc2UiPgo8c3RvcCBzdG9wLWNvbG9yPSIjNjY3ZWVhIi8+CjxzdG9wIG9mZnNldD0iMSIgc3RvcC1jb2xvcj0iIzc2NGJhMiIvPgo8L2xpbmVhckdyYWRpZW50Pgo8L2RlZnM+Cjwvc3ZnPgo=';
        
        card.innerHTML = `
            <img src="${imageUrl}" alt="${track.name}" class="music-card-image" 
                 onerror="this.src='data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjAwIiBoZWlnaHQ9IjIwMCIgdmlld0JveD0iMCAwIDIwMCAyMDAiIGZpbGw9Im5vbmUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+CjxyZWN0IHdpZHRoPSIyMDAiIGhlaWdodD0iMjAwIiBmaWxsPSJ1cmwoI3BhaW50MF9saW5lYXJfMF8xKSIvPgo8cGF0aCBkPSJNMTAwIDUwQzEyNy42MTQgNTAgMTUwIDcyLjM4NTggMTUwIDEwMEMxNTAgMTI3LjYxNCAxMjcuNjE0IDE1MCAxMDAgMTUwQzcyLjM4NTggMTUwIDUwIDEyNy42MTQgNTAgMTAwQzUwIDcyLjM4NTggNzIuMzg1OCA1MCAxMDAgNTBaIiBmaWxsPSJ3aGl0ZSIgZmlsbC1vcGFjaXR5PSIwLjMiLz4KPGRlZnM+CjxsaW5lYXJHcmFkaWVudCBpZD0icGFpbnQwX2xpbmVhcl8wXzEiIHgxPSIwIiB5MT0iMCIgeDI9IjIwMCIgeTI9IjIwMCIgZ3JhZGllbnRVbml0cz0idXNlclNwYWNlT25Vc2UiPgo8c3RvcCBzdG9wLWNvbG9yPSIjNjY3ZWVhIi8+CjxzdG9wIG9mZnNldD0iMSIgc3RvcC1jb2xvcj0iIzc2NGJhMiIvPgo8L2xpbmVhckdyYWRpZW50Pgo8L2RlZnM+Cjwvc3ZnPgo='">
            <div class="music-card-title">${track.name}</div>
            <div class="music-card-artist">${track.artist}</div>
            <div class="music-card-album">${track.album}</div>
            <div class="music-card-actions">
                ${track.preview_url ? 
                    `<button class="card-btn play" onclick="app.playTrack('${track.preview_url}', '${track.name}', '${track.artist}', '${imageUrl}')">
                        <i class="fas fa-play"></i> Preview
                    </button>` : 
                    `<button class="card-btn play" disabled>
                        <i class="fas fa-ban"></i> No Preview
                    </button>`
                }
                <button class="card-btn spotify" onclick="window.open('${track.external_url}', '_blank')">
                    <i class="fab fa-spotify"></i> Spotify
                </button>
            </div>
        `;
        
        return card;
    }
    
    playTrack(previewUrl, title, artist, imageUrl) {
        const player = document.getElementById('musicPlayer');
        const audio = document.getElementById('audioPlayer');
        const playPauseBtn = document.getElementById('playPause');
        
        // Stop current audio if playing
        if (this.currentAudio) {
            this.currentAudio.pause();
        }
        
        // Update player info
        document.getElementById('playerTitle').textContent = title;
        document.getElementById('playerArtist').textContent = artist;
        document.getElementById('playerImage').src = imageUrl;
        
        // Set up new audio
        audio.src = previewUrl;
        this.currentAudio = audio;
        
        // Show player
        player.style.display = 'block';
        
        // Play audio
        audio.play().catch(error => {
            console.error('Error playing audio:', error);
            this.showToast('Error playing audio preview', 'error');
        });
        
        // Update play button
        playPauseBtn.innerHTML = '<i class="fas fa-pause"></i>';
        
        // Handle audio events
        audio.onended = () => {
            playPauseBtn.innerHTML = '<i class="fas fa-play"></i>';
        };
        
        audio.onpause = () => {
            playPauseBtn.innerHTML = '<i class="fas fa-play"></i>';
        };
        
        audio.onplay = () => {
            playPauseBtn.innerHTML = '<i class="fas fa-pause"></i>';
        };
    }
    
    togglePlayPause() {
        if (!this.currentAudio) return;
        
        if (this.currentAudio.paused) {
            this.currentAudio.play();
        } else {
            this.currentAudio.pause();
        }
    }
    
    closePlayer() {
        const player = document.getElementById('musicPlayer');
        
        if (this.currentAudio) {
            this.currentAudio.pause();
            this.currentAudio = null;
        }
        
        player.style.display = 'none';
    }
    
    async loadMoreMusic() {
        if (!this.currentEmotion) {
            this.showToast('Please detect your mood first', 'info');
            return;
        }
        
        await this.getMusicRecommendations(this.currentEmotion);
    }
    
    updateEmotionDisplay(result) {
        const emotionDisplay = document.getElementById('emotionDisplay');
        const emotionIcon = emotionDisplay.querySelector('.emotion-icon');
        const emotionText = emotionDisplay.querySelector('.emotion-text');
        const emotionConfidence = emotionDisplay.querySelector('.emotion-confidence');
        
        if (!result) {
            emotionIcon.textContent = '😐';
            emotionText.textContent = 'Click Start to begin';
            emotionConfidence.textContent = '';
            return;
        }
        
        const emoji = this.emotionEmojis[result.emotion] || '😐';
        emotionIcon.textContent = emoji;
        emotionText.textContent = `Feeling ${result.emotion}`;
        emotionConfidence.textContent = `${Math.round(result.confidence * 100)}% confident`;
    }
    
    initializeEmotionChart() {
        const emotionBars = document.getElementById('emotionBars');
        const emotions = ['happy', 'sad', 'angry', 'fear', 'surprise', 'disgust', 'neutral'];
        
        emotions.forEach(emotion => {
            const barContainer = document.createElement('div');
            barContainer.className = 'emotion-bar';
            
            barContainer.innerHTML = `
                <div class="emotion-label">${emotion}</div>
                <div class="emotion-progress">
                    <div class="emotion-fill" data-emotion="${emotion}"></div>
                </div>
                <div class="emotion-value" data-emotion="${emotion}">0%</div>
            `;
            
            emotionBars.appendChild(barContainer);
        });
    }
    
    updateEmotionChart(emotions) {
        Object.keys(emotions).forEach(emotion => {
            const fill = document.querySelector(`[data-emotion="${emotion}"].emotion-fill`);
            const value = document.querySelector(`[data-emotion="${emotion}"].emotion-value`);
            
            if (fill && value) {
                const percentage = Math.round(emotions[emotion] * 100);
                fill.style.width = `${percentage}%`;
                fill.style.background = `linear-gradient(90deg, ${this.emotionColors[emotion]}, ${this.emotionColors[emotion]}aa)`;
                value.textContent = `${percentage}%`;
            }
        });
    }
    
    async authenticateSpotify() {
        try {
            const response = await fetch(`${this.API_BASE}/auth/spotify`);
            const result = await response.json();
            
            if (result.auth_url) {
                window.open(result.auth_url, '_blank', 'width=600,height=600');
                this.showToast('Spotify authentication opened in new window', 'info');
            }
        } catch (error) {
            console.error('Error authenticating with Spotify:', error);
            this.showToast('Error connecting to Spotify', 'error');
        }
    }
    
    checkAuthStatus() {
        const urlParams = new URLSearchParams(window.location.search);
        const authStatus = urlParams.get('auth');
        
        if (authStatus === 'success') {
            this.showToast('Successfully connected to Spotify!', 'success');
            document.getElementById('spotifyAuth').innerHTML = '<i class="fas fa-check"></i> Connected';
            document.getElementById('spotifyAuth').style.background = 'linear-gradient(45deg, #1db954, #1ed760)';
        } else if (authStatus === 'error') {
            this.showToast('Failed to connect to Spotify', 'error');
        }
    }
    
    showLoading(message = 'Loading...') {
        const overlay = document.getElementById('loadingOverlay');
        const text = overlay.querySelector('.loading-text');
        text.textContent = message;
        overlay.style.display = 'flex';
    }
    
    hideLoading() {
        document.getElementById('loadingOverlay').style.display = 'none';
    }
    
    showToast(message, type = 'info') {
        const container = document.getElementById('toastContainer');
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.textContent = message;
        
        container.appendChild(toast);
        
        // Auto remove after 4 seconds
        setTimeout(() => {
            toast.style.opacity = '0';
            setTimeout(() => {
                if (container.contains(toast)) {
                    container.removeChild(toast);
                }
            }, 300);
        }, 4000);
    }
}

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.app = new MoodTunesApp();
});

// Handle page visibility change to pause/resume detection
document.addEventListener('visibilitychange', () => {
    if (window.app) {
        if (document.hidden) {
            window.app.stopContinuousDetection();
        } else if (window.app.isDetecting) {
            window.app.startContinuousDetection();
        }
    }
});