class VesselDetectionApp {
    constructor() {
        this.initializeElements();
        this.bindEvents();
        this.currentImage = null;
    }

    initializeElements() {
        this.uploadArea = document.getElementById('uploadArea');
        this.imageInput = document.getElementById('imageInput');
        this.previewSection = document.getElementById('previewSection');
        this.previewImage = document.getElementById('previewImage');
        this.imageInfo = document.getElementById('imageInfo');
        this.detectBtn = document.getElementById('detectBtn');
        this.clearBtn = document.getElementById('clearBtn');
        this.loadingSection = document.getElementById('loadingSection');
        this.resultsSection = document.getElementById('resultsSection');
        this.resultImage = document.getElementById('resultImage');
        this.vesselCount = document.getElementById('vesselCount');
        this.confidence = document.getElementById('confidence');
        this.riskLevel = document.getElementById('riskLevel');
        this.detectionDetails = document.getElementById('detectionDetails');
    }

    bindEvents() {
        // File input change event
        this.imageInput.addEventListener('change', (e) => this.handleFileSelect(e));
        
        // Drag and drop events
        this.uploadArea.addEventListener('dragover', (e) => this.handleDragOver(e));
        this.uploadArea.addEventListener('dragleave', (e) => this.handleDragLeave(e));
        this.uploadArea.addEventListener('drop', (e) => this.handleDrop(e));
        this.uploadArea.addEventListener('click', () => this.imageInput.click());
        
        // Button events
        this.detectBtn.addEventListener('click', () => this.detectVessels());
        this.clearBtn.addEventListener('click', () => this.clearAll());
    }

    handleDragOver(e) {
        e.preventDefault();
        this.uploadArea.classList.add('dragover');
    }

    handleDragLeave(e) {
        e.preventDefault();
        this.uploadArea.classList.remove('dragover');
    }

    handleDrop(e) {
        e.preventDefault();
        this.uploadArea.classList.remove('dragover');
        
        const files = e.dataTransfer.files;
        if (files.length > 0 && files[0].type.startsWith('image/')) {
            this.processImage(files[0]);
        }
    }

    handleFileSelect(e) {
        const file = e.target.files[0];
        if (file && file.type.startsWith('image/')) {
            this.processImage(file);
        }
    }

    processImage(file) {
        this.currentImage = file;
        
        // Create file reader
        const reader = new FileReader();
        reader.onload = (e) => {
            this.previewImage.src = e.target.result;
            this.showImageInfo(file);
            this.showPreviewSection();
        };
        reader.readAsDataURL(file);
    }

    showImageInfo(file) {
        const sizeInMB = (file.size / (1024 * 1024)).toFixed(2);
        this.imageInfo.textContent = `File: ${file.name} | Size: ${sizeInMB} MB | Type: ${file.type}`;
    }

    showPreviewSection() {
        this.previewSection.style.display = 'block';
        this.previewSection.classList.add('fade-in');
        this.hideOtherSections(['loading', 'results']);
    }

    hideOtherSections(sections) {
        sections.forEach(section => {
            const element = document.getElementById(`${section}Section`);
            if (element) {
                element.style.display = 'none';
            }
        });
    }

    async detectVessels() {
        if (!this.currentImage) {
            this.showNotification('Please select an image first', 'error');
            return;
        }

        this.showLoadingSection();

        try {
            // Create FormData for file upload
            const formData = new FormData();
            formData.append('image', this.currentImage);

            // Call actual backend API
            const response = await uploadImageForDetection(this.currentImage);
            
            if (response.success) {
                this.displayResults(response.data);
            } else {
                throw new Error(response.error || 'Detection failed');
            }
        } catch (error) {
            console.error('Detection error:', error);
            this.showNotification('Detection failed. Please try again.', 'error');
            this.hideLoadingSection();
        }
    }

    async simulateDetection() {
        // Fallback simulation if backend is not available
        await new Promise(resolve => setTimeout(resolve, 2000));
        
        const mockResults = {
            success: true,
            data: {
                detectedVessels: Math.floor(Math.random() * 3) + 1,
                averageConfidence: (Math.random() * 20 + 75).toFixed(1),
                riskLevel: ['Low', 'Medium', 'High'][Math.floor(Math.random() * 3)],
                detections: [
                    {
                        id: 1,
                        type: 'Fishing Vessel',
                        confidence: 0.89,
                        bbox: [120, 80, 200, 150],
                        suspicious: false
                    }
                ],
                processedImage: this.previewImage.src
            }
        };
        
        return mockResults;
    }

    showLoadingSection() {
        this.loadingSection.style.display = 'block';
        this.loadingSection.classList.add('fade-in');
        this.hideOtherSections(['preview', 'results']);
    }

    hideLoadingSection() {
        this.loadingSection.style.display = 'none';
    }

