// SQL Query Generator - Main JavaScript

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    console.log('Page loaded, initializing components...');
    
    // Initialize components with error handling
    try {
        // Initialize in order of importance
        initChat();
        initCopyButtons();
        initExampleButtons();
        initDeleteButtons();
        initThemeToggle();
        initTooltips();
        
        // Optional components (can fail safely)
        try { initParticles(); } catch(e) { console.warn('Particles failed:', e); }
        try { initBootstrapComponents(); } catch(e) { console.warn('Bootstrap init failed:', e); }
        
        console.log('All components initialized successfully');
    } catch (error) {
        console.error('Critical initialization error:', error);
        showNotification('Some features failed to load. Please refresh the page.', 'error');
    }
});

// ===== CORE FUNCTIONS =====

function initChat() {
    const chatForm = document.getElementById('chatForm');
    const messageInput = document.getElementById('messageInput');
    
    if (!chatForm || !messageInput) {
        console.log('Chat form not found on this page');
        return;
    }
    
    // Auto-resize textarea
    messageInput.addEventListener('input', function() {
        this.style.height = 'auto';
        const newHeight = Math.min(this.scrollHeight, 200);
        this.style.height = newHeight + 'px';
    });
    
    // Auto-focus input with delay
    setTimeout(() => {
        try {
            messageInput.focus();
        } catch (e) {
            // Ignore focus errors
        }
    }, 300);
    
    // Handle form submission
    chatForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const message = messageInput.value.trim();
        if (!message) {
            showNotification('Please enter a message', 'warning');
            return;
        }
        
        const sendButton = document.getElementById('sendButton');
        const loadingSpinner = document.getElementById('loadingSpinner');
        
        // Show loading state
        if (sendButton) {
            sendButton.disabled = true;
            sendButton.innerHTML = '<i class="bi bi-hourglass-split"></i> Processing...';
        }
        if (loadingSpinner) {
            loadingSpinner.style.display = 'block';
        }
        
        // Add user message to chat
        addMessageToChat('user', message);
        messageInput.value = '';
        messageInput.style.height = 'auto';
        
        try {
            // Send with timeout to prevent hanging
            const controller = new AbortController();
            const timeoutId = setTimeout(() => controller.abort(), 15000);
            
            const response = await fetch('/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCsrfToken()
                },
                body: JSON.stringify({ message: message }),
                signal: controller.signal
            });
            
            clearTimeout(timeoutId);
            
            if (!response.ok) {
                throw new Error(`Server error: ${response.status}`);
            }
            
            const data = await response.json();
            
            if (data.success) {
                addSQLResponseToChat(data.response);
                if (data.conversation_id && !window.location.search.includes('conversation_id')) {
                    updateUrlWithConversationId(data.conversation_id);
                }
            } else {
                throw new Error(data.error || 'Unknown error');
            }
        } catch (error) {
            console.error('Chat error:', error);
            if (error.name === 'AbortError') {
                showNotification('Request timed out. Please try again.', 'error');
                addErrorMessageToChat('The request took too long. Please try a simpler query.');
            } else {
                showNotification('Error: ' + error.message, 'error');
                addErrorMessageToChat(error.message || 'Failed to generate SQL');
            }
        } finally {
            // Reset loading state
            if (sendButton) {
                sendButton.disabled = false;
                sendButton.innerHTML = '<i class="bi bi-send"></i> Send';
            }
            if (loadingSpinner) {
                loadingSpinner.style.display = 'none';
            }
        }
    });
    
    // Handle Enter key
    messageInput.addEventListener('keydown', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            chatForm.requestSubmit();
        }
    });
}

function initBootstrapComponents() {
    // Initialize tooltips
    const tooltipElements = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    tooltipElements.forEach(el => {
        try {
            new bootstrap.Tooltip(el);
        } catch (e) {
            // Skip failed tooltips
        }
    });
}

