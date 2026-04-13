// static/js/app.js

const API_BASE = '/api';

// --- AUTHENTICATION ---
function checkAuth() {
    const token = sessionStorage.getItem('access_token');
    const userStr = sessionStorage.getItem('user');
    const isLoginPath = window.location.pathname === '/' || window.location.pathname === '/index.html';

    if (!token && !isLoginPath) {
        window.location.href = '/';
        return null;
    }

    if (token && isLoginPath) {
        if (userStr) {
            const user = JSON.parse(userStr);
            window.location.href = user.role === 'admin' ? '/dashboard' : '/pos';
        } else {
            window.location.href = '/pos';
        }
        return null;
    }

    if (userStr) {
        const user = JSON.parse(userStr);
        setupUserInterface(user);
        return user;
    }
    return null;
}

function setupUserInterface(user) {
    const navbar = document.getElementById('mainNavbar');
    if (navbar) navbar.classList.remove('d-none');

    const emailDisplay = document.getElementById('userEmailDisplay');
    if (emailDisplay) emailDisplay.textContent = `${user.email} (${user.role})`;

    if (user.role === 'admin') {
        const adminElements = document.querySelectorAll('.admin-only');
        adminElements.forEach(el => el.classList.remove('admin-only', 'd-none'));
    }
}

function logout() {
    sessionStorage.removeItem('access_token');
    sessionStorage.removeItem('user');
    window.location.href = '/';
}

// Global fetch wrapper to include token and handle errors
async function apiFetch(endpoint, options = {}) {
    const token = sessionStorage.getItem('access_token');
    const headers = {
        'Content-Type': 'application/json',
        ...options.headers
    };

    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }

    try {
        const response = await fetch(`${API_BASE}${endpoint}`, {
            ...options,
            headers
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'API Request Failed');
        }

        return data;
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

// Utility formatting
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR'
    }).format(amount);
}

// Initialize Auth on page load
document.addEventListener('DOMContentLoaded', () => {
    checkAuth();
});

// --- AI CHATBOT LOGIC ---
function toggleChat() {
    const win = document.getElementById('chatWindow');
    win.classList.toggle('d-none');
}

async function sendChat(e) {
    e.preventDefault();
    const input = document.getElementById('chatInput');
    const msg = input.value.trim();
    if (!msg) return;

    // Append User Message
    appendMessage(msg, 'user');
    input.value = '';

    // Simulate AI loading state
    const loadingId = appendMessage('<i class="fa-solid fa-spinner fa-spin text-muted"></i>', 'ai');

    try {
        const data = await apiFetch('/chat', {
            method: 'POST',
            body: JSON.stringify({ message: msg })
        });
        
        // Remove loading state & append real reply
        const loadEl = document.getElementById(loadingId);
        if (loadEl) loadEl.remove();
        
        appendMessage(data.reply, 'ai');
    } catch (error) {
        const loadEl = document.getElementById(loadingId);
        if (loadEl) loadEl.remove();
        appendMessage("Error: Could not connect to AI Engine.", 'ai', true);
    }
}

function appendMessage(text, sender, isError = false) {
    const container = document.getElementById('chatMessages');
    const div = document.createElement('div');
    const msgId = 'msg-' + Date.now();
    div.id = msgId;
    
    div.style.maxWidth = '85%';
    div.style.padding = '10px 14px';
    div.style.borderRadius = '14px';
    div.style.fontSize = '0.9rem';
    div.style.marginBottom = '6px';
    
    if (sender === 'user') {
        div.style.alignSelf = 'flex-end';
        div.style.background = 'linear-gradient(135deg, var(--primary-color), var(--secondary-color))';
        div.style.color = 'white';
        div.style.borderBottomRightRadius = '4px';
    } else {
        div.style.alignSelf = 'flex-start';
        div.style.background = isError ? 'rgba(239, 68, 68, 0.2)' : 'rgba(255,255,255,0.1)';
        div.style.color = isError ? '#ef4444' : 'white';
        div.style.borderBottomLeftRadius = '4px';
        div.style.border = isError ? '1px solid rgba(239, 68, 68, 0.5)' : '1px solid rgba(255,255,255,0.05)';
    }
    
    div.innerHTML = text;
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
    
    return msgId;
}
