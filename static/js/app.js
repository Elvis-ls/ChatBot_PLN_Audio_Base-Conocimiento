// Variables globales
let mediaRecorder;
let audioChunks = [];
let isRecording = false;
let recordingTimeout = null;
let audioContext;
let mediaStream;

// Elementos del DOM
const chatMessages = document.getElementById('chat-messages');
const textInput = document.getElementById('text-input');
const sendButton = document.getElementById('send-button');
const voiceButton = document.getElementById('voice-button');
const typingIndicator = document.getElementById('typing-indicator');
const recordingStatus = document.getElementById('recording-status');
const statusText = document.getElementById('status-text');

// Inicialización
document.addEventListener('DOMContentLoaded', () => {
    checkServerStatus();
    setupEventListeners();
});

// Verificar estado del servidor
async function checkServerStatus() {
    try {
        const response = await fetch('/api/salud');
        const data = await response.json();
        
        if (data.estado === 'activo') {
            statusText.textContent = `Conectado - ${data.fragmentos_corpus} fragmentos`;
        }
    } catch (error) {
        statusText.textContent = 'Error de conexión';
        console.error('Error:', error);
    }
}

// Configurar event listeners
function setupEventListeners() {
    sendButton.addEventListener('click', sendTextMessage);
    
    textInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            sendTextMessage();
        }
    });
    
    voiceButton.addEventListener('click', toggleRecording);
}

// Enviar mensaje de texto
async function sendTextMessage() {
    const pregunta = textInput.value.trim();
    
    if (!pregunta) return;
    
    textInput.value = '';
    addMessage('user', pregunta);
    showTypingIndicator();
    
    try {
        const response = await fetch('/api/procesar_texto', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ pregunta })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            hideTypingIndicator();
            addMessage('bot', data.respuesta, data.audio_url, data.pregunta_procesada);
        } else {
            hideTypingIndicator();
            addMessage('bot', `Error: ${data.error}`);
        }
    } catch (error) {
        hideTypingIndicator();
        addMessage('bot', 'Error de conexión con el servidor.');
        console.error('Error:', error);
    }
}

// Grabar/detener grabación de voz
async function toggleRecording() {
    if (!isRecording) {
        startRecording();
    } else {
        stopRecording();
    }
}

// Iniciar grabación con WAV directo
async function startRecording() {
    try {
        // Solicitar acceso al micrófono
        mediaStream = await navigator.mediaDevices.getUserMedia({ 
            audio: {
                channelCount: 1,
                sampleRate: 16000,
                echoCancellation: true,
                noiseSuppression: true,
                autoGainControl: true
            }
        });
        
        // Crear contexto de audio
        audioContext = new (window.AudioContext || window.webkitAudioContext)({
            sampleRate: 16000
        });
        
        const source = audioContext.createMediaStreamSource(mediaStream);
        const processor = audioContext.createScriptProcessor(4096, 1, 1);
        
        audioChunks = [];
        
        processor.onaudioprocess = (e) => {
            const inputData = e.inputBuffer.getChannelData(0);
            // Convertir Float32Array a Int16Array
            const int16Data = new Int16Array(inputData.length);
            for (let i = 0; i < inputData.length; i++) {
                const s = Math.max(-1, Math.min(1, inputData[i]));
                int16Data[i] = s < 0 ? s * 0x8000 : s * 0x7FFF;
            }
            audioChunks.push(int16Data);
        };
        
        source.connect(processor);
        processor.connect(audioContext.destination);
        
        isRecording = true;
        
        // Actualizar UI
        voiceButton.classList.add('recording');
        recordingStatus.style.display = 'flex';
        recordingStatus.innerHTML = '<span class="recording-dot"></span>Grabando... (haz clic para detener)';
        
        // Auto-detener después de 10 segundos
        recordingTimeout = setTimeout(() => {
            if (isRecording) {
                stopRecording();
            }
        }, 10000);
        
    } catch (error) {
        console.error('Error al acceder al micrófono:', error);
        alert('No se pudo acceder al micrófono. Verifica los permisos.');
    }
}

// Detener grabación
function stopRecording() {
    if (!isRecording) return;
    
    isRecording = false;
    
    if (recordingTimeout) {
        clearTimeout(recordingTimeout);
        recordingTimeout = null;
    }
    
    // Detener el stream
    if (mediaStream) {
        mediaStream.getTracks().forEach(track => track.stop());
    }
    
    // Cerrar contexto de audio
    if (audioContext) {
        audioContext.close();
    }
    
    // Actualizar UI
    voiceButton.classList.remove('recording');
    recordingStatus.style.display = 'none';
    
    // Procesar audio grabado
    if (audioChunks.length > 0) {
        processAudioChunks();
    } else {
        addMessage('bot', 'No se grabó audio. Intenta de nuevo.');
    }
}