function initParticles() {
    const particlesContainer = document.querySelector('.particles-container');
    if (!particlesContainer) return;
    
    // Create minimal particles (lightweight)
    for (let i = 0; i < 3; i++) {
        const particle = document.createElement('div');
        particle.className = 'particle';
        
        particle.style.width = `${Math.random() * 40 + 20}px`;
        particle.style.height = particle.style.width;
        particle.style.left = `${Math.random() * 100}%`;
        particle.style.top = `${Math.random() * 100}%`;
        particle.style.animationDelay = `${Math.random() * 5}s`;
        particle.style.animationDuration = `${Math.random() * 15 + 10}s`;
        
        const colors = ['#007acc', '#9b59b6', '#2ecc71'];
        particle.style.background = colors[i % colors.length];
        particle.style.opacity = '0.08';
        
        particlesContainer.appendChild(particle);
    }
}

function initExampleButtons() {
    document.querySelectorAll('.example-btn').forEach(button => {
        button.addEventListener('click', function() {
            const example = this.dataset.example;
            const messageInput = document.getElementById('messageInput');
            
            if (messageInput) {
                messageInput.value = example;
                messageInput.focus();
                messageInput.style.height = 'auto';
                showNotification('Example loaded! Press Enter to send.', 'info');
            }
        });
    });
}

function initThemeToggle() {
    const themeToggle = document.getElementById('themeToggle');
    if (!themeToggle) return;
    
    themeToggle.addEventListener('click', function() {
        const html = document.documentElement;
        const currentTheme = html.getAttribute('data-bs-theme');
        const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
        
        html.setAttribute('data-bs-theme', newTheme);
        localStorage.setItem('theme', newTheme);
        
        // Update icon
        const icon = this.querySelector('i');
        if (icon) {
            if (newTheme === 'dark') {
                icon.className = 'bi bi-moon';
            } else {
                icon.className = 'bi bi-sun';
            }
        }
        
        showNotification(`Switched to ${newTheme} mode`, 'info');
    });
    
    // Load saved theme
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme) {
        document.documentElement.setAttribute('data-bs-theme', savedTheme);
    }
}

function initTooltips() {
    // Add title attributes for fallback
    document.querySelectorAll('.sql-keyword').forEach(el => {
        if (!el.hasAttribute('title')) {
            el.setAttribute('title', 'SQL keyword');
        }
    });
}

function initCopyButtons() {
    document.querySelectorAll('.copy-btn').forEach(button => {
        button.addEventListener('click', function() {
            const text = this.getAttribute('data-text');
            if (!text) return;
            
            navigator.clipboard.writeText(text).then(() => {
                const originalHTML = this.innerHTML;
                this.innerHTML = '<i class="bi bi-check"></i> Copied!';
                this.classList.add('btn-success');
                
                setTimeout(() => {
                    this.innerHTML = originalHTML;
                    this.classList.remove('btn-success');
                }, 2000);
            }).catch(err => {
                console.error('Copy failed:', err);
                showNotification('Failed to copy to clipboard', 'error');
            });
        });
    });
}

function initDeleteButtons() {
    document.querySelectorAll('.delete-conv-btn').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            
            const conversationId = this.getAttribute('data-conv-id');
            if (conversationId) {
                deleteConversation(conversationId);
            }
        });
    });
}

// ===== CHAT MESSAGE FUNCTIONS =====

