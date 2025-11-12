/**
 * Utility functions for the trading bot dashboard
 */

// Format currency values
function formatCurrency(value) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD',
        minimumFractionDigits: 2,
        maximumFractionDigits: 8
    }).format(value);
}

// Format percentage values
function formatPercentage(value) {
    return new Intl.NumberFormat('en-US', {
        style: 'percent',
        minimumFractionDigits: 2,
        maximumFractionDigits: 4
    }).format(value / 100);
}

// Format date values
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString();
}

// Format large numbers with abbreviations
function formatNumber(num) {
    if (num >= 1000000000) {
        return (num / 1000000000).toFixed(2) + 'B';
    }
    if (num >= 1000000) {
        return (num / 1000000).toFixed(2) + 'M';
    }
    if (num >= 1000) {
        return (num / 1000).toFixed(2) + 'K';
    }
    return num.toFixed(2);
}

// Debounce function to limit API calls
function debounce(func, timeout = 300) {
    let timer;
    return (...args) => {
        clearTimeout(timer);
        timer = setTimeout(() => func.apply(this, args), timeout);
    };
}

// Generate a UUID
function generateUUID() {
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
        const r = Math.random() * 16 | 0;
        const v = c === 'x' ? r : (r & 0x3 | 0x8);
        return v.toString(16);
    });
}

// Validate email format
function validateEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

// Validate URL format
function validateURL(string) {
    try {
        new URL(string);
        return true;
    } catch (_) {
        return false;
    }
}

// Wait for specified time (for async operations)
function sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}

// Capitalize first letter of string
function capitalize(str) {
    return str.charAt(0).toUpperCase() + str.slice(1);
}

// Create DOM element with properties
function createElement(tag, props = {}, children = []) {
    const element = document.createElement(tag);
    
    // Set properties
    for (const [key, value] of Object.entries(props)) {
        if (key.startsWith('on')) {
            // Event handler
            element[key.toLowerCase()] = value;
        } else if (key === 'className') {
            // Class name
            element.className = value;
        } else if (key === 'style' && typeof value === 'object') {
            // Style object
            Object.assign(element.style, value);
        } else {
            // Regular attributes
            element.setAttribute(key, value);
        }
    }
    
    // Add children
    for (const child of children) {
        if (typeof child === 'string') {
            element.appendChild(document.createTextNode(child));
        } else {
            element.appendChild(child);
        }
    }
    
    return element;
}

// Show notification
function showNotification(message, type = 'info') {
    const notification = createElement('div', {
        className: `notification ${type}`,
        style: {
            position: 'fixed',
            top: '20px',
            right: '20px',
            padding: '15px',
            borderRadius: '5px',
            color: 'white',
            backgroundColor: type === 'error' ? '#e74c3c' : 
                           type === 'success' ? '#2ecc71' : '#3498db',
            zIndex: 10000,
            boxShadow: '0 4px 6px rgba(0,0,0,0.1)'
        }
    }, [document.createTextNode(message)]);
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.remove();
    }, 5000);
}

// Deep clone an object
function deepClone(obj) {
    return JSON.parse(JSON.stringify(obj));
}

// Export functions if using modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        formatCurrency,
        formatPercentage,
        formatDate,
        formatNumber,
        debounce,
        generateUUID,
        validateEmail,
        validateURL,
        sleep,
        capitalize,
        createElement,
        showNotification,
        deepClone
    };
}