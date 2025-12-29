/**
 * Speak-to-DOCX Main JavaScript
 * Handles file upload, drag-drop, and state management
 */

// State Management
const State = {
    IDLE: 'idle',
    FILE_SELECTED: 'file_selected',
    PROCESSING: 'processing',
    SUCCESS: 'success',
    ERROR: 'error'
};

let currentState = State.IDLE;
let selectedFile = null;

// DOM Elements
const uploadSection = document.getElementById('uploadSection');
const uploadZone = document.getElementById('uploadZone');
const fileInput = document.getElementById('fileInput');
const fileInfo = document.getElementById('fileInfo');
const fileName = document.getElementById('fileName');
const fileSize = document.getElementById('fileSize');
const removeFileBtn = document.getElementById('removeFile');
const convertBtn = document.getElementById('convertBtn');

const processingSection = document.getElementById('processingSection');
const step1 = document.getElementById('step1');
const step2 = document.getElementById('step2');
const step3 = document.getElementById('step3');

const successSection = document.getElementById('successSection');
const resultLanguage = document.getElementById('resultLanguage');
const resultSegments = document.getElementById('resultSegments');
const previewText = document.getElementById('previewText');
const downloadBtn = document.getElementById('downloadBtn');
const newFileBtn = document.getElementById('newFileBtn');

const errorSection = document.getElementById('errorSection');
const errorMessage = document.getElementById('errorMessage');
const retryBtn = document.getElementById('retryBtn');

// Utility Functions
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function getLanguageName(code) {
    const languages = {
        'tr': 'Türkçe',
        'en': 'İngilizce',
        'de': 'Almanca',
        'fr': 'Fransızca',
        'es': 'İspanyolca',
        'it': 'İtalyanca',
        'pt': 'Portekizce',
        'ru': 'Rusça',
        'ja': 'Japonca',
        'ko': 'Korece',
        'zh': 'Çince',
        'ar': 'Arapça'
    };
    return languages[code] || code.toUpperCase();
}

// State Transition Functions
function setState(newState) {
    currentState = newState;

    // Hide all sections
    uploadSection.classList.add('hidden');
    processingSection.classList.add('hidden');
    successSection.classList.add('hidden');
    errorSection.classList.add('hidden');

    // Show relevant section
    switch (newState) {
        case State.IDLE:
        case State.FILE_SELECTED:
            uploadSection.classList.remove('hidden');
            break;
        case State.PROCESSING:
            processingSection.classList.remove('hidden');
            break;
        case State.SUCCESS:
            successSection.classList.remove('hidden');
            break;
        case State.ERROR:
            errorSection.classList.remove('hidden');
            break;
    }
}

function updateFileInfo(file) {
    selectedFile = file;
    fileName.textContent = file.name;
    fileSize.textContent = formatFileSize(file.size);
    fileInfo.classList.add('visible');
    convertBtn.disabled = false;
    setState(State.FILE_SELECTED);
}

function clearFile() {
    selectedFile = null;
    fileInput.value = '';
    fileInfo.classList.remove('visible');
    convertBtn.disabled = true;
    setState(State.IDLE);
}

function updateProcessingStep(stepNum) {
    [step1, step2, step3].forEach((step, index) => {
        step.classList.remove('active', 'completed');
        if (index + 1 < stepNum) {
            step.classList.add('completed');
        } else if (index + 1 === stepNum) {
            step.classList.add('active');
        }
    });
}

// Upload Handler
async function handleUpload() {
    if (!selectedFile) return;

    setState(State.PROCESSING);
    updateProcessingStep(1);

    const formData = new FormData();
    formData.append('audio', selectedFile);

    try {
        // Simulate step progression for better UX
        setTimeout(() => updateProcessingStep(2), 500);

        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Bilinmeyen bir hata oluştu');
        }

        updateProcessingStep(3);

        // Short delay before showing success
        setTimeout(() => {
            // Update success section with results
            resultLanguage.textContent = getLanguageName(data.language);
            resultSegments.textContent = data.segment_count;
            previewText.textContent = data.text_preview || 'Önizleme mevcut değil.';
            downloadBtn.href = data.download_url;

            setState(State.SUCCESS);
        }, 500);

    } catch (error) {
        errorMessage.textContent = error.message;
        setState(State.ERROR);
    }
}

// Event Listeners
// Upload Zone Click
uploadZone.addEventListener('click', () => {
    fileInput.click();
});

// File Input Change
fileInput.addEventListener('change', (e) => {
    if (e.target.files && e.target.files[0]) {
        updateFileInfo(e.target.files[0]);
    }
});

// Drag and Drop
uploadZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadZone.classList.add('drag-over');
});

uploadZone.addEventListener('dragleave', (e) => {
    e.preventDefault();
    uploadZone.classList.remove('drag-over');
});

uploadZone.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadZone.classList.remove('drag-over');

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
        const file = e.dataTransfer.files[0];

        // Validate file type
        const allowedTypes = ['audio/mpeg', 'audio/wav', 'audio/mp4', 'audio/ogg', 'audio/flac', 'audio/webm', 'video/mp4', 'audio/x-m4a'];
        const allowedExtensions = ['mp3', 'wav', 'm4a', 'ogg', 'flac', 'webm', 'mp4', 'mpeg', 'mpga'];
        const ext = file.name.split('.').pop().toLowerCase();

        if (allowedTypes.includes(file.type) || allowedExtensions.includes(ext)) {
            updateFileInfo(file);
        } else {
            errorMessage.textContent = 'Desteklenmeyen dosya formatı. Lütfen ses dosyası yükleyin.';
            setState(State.ERROR);
        }
    }
});

// Remove File Button
removeFileBtn.addEventListener('click', (e) => {
    e.stopPropagation();
    clearFile();
});

// Convert Button
convertBtn.addEventListener('click', handleUpload);

// New File Button
newFileBtn.addEventListener('click', () => {
    clearFile();
    setState(State.IDLE);
});

// Retry Button
retryBtn.addEventListener('click', () => {
    clearFile();
    setState(State.IDLE);
});

// Keyboard Support
document.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && currentState === State.FILE_SELECTED) {
        handleUpload();
    }
});

// Initialize
setState(State.IDLE);
