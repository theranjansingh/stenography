// Configuration
const API_URL = 'http://localhost:5000/api';

// DOM Elements
const tabButtons = document.querySelectorAll('.tab-button');
const tabContents = document.querySelectorAll('.tab-content');

const imageInput = document.getElementById('imageInput');
const imagePreview = document.getElementById('imagePreview');
const secretMessage = document.getElementById('secretMessage');
const charCount = document.getElementById('charCount');
const encryptionKey = document.getElementById('encryptionKey');
const embeddingMethod = document.getElementById('embeddingMethod');
const embedButton = document.getElementById('embedButton');
const downloadButton = document.getElementById('downloadButton');

const imageInputExtract = document.getElementById('imageInputExtract');
const imagePreviewExtract = document.getElementById('imagePreviewExtract');
const decryptionKey = document.getElementById('decryptionKey');
const extractButton = document.getElementById('extractButton');
const extractedMessageContainer = document.getElementById('extractedMessageContainer');
const extractedMessage = document.getElementById('extractedMessage');
const copyButton = document.getElementById('copyButton');

const authMessage = document.getElementById('authMessage');
const registerUsername = document.getElementById('registerUsername');
const registerEmail = document.getElementById('registerEmail');
const registerPassword = document.getElementById('registerPassword');
const registerButton = document.getElementById('registerButton');
const loginUsername = document.getElementById('loginUsername');
const loginPassword = document.getElementById('loginPassword');
const loginButton = document.getElementById('loginButton');
const logoutButton = document.getElementById('logoutButton');
const historyContainer = document.getElementById('historyContainer');
const historyList = document.getElementById('historyList');
const loginPage = document.getElementById('loginPage');
const dashboardPage = document.getElementById('dashboardPage');

let currentImageFile = null;
let currentImageFileExtract = null;

function activateTab(tabName) {
    tabButtons.forEach(btn => btn.classList.toggle('active', btn.dataset.tab === tabName));
    tabContents.forEach(content => content.classList.toggle('active', content.id === tabName));
}

function showLoginPage() {
    loginPage.classList.add('active');
    dashboardPage.classList.remove('active');
}

function showDashboardPage() {
    dashboardPage.classList.add('active');
    loginPage.classList.remove('active');
    activateTab('account');
}

// Tab switching
tabButtons.forEach(button => {
    button.addEventListener('click', (e) => {
        const tabName = e.target.dataset.tab;
        const token = localStorage.getItem('authToken');

        if (!token) {
            showAlert('Please login first to access the app.', 'info');
            showLoginPage();
            return;
        }

        activateTab(tabName);
    });
});

// Image upload for embedding
imageInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (file) {
        currentImageFile = file;
        const reader = new FileReader();
        reader.onload = (event) => {
            imagePreview.innerHTML = `<img src="${event.target.result}" alt="Selected image">`;
            imagePreview.classList.add('active');
            
            // Get image info
            getImageInfo(file);
        };
        reader.readAsDataURL(file);
    }
});

// Image upload for extraction
imageInputExtract.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (file) {
        currentImageFileExtract = file;
        const reader = new FileReader();
        reader.onload = (event) => {
            imagePreviewExtract.innerHTML = `<img src="${event.target.result}" alt="Selected image">`;
            imagePreviewExtract.classList.add('active');
        };
        reader.readAsDataURL(file);
    }
});

// Character counter
secretMessage.addEventListener('input', (e) => {
    charCount.textContent = `${e.target.value.length} characters`;
});

registerButton.addEventListener('click', (e) => {
    e.preventDefault();
    registerUser();
});

loginButton.addEventListener('click', (e) => {
    e.preventDefault();
    loginUser();
});

logoutButton.addEventListener('click', (e) => {
    e.preventDefault();
    logoutUser();
});

// Utility functions for API calls
function getAuthHeaders() {
    const token = localStorage.getItem('authToken');
    return token ? { 'Authorization': `Bearer ${token}` } : {};
}

function updateAuthUI(isLoggedIn = false, username = null) {
    if (isLoggedIn) {
        authMessage.textContent = `Logged in as ${username || 'user'}`;
        logoutButton.style.display = 'inline-block';
        historyContainer.style.display = 'block';
        fetchHistory();
    } else {
        authMessage.textContent = 'Not logged in.';
        logoutButton.style.display = 'none';
        historyContainer.style.display = 'none';
        historyList.innerHTML = '';
    }
}

async function getImageInfo(file) {
    try {
        const formData = new FormData();
        formData.append('image', file);
        
        const response = await fetch(`${API_URL}/image-info`, {
            method: 'POST',
            headers: getAuthHeaders(),
            body: formData
        });
        
        const data = await response.json();
        if (response.ok) {
            const capacity = data.capacity.lsb_kb > 1024 
                ? `${(data.capacity.lsb_mb).toFixed(2)} MB`
                : `${(data.capacity.lsb_kb).toFixed(2)} KB`;
            console.log(`Image capacity: ${capacity}`);
        }
    } catch (error) {
        console.error('Error getting image info:', error);
    }
}

async function embedViaAPI(file, message, key, method) {
    const formData = new FormData();
    formData.append('image', file);
    formData.append('message', message);
    if (key) formData.append('key', key);
    formData.append('method', method);
    
    const response = await fetch(`${API_URL}/embed`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: formData
    });
    
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || 'Failed to embed message');
    }
    
    return await response.blob();
}

async function extractViaAPI(file, key, method) {
    const formData = new FormData();
    formData.append('image', file);
    if (key) formData.append('key', key);
    formData.append('method', method);
    
    const response = await fetch(`${API_URL}/extract`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: formData
    });
    
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || 'Failed to extract message');
    }
    
    return await response.json();
}