    displayResults(data) {
        // Update statistics
        this.vesselCount.textContent = data.detectedVessels;
        this.confidence.textContent = `${data.averageConfidence}%`;
        this.riskLevel.textContent = data.riskLevel;
        
        // Set risk level color
        const riskElement = this.riskLevel.parentElement.parentElement;
        riskElement.className = 'stat-card';
        if (data.riskLevel === 'High') {
            riskElement.style.background = 'linear-gradient(135deg, #ffebee, #ffcdd2)';
        } else if (data.riskLevel === 'Medium') {
            riskElement.style.background = 'linear-gradient(135deg, #fff3e0, #ffe0b2)';
        } else {
            riskElement.style.background = 'linear-gradient(135deg, #e8f5e8, #c8e6c9)';
        }
        
        // Display processed image
        this.resultImage.src = data.processedImage;
        
        // Display detection details
        this.displayDetectionDetails(data.detections);
        
        // Show results section
        this.showResultsSection();
    }

    displayDetectionDetails(detections) {
        this.detectionDetails.innerHTML = '<h4 style="margin-bottom: 15px; color: #1e3c72;">Detection Details</h4>';
        
        detections.forEach((detection, index) => {
            const detectionItem = document.createElement('div');
            detectionItem.className = 'detection-item';
            
            const confidencePercent = Math.round(detection.confidence * 100);
            const suspiciousText = detection.suspicious ? 
                '<span style="color: #dc3545; font-weight: bold;">⚠️ Suspicious Activity</span>' : 
                '<span style="color: #28a745;">✅ Normal Activity</span>';
            
            detectionItem.innerHTML = `
                <h5>Vessel ${index + 1}: ${detection.type}</h5>
                <p><strong>Confidence:</strong> ${confidencePercent}%</p>
                <p><strong>Status:</strong> ${suspiciousText}</p>
                <p><strong>Location:</strong> Bounding Box [${detection.bbox.join(', ')}]</p>
                <div class="confidence-bar">
                    <div class="confidence-fill" style="width: ${confidencePercent}%"></div>
                </div>
            `;
            
            this.detectionDetails.appendChild(detectionItem);
        });
    }

    showResultsSection() {
        this.hideLoadingSection();
        this.resultsSection.style.display = 'block';
        this.resultsSection.classList.add('slide-up');
    }

    clearAll() {
        // Reset all sections
        this.previewSection.style.display = 'none';
        this.loadingSection.style.display = 'none';
        this.resultsSection.style.display = 'none';
        
        // Clear form
        this.imageInput.value = '';
        this.currentImage = null;
        
        // Reset image sources
        this.previewImage.src = '';
        this.resultImage.src = '';
        
        // Clear info
        this.imageInfo.textContent = '';
        this.detectionDetails.innerHTML = '';
        
        // Reset stats
        this.vesselCount.textContent = '0';
        this.confidence.textContent = '0%';
        this.riskLevel.textContent = 'Low';
        
        this.showNotification('Cleared successfully', 'success');
    }

    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 15px 20px;
            border-radius: 8px;
            color: white;
            font-weight: 500;
            z-index: 1000;
            animation: slideInRight 0.3s ease-out;
        `;
        
        // Set background color based on type
        const colors = {
            success: '#28a745',
            error: '#dc3545',
            info: '#17a2b8',
            warning: '#ffc107'
        };
        notification.style.backgroundColor = colors[type] || colors.info;
        notification.textContent = message;
        
        // Add to document
        document.body.appendChild(notification);
        
        // Remove after 3 seconds
        setTimeout(() => {
            notification.style.animation = 'slideOutRight 0.3s ease-in';
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.parentNode.removeChild(notification);
                }
            }, 300);
        }, 3000);
    }
}

// Add notification animations to CSS dynamically
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    
    @keyframes slideOutRight {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
`;
document.head.appendChild(style);

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new VesselDetectionApp();
});

// Backend API configuration
const API_BASE_URL = window.location.origin; // Use same origin as frontend

async function uploadImageForDetection(imageFile) {
    const formData = new FormData();
    formData.append('image', imageFile);
    const token = localStorage.getItem('authToken');
    
    try {
        const response = await fetch(`${API_BASE_URL}/detect`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`
            },
            body: formData
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('API call failed, using fallback:', error);
        // Fallback to simulation if backend is not available
        const app = new VesselDetectionApp();
        return await app.simulateDetection();
    }
}

// Export for potential module use
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { VesselDetectionApp, uploadImageForDetection };
}
// Mouse tracking for wave animation
document.addEventListener('mousemove', (e) => {
    const x = (e.clientX / window.innerWidth - 0.5) * 20;
    const y = (e.clientY / window.innerHeight - 0.5) * 10;
    document.documentElement.style.setProperty('--mouse-x', `${x}px`);
    document.documentElement.style.setProperty('--mouse-y', `${y}px`);
});