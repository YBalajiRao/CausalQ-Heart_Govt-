/**
 * CausalQ-Heart Frontend Application
 * Main JavaScript file for handling UI interactions and API calls
 */

// API Configuration - Try multiple options
const API_BASE_URL = window.location.origin || 'http://127.0.0.1:5000';

console.log('API Base URL:', API_BASE_URL);

// DOM Elements
let predictionForm;
let resultsContainer;
let loadingOverlay;

// Initialize Application
document.addEventListener('DOMContentLoaded', () => {
    console.log('DOM Content Loaded');
    
    // Get DOM elements
    predictionForm = document.getElementById('prediction-form');
    resultsContainer = document.getElementById('results');
    loadingOverlay = document.getElementById('loading-overlay');
    
    if (!predictionForm) {
        console.error('Prediction form not found!');
        return;
    }
    
    initializeApp();
    setupEventListeners();
    setupSmoothScrolling();
    checkAPIHealth();
});

/**
 * Initialize the application
 */
function initializeApp() {
    console.log('CausalQ-Heart Application Initialized');
}

/**
 * Setup event listeners
 */
function setupEventListeners() {
    // Form submission
    if (predictionForm) {
        predictionForm.addEventListener('submit', handleFormSubmit);
        console.log('Form submit listener added');
    }
    
    // Input validation
    const inputs = document.querySelectorAll('#prediction-form input, #prediction-form select');
    inputs.forEach(input => {
        input.addEventListener('change', validateInput);
    });
    
    // Navigation highlighting
    window.addEventListener('scroll', updateActiveNav);
}

/**
 * Setup smooth scrolling for navigation
 */
function setupSmoothScrolling() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

/**
 * Update active navigation item based on scroll position
 */
function updateActiveNav() {
    const sections = document.querySelectorAll('section[id]');
    const navLinks = document.querySelectorAll('.nav a');
    
    let current = '';
    sections.forEach(section => {
        const sectionTop = section.offsetTop - 100;
        if (window.scrollY >= sectionTop) {
            current = section.getAttribute('id');
        }
    });
    
    navLinks.forEach(link => {
        link.classList.remove('active');
        if (link.getAttribute('href') === `#${current}`) {
            link.classList.add('active');
        }
    });
}

/**
 * Check API health status
 */
async function checkAPIHealth() {
    try {
        console.log('Checking API health...');
        const response = await fetch(`${API_BASE_URL}/api/health`);
        const data = await response.json();
        
        if (data.status === 'healthy') {
            console.log('✓ API is healthy:', data);
        } else {
            console.warn('✗ API health check failed:', data);
        }
    } catch (error) {
        console.error('✗ Failed to connect to API:', error);
        console.log('Make sure the backend server is running on port 5000');
    }
}

/**
 * Validate input field
 */
function validateInput(event) {
    const input = event.target;
    const value = parseFloat(input.value);
    const min = parseFloat(input.min);
    const max = parseFloat(input.max);
    
    if (!isNaN(min) && value < min) {
        input.value = min;
    } else if (!isNaN(max) && value > max) {
        input.value = max;
    }
    
    input.classList.remove('error');
    if (isNaN(value)) {
        input.classList.add('error');
    }
}

/**
 * Handle form submission
 */
async function handleFormSubmit(event) {
    event.preventDefault();
    console.log('Form submitted');
    
    // Show loading overlay
    showLoading();
    
    // Collect form data
    const formData = collectFormData();
    console.log('Form data collected:', formData);
    
    try {
        // Make API call
        const result = await makePrediction(formData);
        console.log('Prediction successful:', result);
        
        // Display results
        displayResults(result);
        
        // Scroll to results
        setTimeout(() => {
            if (resultsContainer) {
                resultsContainer.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        }, 100);
        
    } catch (error) {
        console.error('Prediction error:', error);
        showError('Failed to analyze patient data. Error: ' + error.message);
    } finally {
        hideLoading();
    }
}

/**
 * Collect form data
 */
function collectFormData() {
    const getValue = (id, defaultVal) => {
        const el = document.getElementById(id);
        return el ? parseFloat(el.value) || defaultVal : defaultVal;
    };
    
    return {
        age: getValue('age', 50),
        sex: getValue('sex', 1),
        cp: getValue('cp', 0),
        trestbps: getValue('trestbps', 120),
        cholesterol: getValue('cholesterol', 200),
        fbs: getValue('fbs', 0),
        restecg: getValue('restecg', 0),
        thalach: getValue('thalach', 150),
        exang: getValue('exang', 0),
        oldpeak: getValue('oldpeak', 0),
        slope: getValue('slope', 1),
        ca: getValue('ca', 0),
        thal: getValue('thal', 2)
    };
}

/**
 * Make prediction API call
 */
async function makePrediction(data) {
    console.log('Making prediction request to:', `${API_BASE_URL}/api/predict`);
    
    const response = await fetch(`${API_BASE_URL}/api/predict`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        },
        body: JSON.stringify(data)
    });
    
    console.log('Response status:', response.status);
    
    const responseText = await response.text();
    console.log('Response text:', responseText);
    
    let result;
    try {
        result = JSON.parse(responseText);
    } catch (e) {
        throw new Error('Invalid JSON response: ' + responseText);
    }
    
    if (!response.ok) {
        throw new Error(result.error || `HTTP error! status: ${response.status}`);
    }
    
    if (!result.success) {
        throw new Error(result.error || 'Unknown error occurred');
    }
    
    return result.result;
}

