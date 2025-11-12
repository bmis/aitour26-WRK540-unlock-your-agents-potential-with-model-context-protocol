/**
 * Avatar Chat Integration
 * Manages Azure VoiceLive Avatar mode with voice + video
 */

class AvatarChat {
    constructor() {
        this.ws = null;
        this.isActive = false;
        this.audioContext = null;
        this.scriptProcessor = null;
        this.mediaStream = null;
        
        // UI elements
        this.avatarBtn = document.getElementById('avatarBtn');
        this.avatarContainer = document.getElementById('avatarContainer');
        this.avatarVideo = document.getElementById('avatarVideo');
        this.closeAvatarBtn = document.getElementById('closeAvatarBtn');
        this.messageInput = document.getElementById('messageInput');
        this.sendBtn = document.getElementById('sendBtn');
        
        this.setupEventListeners();
    }
    
    setupEventListeners() {
        if (this.avatarBtn) {
            this.avatarBtn.addEventListener('click', () => this.toggleAvatar());
        }
        
        if (this.closeAvatarBtn) {
            this.closeAvatarBtn.addEventListener('click', () => this.stopAvatar());
        }
    }
    
    async toggleAvatar() {
        if (this.isActive) {
            await this.stopAvatar();
        } else {
            await this.startAvatar();
        }
    }
    
    async startAvatar() {
        console.log('[Avatar] Starting avatar chat...');
        
        try {
            // Show avatar container
            this.avatarContainer.style.display = 'block';
            
            // Connect to VoiceLive WebSocket (avatar mode)
            const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
            const wsUrl = `${protocol}//${window.location.host}/voicelive/avatar`;
            
            this.ws = new WebSocket(wsUrl);
            
            this.ws.onopen = async () => {
                console.log('[Avatar] WebSocket connected');
                this.isActive = true;
                this.updateAvatarButton();
                
                // Start audio capture
                await this.startAudioCapture();
            };
            
            this.ws.onmessage = (event) => {
                this.handleMessage(JSON.parse(event.data));
            };
            
            this.ws.onerror = (error) => {
                console.error('[Avatar] WebSocket error:', error);
                this.updateStatus('Błąd połączenia');
            };
            
            this.ws.onclose = () => {
                console.log('[Avatar] WebSocket closed');
                this.stopAvatar();
            };
            
        } catch (error) {
            console.error('[Avatar] Failed to start:', error);
            this.updateStatus('Błąd uruchomienia avatara');
            this.avatarContainer.style.display = 'none';
        }
    }
    
    async stopAvatar() {
        console.log('[Avatar] Stopping avatar chat...');
        
        this.isActive = false;
        
        // Stop audio capture
        if (this.mediaStream) {
            this.mediaStream.getTracks().forEach(track => track.stop());
            this.mediaStream = null;
        }
        
        if (this.scriptProcessor) {
            this.scriptProcessor.disconnect();
            this.scriptProcessor = null;
        }
        
        if (this.audioContext) {
            await this.audioContext.close();
            this.audioContext = null;
        }
        
        // Close WebSocket
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.close();
        }
        this.ws = null;
        
        // Hide avatar container
        this.avatarContainer.style.display = 'none';
        
        // Stop video
        if (this.avatarVideo.srcObject) {
            const tracks = this.avatarVideo.srcObject.getTracks();
            tracks.forEach(track => track.stop());
            this.avatarVideo.srcObject = null;
        }
        
