// Voice Chat with Azure OpenAI Realtime API - Inline mode
class VoiceChat {
    constructor() {
        this.ws = null;
        this.audioContext = null;
        this.isRecording = false;
        this.scriptProcessor = null;
        this.stream = null;
        this.messageInput = document.getElementById('messageInput');
        this.originalPlaceholder = this.messageInput.placeholder;
        
        this.setupEventListeners();
    }
    
    setupEventListeners() {
        const voiceBtn = document.getElementById('voiceBtn');
        voiceBtn.addEventListener('click', () => {
            if (this.isRecording) {
                this.stopRecording();
            } else {
                this.startRecording();
            }
        });
    }
    
    updateStatus(message, isError = false) {
        this.messageInput.placeholder = message;
        this.messageInput.style.borderColor = isError ? '#d32f2f' : '#F8017B';
    }
    
    updateVoiceButton(isActive) {
        const voiceBtn = document.getElementById('voiceBtn');
        if (isActive) {
            voiceBtn.style.background = 'rgba(248, 1, 123, 0.9)';
            voiceBtn.innerHTML = '⏹️';
        } else {
            voiceBtn.style.background = 'rgba(255, 255, 255, 0.2)';
            voiceBtn.innerHTML = '🎤';
        }
    }
    
    async startRecording() {
        try {
            this.updateStatus('🎤 Łączenie...');
            this.updateVoiceButton(true);
            
            // Connect to backend WebSocket
            const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
            const wsUrl = `${protocol}//${window.location.host}/realtime`;
            
            console.log('Connecting to:', wsUrl);
            this.ws = new WebSocket(wsUrl);
            
            this.ws.onopen = async () => {
                console.log('WebSocket connected');
                this.updateStatus('🎤 Uzyskiwanie dostępu do mikrofonu...');
                
                try {
                    // Get microphone access
                    this.stream = await navigator.mediaDevices.getUserMedia({ 
                        audio: {
                            channelCount: 1,
                            sampleRate: 24000,
                            echoCancellation: true,
                            noiseSuppression: true
                        } 
                    });
                    
                    console.log('Microphone access granted');
                    
                    // Setup audio context for processing
                    this.audioContext = new AudioContext({ sampleRate: 24000 });
                    const source = this.audioContext.createMediaStreamSource(this.stream);
                    
                    // Create ScriptProcessor for raw audio data
                    this.scriptProcessor = this.audioContext.createScriptProcessor(4096, 1, 1);
                    source.connect(this.scriptProcessor);
                    this.scriptProcessor.connect(this.audioContext.destination);
                    
                    this.scriptProcessor.onaudioprocess = (audioProcessingEvent) => {
                        if (!this.isRecording || !this.ws || this.ws.readyState !== WebSocket.OPEN) return;
                        
                        const inputBuffer = audioProcessingEvent.inputBuffer;
                        const inputData = inputBuffer.getChannelData(0); // mono
                        
                        // Convert float32 to int16 (PCM16)
                        const pcm16 = new Int16Array(inputData.length);
                        for (let i = 0; i < inputData.length; i++) {
                            const s = Math.max(-1, Math.min(1, inputData[i]));
                            pcm16[i] = s < 0 ? s * 0x8000 : s * 0x7FFF;
                        }
                        
                        // Convert to base64
                        const base64Audio = this.arrayBufferToBase64(pcm16.buffer);
                        
                        // Send to backend
                        this.ws.send(JSON.stringify({
                            type: 'audio',
                            audio: base64Audio
                        }));
                    };
                    
                    this.isRecording = true;
                    this.updateStatus('🎤 Mów teraz... (kliknij aby zakończyć)');
                    console.log('Recording started');
                    
                } catch (micError) {
                    console.error('Microphone error:', micError);
                    this.updateStatus('Błąd: ' + micError.message, true);
                    this.updateVoiceButton(false);
                    if (this.ws) this.ws.close();
                }
            };
            
            this.ws.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data);
                    
                    if (data.type === 'ready') {
                        this.updateStatus('🎤 Mów teraz... (kliknij aby zakończyć)');
                    } else if (data.type === 'transcript') {
                        // User transcript - wstaw do pola i wyślij
                        console.log('Transcript received:', data.text);
                        this.messageInput.value = data.text;
                        
                        // Zatrzymaj nagrywanie
                        this.stopRecording();
                        
                        // Wyślij wiadomość
                        const sendBtn = document.getElementById('sendBtn');
                        setTimeout(() => sendBtn.click(), 100);
                        
                    } else if (data.type === 'error') {
                        console.error('Error from server:', data.message);
                        this.updateStatus('Błąd: ' + data.message, true);
                        this.stopRecording();
                    }
                } catch (e) {
                    console.error('Error parsing message:', e);
                }
            };
            
            this.ws.onerror = (error) => {
                console.error('WebSocket error:', error);
                this.updateStatus('Błąd połączenia', true);
                this.stopRecording();
            };
            
            this.ws.onclose = () => {
                console.log('WebSocket closed');
                if (this.isRecording) {
                    this.stopRecording();
                }
            };
            
        } catch (error) {
            console.error('Error starting recording:', error);
            this.updateStatus('Błąd: ' + error.message, true);
            this.updateVoiceButton(false);
        }
    }
    
    stopRecording() {
        console.log('Stopping recording');
        
        if (this.scriptProcessor) {
            this.scriptProcessor.disconnect();
            this.scriptProcessor = null;
        }
        
        if (this.stream) {
            this.stream.getTracks().forEach(track => track.stop());
            this.stream = null;
        }
        
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.close();
        }
        this.ws = null;
        
        if (this.audioContext) {
            this.audioContext.close();
            this.audioContext = null;
        }
        
        this.isRecording = false;
        this.messageInput.placeholder = this.originalPlaceholder;
        this.messageInput.style.borderColor = '';
        this.updateVoiceButton(false);
    }
    
    arrayBufferToBase64(buffer) {
        let binary = '';
        const bytes = new Uint8Array(buffer);
        const len = bytes.byteLength;
        for (let i = 0; i < len; i++) {
            binary += String.fromCharCode(bytes[i]);
        }
        return window.btoa(binary);
    }
}

// Initialize when page loads
document.addEventListener('DOMContentLoaded', () => {
    new VoiceChat();
});