/**
 * Display prediction results
 */
function displayResults(result) {
    if (!resultsContainer) {
        console.error('Results container not found');
        return;
    }
    
    // Show results container
    resultsContainer.style.display = 'block';
    resultsContainer.classList.add('fade-in');
    
    // Update risk score gauge
    updateRiskGauge(result.risk_probability, result.risk_category);
    
    // Update causal drivers
    updateCausalDrivers(result.causal_drivers);
    
    // Update CCS score
    updateCCSScore(result.causal_consistency_score, result.detailed_ccs);
    
    // Update AHA compliance
    updateAHACompliance(result.aha_compliance);
    
    // Update recommendations
    updateRecommendations(result.recommendations);
}

/**
 * Update risk gauge visualization
 */
function updateRiskGauge(probability, category) {
    const percentage = Math.round(probability * 100);
    const gaugeFill = document.getElementById('gauge-fill');
    const riskPercentage = document.getElementById('risk-percentage');
    const riskCategory = document.getElementById('risk-category');
    
    if (!gaugeFill || !riskPercentage || !riskCategory) {
        console.error('Gauge elements not found');
        return;
    }
    
    // Animate gauge fill
    const degrees = (percentage / 100) * 360;
    gaugeFill.style.background = `conic-gradient(
        ${getRiskColor(category)} 0deg ${degrees}deg,
        #e0e0e0 ${degrees}deg 360deg
    )`;
    
    // Update percentage text
    riskPercentage.textContent = `${percentage}%`;
    riskPercentage.style.color = getRiskColor(category);
    
    // Update category badge
    const categoryClass = getCategoryClass(category);
    riskCategory.innerHTML = `
        <span class="category-badge ${categoryClass}">${category} Risk</span>
    `;
}

/**
 * Get color based on risk category
 */
function getRiskColor(category) {
    const colors = {
        'Low': '#2a9d8f',
        'Moderate': '#e9c46a',
        'High': '#f4a261',
        'Very High': '#e63946'
    };
    return colors[category] || '#457b9d';
}

/**
 * Get CSS class for category
 */
function getCategoryClass(category) {
    const classes = {
        'Low': 'category-low',
        'Moderate': 'category-moderate',
        'High': 'category-high',
        'Very High': 'category-very-high'
    };
    return classes[category] || 'category-moderate';
}

/**
 * Update causal drivers display
 */
function updateCausalDrivers(drivers) {
    const container = document.getElementById('causal-drivers');
    if (!container) return;
    
    if (!drivers || drivers.length === 0) {
        container.innerHTML = '<p>No significant causal drivers identified.</p>';
        return;
    }
    
    const html = drivers.map((driver, index) => `
        <div class="driver-item slide-in" style="animation-delay: ${index * 0.1}s">
            <div class="driver-info">
                <span class="driver-name">${formatFeatureName(driver.feature)}</span>
                <span class="driver-value">Value: ${formatValue(driver.value)} | ATE: ${driver.ate.toFixed(3)}</span>
            </div>
            <span class="driver-impact impact-${driver.impact}">${driver.impact.toUpperCase()}</span>
        </div>
    `).join('');
    
    container.innerHTML = html;
}

/**
 * Update CCS score display
 */
function updateCCSScore(basicCCS, detailedCCS) {
    const container = document.getElementById('ccs-score');
    if (!container) return;
    
    const ccs = detailedCCS || basicCCS || {};
    const score = ccs.overall_ccs || ccs.score || 0;
    const interpretation = ccs.interpretation || 'Unknown';
    const description = ccs.description || '';
    
    container.innerHTML = `
        <div class="ccs-score-display">
            <span class="ccs-value">${(score * 100).toFixed(1)}%</span>
            <span class="ccs-interpretation">${interpretation} Consistency</span>
        </div>
        ${description ? `<p class="ccs-description">${description}</p>` : ''}
        <p class="mt-20" style="text-align: center; color: var(--secondary-dark);">
            <small>Pathways evaluated: ${ccs.pathways_evaluated || ccs.pathways_checked || 'N/A'}</small>
        </p>
    `;
}