function addMessageToChat(role, content) {
    const chatMessages = document.getElementById('chatMessages');
    if (!chatMessages) return;
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;
    
    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';
    
    if (role === 'user') {
        bubble.textContent = content;
    } else {
        bubble.innerHTML = '<div class="typing-indicator"><span></span><span></span><span></span></div>';
    }
    
    messageDiv.appendChild(bubble);
    chatMessages.appendChild(messageDiv);
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function addSQLResponseToChat(response) {
    const chatMessages = document.getElementById('chatMessages');
    if (!chatMessages) return;
    
    // Remove typing indicator
    const typingIndicator = chatMessages.querySelector('.typing-indicator');
    if (typingIndicator) {
        typingIndicator.parentElement.parentElement.remove();
    }
    
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message assistant';
    
    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';
    
    // Build response HTML
    let html = `<div class="mb-3">
                    <strong><i class="bi bi-code-slash text-primary"></i> Generated SQL:</strong>
                    <div class="sql-display mt-2">
                        <pre>${escapeHtml(response.sql_query)}</pre>
                        <button class="btn btn-sm btn-outline-primary copy-btn mt-2" data-text="${escapeHtml(response.sql_query)}">
                            <i class="bi bi-clipboard"></i> Copy SQL
                        </button>
                    </div>
                </div>`;
    
    if (response.result && response.result.data && response.result.data.length > 0) {
        html += `<div class="mb-3">
                    <strong><i class="bi bi-table text-success"></i> Results (${response.result.row_count} rows):</strong>
                    <div class="mt-2">
                        ${formatResultTable(response.result)}
                    </div>
                </div>`;
    }
    
    if (response.explanation) {
        html += `<div class="mt-3">
                    <strong><i class="bi bi-lightbulb text-warning"></i> Explanation:</strong>
                    <p class="mb-0 mt-1">${response.explanation}</p>
                </div>`;
    }
    
    bubble.innerHTML = html;
    messageDiv.appendChild(bubble);
    chatMessages.appendChild(messageDiv);
    
    // Reinitialize copy button for new message
    const newCopyButton = bubble.querySelector('.copy-btn');
    if (newCopyButton) {
        newCopyButton.addEventListener('click', function() {
            const text = this.getAttribute('data-text');
            navigator.clipboard.writeText(text).then(() => {
                const originalHTML = this.innerHTML;
                this.innerHTML = '<i class="bi bi-check"></i> Copied!';
                this.classList.add('btn-success');
                
                setTimeout(() => {
                    this.innerHTML = originalHTML;
                    this.classList.remove('btn-success');
                }, 2000);
            });
        });
    }
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function addErrorMessageToChat(error) {
    const chatMessages = document.getElementById('chatMessages');
    if (!chatMessages) return;
    
    const typingIndicator = chatMessages.querySelector('.typing-indicator');
    if (typingIndicator) {
        typingIndicator.parentElement.parentElement.remove();
    }
    
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message assistant';
    
    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';
    bubble.innerHTML = `<div class="alert alert-danger mb-0">
                            <i class="bi bi-exclamation-triangle"></i> ${escapeHtml(error)}
                        </div>`;
    
    messageDiv.appendChild(bubble);
    chatMessages.appendChild(messageDiv);
    
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function formatResultTable(result) {
    if (!result.data || result.data.length === 0) {
        return '<div class="alert alert-info">No results found.</div>';
    }
    
    const columns = result.columns || Object.keys(result.data[0]);
    
    let html = `<div class="table-responsive">
                    <table class="result-table">
                        <thead>
                            <tr>
                                ${columns.map(col => `<th>${escapeHtml(col)}</th>`).join('')}
                            </tr>
                        </thead>
                        <tbody>`;
    
    // Show only first 5 rows
    const displayData = result.data.slice(0, 5);
    
    displayData.forEach(row => {
        html += '<tr>';
        columns.forEach(col => {
            const value = row[col];
            html += `<td>${value !== null && value !== undefined ? escapeHtml(value) : '<span class="text-muted">NULL</span>'}</td>`;
        });
        html += '</tr>';
    });
    
    html += `       </tbody>
                </table>
            </div>`;
    
    if (result.row_count > 5) {
        html += `<div class="text-center mt-2">
                    <small class="text-muted">Showing 5 of ${result.row_count} rows</small>
                </div>`;
    }
    
    if (result.execution_time) {
        html += `<div class="mt-2 text-muted small">
                    <i class="bi bi-info-circle"></i> Execution time: ${result.execution_time}
                </div>`;
    }
    
    return html;
}

// ===== UTILITY FUNCTIONS =====

function escapeHtml(text) {
    if (!text) return '';
    return text.toString()
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}

function getCsrfToken() {
    const meta = document.querySelector('meta[name="csrf-token"]');
    return meta ? meta.getAttribute('content') : '';
}

function showNotification(message, type = 'info') {
    // Remove existing notifications
    const existing = document.querySelectorAll('.alert-notification');
    existing.forEach(el => el.remove());
    
    const icons = {
        'success': 'bi-check-circle',
        'error': 'bi-exclamation-circle',
        'warning': 'bi-exclamation-triangle',
        'info': 'bi-info-circle'
    };
    
    const colors = {
        'success': 'alert-success',
        'error': 'alert-danger',
        'warning': 'alert-warning',
        'info': 'alert-info'
    };
    
    const notification = document.createElement('div');
    notification.className = `alert ${colors[type] || 'alert-info'} alert-notification position-fixed top-0 end-0 m-3`;
    notification.style.zIndex = '1050';
    notification.innerHTML = `
        <div class="d-flex align-items-center">
            <i class="bi ${icons[type] || 'bi-info-circle'} me-2"></i>
            <span>${message}</span>
            <button type="button" class="btn-close ms-auto" onclick="this.parentElement.parentElement.remove()"></button>
        </div>
    `;
    
    document.body.appendChild(notification);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 5000);
}

function updateUrlWithConversationId(conversationId) {
    try {
        const url = new URL(window.location);
        url.searchParams.set('conversation_id', conversationId);
        window.history.pushState({}, '', url);
    } catch (e) {
        console.warn('Failed to update URL:', e);
    }
}

// ===== CONVERSATION MANAGEMENT =====

async function deleteConversation(conversationId) {
    if (!confirm('Are you sure you want to delete this conversation? This cannot be undone.')) {
        return;
    }
    
    try {
        const response = await fetch(`/chat/delete/${conversationId}`, {
            method: 'DELETE',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCsrfToken()
            }
        });
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }
        
        const data = await response.json();
        
        if (data.success) {
            showNotification('Conversation deleted', 'success');
            setTimeout(() => location.reload(), 1000);
        } else {
            showNotification(data.error || 'Delete failed', 'error');
        }
    } catch (error) {
        console.error('Delete error:', error);
        showNotification('Network error. Please try again.', 'error');
    }
}

