// static/js/dashboard.js

class DashboardController {
    constructor() {
        this.sidebar = document.getElementById('sidebar');
        this.sidebarToggle = document.getElementById('sidebarToggle');
        this.cameraBtn = document.getElementById('toggleCamera');
        this.snapshotBtn = document.getElementById('snapshotBtn');
        this.videoFeed = document.getElementById('videoFeed');
        this.cameraPlaceholder = document.getElementById('cameraPlaceholder');
        this.cameraStatus = document.getElementById('cameraStatus');
        this.analysisStatus = document.getElementById('analysisStatus');

        this.isCameraActive = false;
        this.statsInterval = null;
        this.sessionStartTime = null;
        this.sessionTimer = null;

        this.init();
    }

    init() {
        // Sidebar Toggle
        if (this.sidebarToggle) {
            this.sidebarToggle.addEventListener('click', () => {
                this.sidebar.classList.toggle('collapsed');
            });
        }

        // Camera Toggle
        if (this.cameraBtn) {
            this.cameraBtn.addEventListener('click', () => this.toggleCamera());
        }

        // Snapshot
        if (this.snapshotBtn) {
            this.snapshotBtn.addEventListener('click', () => this.takeSnapshot());
        }

        // 🚀 IMPORTANT: NO FAKE NAVIGATION (Flask handles routing now)

        // Page unload safety
        window.addEventListener('beforeunload', () => {
            if (this.isCameraActive) {
                this.stopCameraAPI();
            }
        });
    }

    async toggleCamera() {
        this.isCameraActive = !this.isCameraActive;

        if (this.isCameraActive) {
            await this.startCamera();
        } else {
            await this.stopCamera();
        }
    }

    async startCamera() {
        this.cameraStatus.textContent = 'Initializing...';

        const timestamp = new Date().getTime();
        this.videoFeed.src = `/video_feed?t=${timestamp}`;

        this.videoFeed.onload = () => {
            this.cameraPlaceholder.classList.add('hidden');
            this.videoFeed.classList.add('active');
            this.cameraStatus.textContent = 'Live - Detecting emotions';
            this.analysisStatus.textContent = 'Active';
            this.analysisStatus.classList.add('active');
            this.snapshotBtn.disabled = false;

            this.sessionStartTime = Date.now();
            this.startSessionTimer();
            this.startStatsPolling();
        };

        this.videoFeed.onerror = () => {
            this.handleCameraError();
        };

        this.updateCameraButton(true);
    }

    async stopCamera() {
        this.videoFeed.src = '';
        this.videoFeed.classList.remove('active');
        await this.stopCameraAPI();

        this.cameraPlaceholder.classList.remove('hidden');
        this.cameraStatus.textContent = 'Camera is offline';
        this.analysisStatus.textContent = 'Standby';
        this.analysisStatus.classList.remove('active');
        this.snapshotBtn.disabled = true;

        this.updateCameraButton(false);
        this.stopStatsPolling();
        this.stopSessionTimer();
        this.resetStats();
    }

    async stopCameraAPI() {
        try {
            await fetch('/api/camera/stop', { method: 'POST' });
        } catch (error) {
            console.error('Stop camera error:', error);
        }
    }

    updateCameraButton(active) {
        if (active) {
            this.cameraBtn.innerHTML =
                '<i class="fas fa-stop"></i><span>Stop Camera</span>';
            this.cameraBtn.classList.add('active');
        } else {
            this.cameraBtn.innerHTML =
                '<i class="fas fa-power-off"></i><span>Start Camera</span>';
            this.cameraBtn.classList.remove('active');
        }
    }

    handleCameraError() {
        this.cameraStatus.textContent = 'Camera Error';
        this.isCameraActive = false;
        this.updateCameraButton(false);
    }

    startSessionTimer() {
        this.sessionTimer = setInterval(() => {
            const elapsed = Date.now() - this.sessionStartTime;
            const hours = Math.floor(elapsed / 3600000);
            const minutes = Math.floor((elapsed % 3600000) / 60000);
            const seconds = Math.floor((elapsed % 60000) / 1000);

            document.getElementById('sessionTime').textContent =
                String(hours).padStart(2, '0') + ':' +
                String(minutes).padStart(2, '0') + ':' +
                String(seconds).padStart(2, '0');
        }, 1000);
    }

    stopSessionTimer() {
        clearInterval(this.sessionTimer);
    }

    startStatsPolling() {
        this.statsInterval = setInterval(() => {
            this.fetchStats();
        }, 1000);
    }

    stopStatsPolling() {
        clearInterval(this.statsInterval);
    }

    async fetchStats() {
        try {
            const response = await fetch('/api/detection_stats');
            const data = await response.json();
            this.updateStats(data);
        } catch (err) {
            console.error('Stats error:', err);
        }
    }

    updateStats(data) {
        if (!data) return;

        document.getElementById('detectionTime').textContent =
            (data.detection_time_ms || 0) + 'ms';

        document.getElementById('fpsValue').textContent =
            (data.fps || 0).toFixed(1);

        document.getElementById('totalFrames').textContent =
            data.total_frames || 0;

        document.getElementById('dominantEmotion').textContent =
            data.emotion || '--';

        document.getElementById('emotionStability').textContent =
            data.confidence > 80 ? 'High' :
            data.confidence > 50 ? 'Medium' : 'Low';

        this.updateDetectionLog(data.history || []);
    }

    updateDetectionLog(history) {
        const container = document.getElementById('detectionLog');
        if (!container) return;

        if (history.length === 0) {
            container.innerHTML =
                '<div class="log-empty"><span>No detections yet</span></div>';
            return;
        }

        const recent = history.slice(-5).reverse();

        container.innerHTML = recent.map(item => `
            <div class="log-item">
                <span class="log-emotion">${item.emotion}</span>
                <span class="log-time">${item.timestamp}</span>
            </div>
        `).join('');
    }

    resetStats() {
        document.getElementById('detectionTime').textContent = '--';
        document.getElementById('fpsValue').textContent = '0';
        document.getElementById('totalFrames').textContent = '0';
        document.getElementById('sessionTime').textContent = '00:00:00';
        document.getElementById('dominantEmotion').textContent = '--';
        document.getElementById('emotionStability').textContent = '--';
    }

    takeSnapshot() {
        if (!this.isCameraActive) return;

        const canvas = document.createElement('canvas');
        canvas.width = this.videoFeed.naturalWidth;
        canvas.height = this.videoFeed.naturalHeight;
        const ctx = canvas.getContext('2d');
        ctx.drawImage(this.videoFeed, 0, 0);

        const link = document.createElement('a');
        link.download = `emotion-${Date.now()}.png`;
        link.href = canvas.toDataURL();
        link.click();
    }
}

document.addEventListener('DOMContentLoaded', () => {
    new DashboardController();
});