async function registerUser() {
    try {
        const response = await fetch(`${API_URL}/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                username: registerUsername.value.trim(),
                email: registerEmail.value.trim(),
                password: registerPassword.value
            })
        });

        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || 'Registration failed');
        }

        localStorage.setItem('authToken', data.token);
        updateAuthUI(true, data.username);
        showDashboardPage();
        showAlert('Registration successful! You are now logged in.', 'success');
    } catch (error) {
        showAlert(error.message, 'error');
    }
}

async function loginUser() {
    try {
        const response = await fetch(`${API_URL}/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                username: loginUsername.value.trim(),
                password: loginPassword.value
            })
        });

        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || 'Login failed');
        }

        localStorage.setItem('authToken', data.token);
        updateAuthUI(true, data.username);
        showDashboardPage();
        showAlert('Login successful!', 'success');
    } catch (error) {
        showAlert(error.message, 'error');
    }
}

function logoutUser() {
    localStorage.removeItem('authToken');
    updateAuthUI(false);
    showLoginPage();
    showAlert('Logged out successfully.', 'success');
}

async function fetchHistory() {
    const token = localStorage.getItem('authToken');
    if (!token) {
        historyList.innerHTML = '<p>Please login to see history.</p>';
        return;
    }

    try {
        const response = await fetch(`${API_URL}/history`, {
            method: 'GET',
            headers: getAuthHeaders()
        });
        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || 'Failed to load history');
        }

        if (!data.history.length) {
            historyList.innerHTML = '<p>No operations recorded yet.</p>';
            return;
        }

        historyList.innerHTML = data.history.map(op => `
            <div class="message-box" style="margin-bottom: 12px; padding: 14px;">
                <strong>${op.action.toUpperCase()}</strong> - ${op.method.toUpperCase()}<br />
                <em>${op.filename}</em> | ${op.dimensions || 'N/A'} | ${op.file_size_kb ? op.file_size_kb.toFixed(2) + ' KB' : 'Unknown'}<br />
                <small>${op.created_at}</small><br />
                <span>${op.message_preview ? op.message_preview : 'No preview available'}</span><br />
                <span>Status: ${op.status}${op.error ? ' - ' + op.error : ''}</span>
            </div>
        `).join('');
    } catch (error) {
        historyList.innerHTML = `<p>${error.message}</p>`;
    }
}


// Embed button click handler
embedButton.addEventListener('click', async () => {
    if (!currentImageFile) {
        showAlert('Please select an image', 'error');
        return;
    }
    
    if (!secretMessage.value.trim()) {
        showAlert('Please enter a message', 'error');
        return;
    }
    
    try {
        embedButton.disabled = true;
        embedButton.innerHTML = '<span>Processing...</span><span class="loading"></span>';
        
        const imageBlob = await embedViaAPI(
            currentImageFile,
            secretMessage.value,
            encryptionKey.value,
            embeddingMethod.value
        );
        
        // Store blob for download
        window.embeddedImageBlob = imageBlob;
        downloadButton.disabled = false;
        showAlert('Message embedded successfully!', 'success');
    } catch (error) {
        showAlert(error.message, 'error');
    } finally {
        embedButton.disabled = false;
        embedButton.innerHTML = 'Embed Message';
    }
});

// Download button click handler
downloadButton.addEventListener('click', () => {
    if (!window.embeddedImageBlob) return;
    
    const url = URL.createObjectURL(window.embeddedImageBlob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'steganography_image.png';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
});

// Extract button click handler
extractButton.addEventListener('click', async () => {
    if (!currentImageFileExtract) {
        showAlert('Please select an image', 'error');
        return;
    }
    
    try {
        extractButton.disabled = true;
        extractButton.innerHTML = '<span>Processing...</span><span class="loading"></span>';
        
        const result = await extractViaAPI(
            currentImageFileExtract,
            decryptionKey.value,
            embeddingMethod.value
        );
        
        extractedMessage.textContent = result.message || '(No message found)';
        extractedMessageContainer.style.display = 'block';
        showAlert('Message extracted successfully!', 'success');
    } catch (error) {
        showAlert(error.message, 'error');
    } finally {
        extractButton.disabled = false;
        extractButton.innerHTML = 'Extract Message';
    }
});

// Copy to clipboard
copyButton.addEventListener('click', () => {
    const text = extractedMessage.textContent;
    navigator.clipboard.writeText(text).then(() => {
        showAlert('Copied to clipboard!', 'success');
    }).catch(() => {
        showAlert('Failed to copy', 'error');
    });
});

// Alert function
function showAlert(message, type) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type}`;
    alertDiv.textContent = message;
    
    const container = document.querySelector('main');
    container.insertBefore(alertDiv, container.firstChild);
    
    setTimeout(() => {
        alertDiv.remove();
    }, 5000);
}

// Check API connection on load
window.addEventListener('load', async () => {
    try {
        const response = await fetch(`${API_URL}/health`);
        if (response.ok) {
            console.log('Connected to backend API');
        } else {
            showAlert('Warning: Could not connect to backend API. Make sure Flask server is running on port 5000.', 'info');
        }
    } catch (error) {
        showAlert('Warning: Backend API not available. Run "python app.py" to start the server.', 'info');
        console.error('API connection error:', error);
    }

    const token = localStorage.getItem('authToken');
    if (token) {
        updateAuthUI(true);
        showDashboardPage();
    } else {
        updateAuthUI(false);
        showLoginPage();
    }
});

console.log('Image Steganography Tool Loaded');