// ===== GLOBAL EXPORTS =====

// Make useful functions available globally
window.SQLGenerator = {
    showNotification,
    deleteConversation,
    copyToClipboard: function(text) {
        navigator.clipboard.writeText(text).then(() => {
            showNotification('Copied to clipboard!', 'success');
        });
    }
};

// ===== ERROR HANDLING =====

// Global error handler
window.addEventListener('error', function(e) {
    console.error('JavaScript error:', e.error);
    // Don't show to user to avoid spam
});

// Unhandled promise rejection handler
window.addEventListener('unhandledrejection', function(e) {
    console.error('Unhandled promise rejection:', e.reason);
    e.preventDefault();
});

// ===== KEYBOARD SHORTCUTS =====

document.addEventListener('keydown', function(e) {
    // Ctrl+/ to focus chat
    if (e.key === '/' && (e.ctrlKey || e.metaKey)) {
        e.preventDefault();
        const messageInput = document.getElementById('messageInput');
        if (messageInput) {
            messageInput.focus();
        }
    }
    
    // Escape to clear input
    if (e.key === 'Escape') {
        const messageInput = document.getElementById('messageInput');
        if (messageInput && document.activeElement === messageInput) {
            messageInput.value = '';
            messageInput.style.height = 'auto';
        }
    }
});

// ===== PERFORMANCE OPTIMIZATIONS =====

// Debounce function for expensive operations
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Throttle function for frequent events
function throttle(func, limit) {
    let inThrottle;
    return function(...args) {
        if (!inThrottle) {
            func.apply(this, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

// Initialize any SQL highlighting on page
document.addEventListener('DOMContentLoaded', function() {
    // Simple SQL highlighting for static content
    const sqlDisplays = document.querySelectorAll('.sql-display pre');
    sqlDisplays.forEach(pre => {
        const sql = pre.textContent;
        const keywords = ['SELECT', 'FROM', 'WHERE', 'INSERT', 'UPDATE', 'DELETE', 'JOIN', 
                         'INNER', 'LEFT', 'RIGHT', 'OUTER', 'ON', 'GROUP BY', 'ORDER BY', 
                         'HAVING', 'LIMIT', 'OFFSET', 'AS', 'AND', 'OR', 'NOT', 'IN', 
                         'LIKE', 'BETWEEN', 'IS NULL', 'IS NOT NULL', 'COUNT', 'SUM', 
                         'AVG', 'MIN', 'MAX', 'DISTINCT'];
        
        let highlighted = sql;
        keywords.forEach(keyword => {
            const regex = new RegExp(`\\b${keyword}\\b`, 'gi');
            highlighted = highlighted.replace(regex, `<span class="sql-keyword">${keyword}</span>`);
        });
        
        highlighted = highlighted.replace(/'[^']*'/g, '<span class="sql-string">$&</span>');
        highlighted = highlighted.replace(/\b\d+\b/g, '<span class="sql-number">$&</span>');
        
        pre.innerHTML = highlighted;
    });
});