        this.updateAvatarButton();
        this.updateStatus('');
    }
    
    async startAudioCapture() {
        try {
            console.log('[Avatar] Starting audio capture...');
            
            // Get microphone access
            this.mediaStream = await navigator.mediaDevices.getUserMedia({ 
                audio: {
                    channelCount: 1,
                    sampleRate: 24000,
                    echoCancellation: true,
                    noiseSuppression: true
                } 
            });
            
            // Create audio context for PCM16 conversion
            this.audioContext = new (window.AudioContext || window.webkitAudioContext)({ 
                sampleRate: 24000 
            });
            
            const source = this.audioContext.createMediaStreamSource(this.mediaStream);
            
            // Use ScriptProcessor for PCM16 conversion
            this.scriptProcessor = this.audioContext.createScriptProcessor(4096, 1, 1);
            
            this.scriptProcessor.onaudioprocess = (e) => {
                if (!this.isActive || !this.ws || this.ws.readyState !== WebSocket.OPEN) {
                    return;
                }
                
                // Convert Float32 to Int16 PCM
                const inputData = e.inputBuffer.getChannelData(0);
                const pcm16 = new Int16Array(inputData.length);
                
                for (let i = 0; i < inputData.length; i++) {
                    const s = Math.max(-1, Math.min(1, inputData[i]));
                    pcm16[i] = s < 0 ? s * 0x8000 : s * 0x7FFF;
                }
                
                // Encode to base64
                const base64Audio = btoa(String.fromCharCode(...new Uint8Array(pcm16.buffer)));
                
                // Send to server
                this.ws.send(JSON.stringify({
                    type: 'audio',
                    audio: base64Audio
                }));
            };
            
            source.connect(this.scriptProcessor);
            this.scriptProcessor.connect(this.audioContext.destination);
            
            console.log('[Avatar] Audio capture started');
            this.updateStatus('Nasłuchuję...');
            
        } catch (error) {
            console.error('[Avatar] Failed to start audio:', error);
            this.updateStatus('Błąd dostępu do mikrofonu');
            throw error;
        }
    }
    
    handleMessage(message) {
        console.log('[Avatar] Message:', message.type);
        
        switch(message.type) {
            case 'session.updated':
                console.log('[Avatar] Session ready:', message.session_id);
                this.updateStatus('Avatar gotowy');
                break;
                
            case 'speech.started':
                console.log('[Avatar] User speaking');
                this.updateStatus('Słucham...');
                break;
                
            case 'speech.stopped':
                console.log('[Avatar] User stopped');
                this.updateStatus('Przetwarzam...');
                break;
                
            case 'response.created':
                console.log('[Avatar] Response started');
                this.updateStatus('Avatar odpowiada...');
                break;
                
            case 'audio.delta':
                // Audio chunk - play it
                this.playAudio(message.audio);
                break;
                
            case 'video.delta':
                // Video frame from avatar
                this.displayVideoFrame(message.video);
                break;
                
            case 'audio.done':
                console.log('[Avatar] Audio done');
                this.updateStatus('Nasłuchuję...');
                break;
                
            case 'transcript.delta':
                // Transcript of response
                console.log('[Avatar] Transcript:', message.text);
                break;
                
            case 'transcript.done':
                // Full transcript
                console.log('[Avatar] Full transcript:', message.text);
                // Optionally add to chat
                if (message.text) {
                    this.addToChat(message.text);
                }
                break;
                
            case 'response.done':
                console.log('[Avatar] Response complete');
                this.updateStatus('Nasłuchuję...');
                break;
                
            case 'error':
                console.error('[Avatar] Error:', message.message);
                this.updateStatus(`Błąd: ${message.message}`);
                break;
        }
    }
    
    playAudio(base64Audio) {
        // Decode base64 to PCM16
        const binaryString = atob(base64Audio);
        const bytes = new Uint8Array(binaryString.length);
        for (let i = 0; i < binaryString.length; i++) {
            bytes[i] = binaryString.charCodeAt(i);
        }
        
        // Convert PCM16 to Float32 for Web Audio API
        const pcm16 = new Int16Array(bytes.buffer);
        const float32 = new Float32Array(pcm16.length);
        for (let i = 0; i < pcm16.length; i++) {
            float32[i] = pcm16[i] / (pcm16[i] < 0 ? 0x8000 : 0x7FFF);
        }
        
        // Create audio buffer and play
        if (!this.audioContext) {
            this.audioContext = new (window.AudioContext || window.webkitAudioContext)({ 
                sampleRate: 24000 
            });
        }
        
        const audioBuffer = this.audioContext.createBuffer(1, float32.length, 24000);
        audioBuffer.getChannelData(0).set(float32);
        
        const source = this.audioContext.createBufferSource();
        source.buffer = audioBuffer;
        source.connect(this.audioContext.destination);
        source.start();
    }
    
    displayVideoFrame(base64Video) {
        // This is a simplified placeholder
        // Real implementation would need proper video stream handling
        // VoiceLive SDK might provide video stream differently
        
        console.log('[Avatar] Video frame received (not yet implemented)');
        
        // TODO: Implement proper video rendering
        // Options:
        // 1. WebRTC video stream (most likely)
        // 2. Base64 image frames (less efficient)
        // 3. MediaSource Extensions
    }
    
    addToChat(text) {
        // Add avatar response to chat history
        if (this.messageInput && this.sendBtn) {
            // Just log for now - could add to chat UI
            console.log('[Avatar] Would add to chat:', text);
        }
    }
    
    updateAvatarButton() {
        if (this.avatarBtn) {
            this.avatarBtn.textContent = this.isActive ? '⏹️' : '👤';
            this.avatarBtn.title = this.isActive ? 'Zatrzymaj avatar' : 'Avatar głosowy';
        }
    }
    
    updateStatus(message) {
        if (this.messageInput) {
            if (message) {
                this.messageInput.placeholder = message;
            } else {
                this.messageInput.placeholder = 'Wpisz wiadomość...';
            }
        }
    }
}

// Initialize when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        window.avatarChat = new AvatarChat();
    });
} else {
    window.avatarChat = new AvatarChat();
}