/**
 * Update AHA compliance display
 */
function updateAHACompliance(compliance) {
    const container = document.getElementById('aha-compliance');
    if (!container) return;
    
    if (!compliance || !compliance.details) {
        container.innerHTML = '<p>Compliance data not available.</p>';
        return;
    }
    
    const details = compliance.details;
    const items = Object.entries(details).map(([key, value]) => `
        <div class="compliance-item">
            <div class="compliance-info">
                <span class="compliance-name">${formatFeatureName(key)}</span>
                <span class="compliance-target">Target: ${value.target}</span>
            </div>
            <span class="compliance-status ${value.status === 'Compliant' ? 'status-compliant' : 'status-non-compliant'}">
                ${value.status}
            </span>
        </div>
    `).join('');
    
    container.innerHTML = `
        ${items}
        <div class="compliance-overall">
            <span class="compliance-percentage">${compliance.percentage}%</span>
            <p>Overall AHA Compliance (${compliance.overall_compliance})</p>
        </div>
    `;
}

/**
 * Update recommendations display
 */
function updateRecommendations(recommendations) {
    const container = document.getElementById('recommendations');
    if (!container) return;
    
    if (!recommendations || recommendations.length === 0) {
        container.innerHTML = '<p>No specific recommendations at this time.</p>';
        return;
    }
    
    const html = recommendations.map((rec, index) => `
        <div class="recommendation-card slide-in" style="animation-delay: ${index * 0.15}s">
            <div class="recommendation-header">
                <span class="recommendation-category">${rec.category}</span>
                <span class="recommendation-priority priority-${rec.priority.toLowerCase()}">${rec.priority}</span>
            </div>
            <div class="recommendation-body">
                <ul class="interventions-list">
                    ${rec.interventions.map(intervention => `
                        <li>${intervention}</li>
                    `).join('')}
                </ul>
                ${rec.aha_reference ? `
                    <p class="aha-reference">
                        <i class="fas fa-book-medical"></i> Reference: ${rec.aha_reference}
                    </p>
                ` : ''}
            </div>
        </div>
    `).join('');
    
    container.innerHTML = html;
}

/**
 * Format feature name for display
 */
function formatFeatureName(name) {
    const names = {
        'age': 'Age',
        'sex': 'Sex',
        'cp': 'Chest Pain Type',
        'trestbps': 'Resting Blood Pressure',
        'cholesterol': 'Cholesterol',
        'fbs': 'Fasting Blood Sugar',
        'restecg': 'Resting ECG',
        'thalach': 'Max Heart Rate',
        'exang': 'Exercise Angina',
        'oldpeak': 'ST Depression',
        'slope': 'ST Slope',
        'ca': 'Major Vessels',
        'thal': 'Thalassemia',
        'blood_pressure': 'Blood Pressure',
        'fasting_glucose': 'Fasting Glucose'
    };
    return names[name] || name.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
}

/**
 * Format value for display
 */
function formatValue(value) {
    if (typeof value === 'number') {
        return Number.isInteger(value) ? value : value.toFixed(2);
    }
    return value;
}

/**
 * Show loading overlay
 */
function showLoading() {
    if (loadingOverlay) {
        loadingOverlay.style.display = 'flex';
    }
}

/**
 * Hide loading overlay
 */
function hideLoading() {
    if (loadingOverlay) {
        loadingOverlay.style.display = 'none';
    }
}

/**
 * Show error message
 */
function showError(message) {
    if (!resultsContainer) return;
    
    resultsContainer.style.display = 'block';
    resultsContainer.innerHTML = `
        <div class="error-message" style="text-align: center; padding: 40px;">
            <i class="fas fa-exclamation-triangle" style="font-size: 3rem; color: #e63946; margin-bottom: 20px; display: block;"></i>
            <h3 style="color: #e63946; margin-bottom: 15px;">Error</h3>
            <p style="margin-bottom: 20px;">${message}</p>
            <button class="btn btn-primary" onclick="location.reload()">
                <i class="fas fa-redo"></i> Try Again
            </button>
        </div>
    `;
}

/**
 * Print results
 */
function printResults() {
    window.print();
}

/**
 * Export results as JSON
 */
function exportResults() {
    const results = {
        timestamp: new Date().toISOString(),
        application: 'CausalQ-Heart'
    };
    
    const blob = new Blob([JSON.stringify(results, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `causalq-heart-results-${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(url);
}

// Expose functions globally
window.printResults = printResults;
window.exportResults = exportResults;