// Procesar chunks de audio y enviar
async function processAudioChunks() {
    try {
        // Combinar todos los chunks
        let totalLength = 0;
        audioChunks.forEach(chunk => {
            totalLength += chunk.length;
        });
        
        const combinedData = new Int16Array(totalLength);
        let offset = 0;
        audioChunks.forEach(chunk => {
            combinedData.set(chunk, offset);
            offset += chunk.length;
        });
        
        console.log(`Audio procesado: ${combinedData.length} muestras (${(combinedData.length / 16000).toFixed(2)}s)`);
        
        // Verificar que hay suficiente audio
        if (combinedData.length < 16000) { // Menos de 1 segundo
            addMessage('bot', 'Audio muy corto. Graba al menos 2-3 segundos.');
            return;
        }
        
        // Crear WAV blob
        const wavBlob = createWavBlob(combinedData, 16000);
        
        console.log(`WAV blob creado: ${wavBlob.size} bytes`);
        
        await sendVoiceMessage(wavBlob);
        
    } catch (error) {
        console.error('Error procesando audio:', error);
        addMessage('bot', 'Error al procesar el audio.');
    }
}

// Crear archivo WAV desde datos PCM
function createWavBlob(samples, sampleRate) {
    const buffer = new ArrayBuffer(44 + samples.length * 2);
    const view = new DataView(buffer);
    
    // WAV header
    writeString(view, 0, 'RIFF');
    view.setUint32(4, 36 + samples.length * 2, true);
    writeString(view, 8, 'WAVE');
    writeString(view, 12, 'fmt ');
    view.setUint32(16, 16, true); // fmt chunk size
    view.setUint16(20, 1, true); // PCM
    view.setUint16(22, 1, true); // mono
    view.setUint32(24, sampleRate, true);
    view.setUint32(28, sampleRate * 2, true); // byte rate
    view.setUint16(32, 2, true); // block align
    view.setUint16(34, 16, true); // bits per sample
    writeString(view, 36, 'data');
    view.setUint32(40, samples.length * 2, true);
    
    // PCM data
    let offset = 44;
    for (let i = 0; i < samples.length; i++) {
        view.setInt16(offset, samples[i], true);
        offset += 2;
    }
    
    return new Blob([buffer], { type: 'audio/wav' });
}

function writeString(view, offset, string) {
    for (let i = 0; i < string.length; i++) {
        view.setUint8(offset + i, string.charCodeAt(i));
    }
}

// Enviar mensaje de voz
async function sendVoiceMessage(audioBlob) {
    addMessage('user', '🎤 Mensaje de voz (procesando...)');
    showTypingIndicator();
    
    try {
        const formData = new FormData();
        formData.append('audio', audioBlob, 'audio.wav');
        
        const response = await fetch('/api/procesar_voz', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            updateLastUserMessage(data.pregunta);
            hideTypingIndicator();
            addMessage('bot', data.respuesta, data.audio_url, data.pregunta_procesada);
        } else {
            hideTypingIndicator();
            addMessage('bot', `Error: ${data.error}`);
        }
    } catch (error) {
        hideTypingIndicator();
        addMessage('bot', 'Error al procesar el audio. Intenta de nuevo.');
        console.error('Error:', error);
    }
}

// Agregar mensaje al chat
function addMessage(type, text, audioUrl = null, procesedText = null) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}-message`;
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    
    const textP = document.createElement('p');
    textP.textContent = text;
    contentDiv.appendChild(textP);
    
    if (type === 'bot' && procesedText) {
        const processedP = document.createElement('p');
        processedP.innerHTML = `<em>Procesado: ${procesedText}</em>`;
        contentDiv.appendChild(processedP);
    }
    
    if (audioUrl) {
        const audioDiv = document.createElement('div');
        audioDiv.className = 'audio-player';
        audioDiv.innerHTML = `
            <audio controls autoplay>
                <source src="${audioUrl}" type="audio/mpeg">
                Tu navegador no soporta audio.
            </audio>
        `;
        contentDiv.appendChild(audioDiv);
    }
    
    messageDiv.appendChild(contentDiv);
    
    const timeDiv = document.createElement('div');
    timeDiv.className = 'message-time';
    timeDiv.textContent = new Date().toLocaleTimeString('es-ES', { 
        hour: '2-digit', 
        minute: '2-digit' 
    });
    messageDiv.appendChild(timeDiv);
    
    chatMessages.appendChild(messageDiv);
    scrollToBottom();
}

// Actualizar último mensaje del usuario
function updateLastUserMessage(transcription) {
    const userMessages = document.querySelectorAll('.user-message');
    if (userMessages.length > 0) {
        const lastMessage = userMessages[userMessages.length - 1];
        const textElement = lastMessage.querySelector('p');
        if (textElement) {
            textElement.textContent = transcription;
        }
    }
}

// Mostrar indicador de escritura
function showTypingIndicator() {
    typingIndicator.style.display = 'flex';
    scrollToBottom();
}

// Ocultar indicador de escritura
function hideTypingIndicator() {
    typingIndicator.style.display = 'none';
}

// Scroll al final del chat
function scrollToBottom() {
    const chatContainer = document.getElementById('chat-container');
    chatContainer.scrollTop = chatContainer.scrollHeight;
}