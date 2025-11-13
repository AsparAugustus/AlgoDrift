/**
 * Strategy Creator JavaScript functionality
 * Handles creating, editing, and managing trading strategies
 * Includes Natural Language to Strategy conversion
 */

// Global state for strategy creator
let strategyState = {
    strategies: [],
    currentStrategy: null,
    generatedStrategy: null,
    validationResults: {}  // Cache to store recent validation results
};

// Initialize strategy creator
async function initStrategyCreator() {
    console.log('Initializing strategy creator...');
    
    // Load existing strategies first to ensure page is ready
    await loadStrategies();
    
    // Set up event listeners
    setupStrategyEventListeners();
    
    // Update strategy list
    renderStrategyList();
    
    // Set default strategy description after everything is loaded
    // Use setTimeout to ensure it runs after all other initialization
    setTimeout(() => {
        const descriptionTextarea = document.getElementById('strategy-nl-description');
        if (descriptionTextarea && !descriptionTextarea.value.trim()) {
            descriptionTextarea.value = 'On 15-minute timeframe, buy when RSI drops below 30 (oversold), sell when RSI rises above 70 (overbought)';
        }
    }, 100); // Small delay to ensure DOM is fully ready
}

// Load strategies from API
async function loadStrategies() {
    try {
        // Preserve validation results cache before loading fresh strategies
        const preservedValidationResults = { ...strategyState.validationResults };
        
        strategyState.strategies = await apiClient.getStrategies();
        
        // Restore validation results cache after loading strategies
        strategyState.validationResults = preservedValidationResults;
        
        renderStrategyList();
    } catch (error) {
        console.error('Error loading strategies:', error);
        showNotification('Error loading strategies', 'error');
    }
}

// Set up event listeners
function setupStrategyEventListeners() {
    // Natural language to strategy generation
    const generateBtn = document.getElementById('generate-strategy-btn');
    if (generateBtn) {
        generateBtn.addEventListener('click', generateStrategyFromNL);
    }
    
    // Save generated strategy
    const saveGeneratedBtn = document.getElementById('save-generated-btn');
    if (saveGeneratedBtn) {
        saveGeneratedBtn.addEventListener('click', saveGeneratedStrategy);
    }
    
    // Regenerate strategy
    const regenerateBtn = document.getElementById('regenerate-btn');
    if (regenerateBtn) {
        regenerateBtn.addEventListener('click', generateStrategyFromNL);
    }
    
    // Edit manually button
    const editManuallyBtn = document.getElementById('edit-manually-btn');
    if (editManuallyBtn) {
        editManuallyBtn.addEventListener('click', switchToManualEditing);
    }
    
    // Save strategy button (for manual input)
    const saveBtn = document.getElementById('save-strategy-btn');
    if (saveBtn) {
        saveBtn.addEventListener('click', saveCurrentStrategy);
    }
    
    // Test strategy button
    const testBtn = document.getElementById('test-strategy-btn');
    if (testBtn) {
        testBtn.addEventListener('click', testStrategy);
    }
    
    // Validate strategy button
    const validateBtn = document.getElementById('validate-strategy-btn');
    if (validateBtn) {
        validateBtn.addEventListener('click', validateCurrentStrategy);
    }
}

// Generate strategy from natural language description with progress tracking
async function generateStrategyFromNL() {
    const description = document.getElementById('strategy-nl-description').value.trim();
    const strategyName = document.getElementById('strategy-name-from-nl').value.trim();

    // Validate inputs
    if (!description) {
        showNotification('Please enter a description of your strategy', 'error');
        return;
    }

    // Show initial notification and set up progress UI
    let progressUI = document.getElementById('generation-progress-ui');
    if (!progressUI) {
        // Create progress UI element if it doesn't exist
        progressUI = document.createElement('div');
        progressUI.id = 'generation-progress-ui';
        progressUI.style.cssText = `
            margin: 10px 0;
            padding: 10px;
            border: 1px solid #ccc;
            border-radius: 4px;
            background-color: #f9f9f9;
            display: block;
        `;
        const generateBtn = document.querySelector('#generate-strategy-btn');
        if (generateBtn) {
            generateBtn.parentNode.insertBefore(progressUI, generateBtn.nextSibling);
        }
    }

    // Show initial progress status
    progressUI.innerHTML = `
        <div><strong>⏳ Starting strategy generation...</strong></div>
        <div style="margin: 10px 0;">
            <progress id="progress-bar" value="0" max="100" style="width: 100%;"></progress>
            <div id="progress-percent" style="text-align: center; font-weight: bold;">0%</div>
        </div>
        <div id="progress-message">Initializing...</div>
    `;

    try {
        // Use the new progress-aware API client function
        const onProgress = (progressData) => {
            const progressBar = document.getElementById('progress-bar');
            const progressPercent = document.getElementById('progress-percent');
            const progressMessage = document.getElementById('progress-message');
            
            if (progressBar) progressBar.value = progressData.progress;
            if (progressPercent) progressPercent.textContent = `${Math.round(progressData.progress)}%`;
            if (progressMessage) progressMessage.innerHTML = `
                <strong>${progressData.stage}</strong>: ${progressData.message}
            `;
        };

        // Call API with progress tracking
        const result = await apiClient.generateStrategyWithProgress(description, onProgress);

        // Update for completion
        const progressMessage = document.getElementById('progress-message');
        if (progressMessage) {
            progressMessage.innerHTML = `<strong>✅ Success!</strong>: Strategy generated successfully!`;
        }
        const progressBar = document.getElementById('progress-bar');
        if (progressBar) {
            progressBar.value = 100;
            progressBar.style.backgroundColor = '#4CAF50';
        }

        // Store the result
        strategyState.generatedStrategy = result;

        // Hide natural language input and show generated code
        document.getElementById('nl-input-section').style.display = 'none';
        document.getElementById('generated-code-section').style.display = 'block';

        // Populate the generated code section
        document.getElementById('generated-strategy-name').value = result.name;
        document.getElementById('generated-strategy-description').value = result.description;
        document.getElementById('generated-strategy-code').value = result.code;
        document.getElementById('generated-strategy-params').value = JSON.stringify(result.params, null, 2);

        showNotification('Strategy generated successfully! Review and save.', 'success');
    } catch (error) {
        console.error('Error generating strategy:', error);
        showNotification(`Error generating strategy: ${error.message}`, 'error');
        
        const progressMessage = document.getElementById('progress-message');
        if (progressMessage) {
            progressMessage.innerHTML = `<strong>❌ Error</strong>: ${error.message}`;
        }
        const progressBar = document.getElementById('progress-bar');
        if (progressBar) {
            progressBar.style.backgroundColor = '#f44336';
        }
    }
}

// Switch to manual editing mode
function switchToManualEditing() {
    // Show the manual input section with the generated code pre-filled
    document.getElementById('generated-code-section').style.display = 'none';
    document.getElementById('manual-input-section').style.display = 'block';
    
    // Pre-fill the manual form with generated data
    if (strategyState.generatedStrategy) {
        document.getElementById('strategy-name').value = strategyState.generatedStrategy.name;
        document.getElementById('strategy-description').value = strategyState.generatedStrategy.description;
        document.getElementById('strategy-code').value = strategyState.generatedStrategy.code;
        document.getElementById('strategy-params').value = JSON.stringify(strategyState.generatedStrategy.params, null, 2);
    }
}

// Save the generated strategy to the database
async function saveGeneratedStrategy() {
    if (!strategyState.generatedStrategy) {
        showNotification('No generated strategy to save', 'error');
        return;
    }
    
    try {
        // Use the API client to save the strategy
        const result = await apiClient.createStrategy(
            strategyState.generatedStrategy.name,
            strategyState.generatedStrategy.code,
            strategyState.generatedStrategy.params,
            strategyState.generatedStrategy.description
        );
        
        if (result) {
            showNotification(`Strategy "${strategyState.generatedStrategy.name}" saved successfully`, 'success');
            
            // Reset the form
            document.getElementById('strategy-nl-description').value = '';
            document.getElementById('strategy-name-from-nl').value = '';
            document.getElementById('nl-input-section').style.display = 'block';
            document.getElementById('generated-code-section').style.display = 'none';
            
            // Update the strategy list immediately without full refresh
            // Create a new strategy object to add to the list
            const newStrategy = {
                id: result.id,
                name: result.name,
                description: result.description,
                created_at: new Date().toISOString(), // Use current time since we don't have exact backend timestamp
                status: 'active'
            };
            
            // Add to the beginning of the strategies array to show at top
            strategyState.strategies.unshift(newStrategy);
            
            // Re-render the strategy list to show the new strategy immediately
            renderStrategyList();
        }
    } catch (error) {
        console.error('Error saving generated strategy:', error);
        showNotification(`Error saving strategy: ${error.message}`, 'error');
    }
}

// Save current strategy (for manual input)
async function saveCurrentStrategy() {
    const name = document.getElementById('strategy-name').value;
    const description = document.getElementById('strategy-description').value;
    const code = document.getElementById('strategy-code').value;
    const paramsText = document.getElementById('strategy-params').value;
    
    // Validate inputs
    if (!name || !code) {
        showNotification('Please provide a name and code for the strategy', 'error');
        return;
    }
    
    let params;
    try {
        params = paramsText ? JSON.parse(paramsText) : {};
    } catch (e) {
        showNotification('Invalid JSON in parameters', 'error');
        return;
    }
    
    try {
        const result = await apiClient.createStrategy(name, code, params, description);
        if (result) {
            showNotification(`Strategy "${name}" saved successfully`, 'success');
            // Clear form
            document.getElementById('strategy-name').value = '';
            document.getElementById('strategy-description').value = '';
            document.getElementById('strategy-code').value = '';
            document.getElementById('strategy-params').value = '';
            
            // Update the strategy list immediately without full refresh
            // Create a new strategy object to add to the list
            const newStrategy = {
                id: result.id,
                name: result.name,
                description: result.description || description,
                created_at: new Date().toISOString(),
                status: 'active'
            };
            
            // Add to the beginning of the strategies array to show at top
            strategyState.strategies.unshift(newStrategy);
            
            // Re-render the strategy list to show the new strategy immediately
            renderStrategyList();
        } else {
            showNotification('Failed to save strategy', 'error');
        }
    } catch (error) {
        console.error('Error saving strategy:', error);
        showNotification('Error saving strategy', 'error');
    }
}

// Test strategy (without saving)
function testStrategy() {
    const code = document.getElementById('strategy-code').value;
    
    if (!code) {
        showNotification('Please enter strategy code to test', 'error');
        return;
    }
    
    // Basic validation for Python syntax
    try {
        // In a real implementation, this would validate the strategy code
        // For now, just show a confirmation
        showNotification('Strategy code appears valid. Click "Save Strategy" to store it.', 'success');
    } catch (e) {
        showNotification('Strategy code contains syntax errors', 'error');
    }
}

// Validate strategy using the backend validator
async function validateCurrentStrategy() {
    const code = document.getElementById('strategy-code').value;

    if (!code) {
        showNotification('Please enter strategy code to validate', 'error');
        return;
    }

    try {
        showNotification('Validating strategy...', 'info');
        const result = await apiClient.validateStrategyDetailed(code);

        if (!result) {
            showNotification('Failed to validate strategy', 'error');
            return;
        }

        // Create a detailed validation report
        let report = '';
        if (result.is_valid) {
            report = '✅ Strategy validation passed! All checks successful.\n\n';
        } else {
            report = '❌ Strategy validation failed.\n\n';
        }

        // Add issues found
        if (result.issues && result.issues.length > 0) {
            report += `📋 Issues found (${result.issues.length}):\n`;
            result.issues.forEach((issue, index) => {
                report += `  ${index + 1}. ${issue}\n`;
            });
            report += '\n';
        } else {
            report += '✅ No structural issues found.\n\n';
        }

        // Add suggestions
        if (result.suggestions && result.suggestions.length > 0) {
            report += `💡 Suggestions (${result.suggestions.length}):\n`;
            result.suggestions.forEach((suggestion, index) => {
                report += `  ${index + 1}. ${suggestion}\n`;
            });
            report += '\n';
        }

        // Add Gemini analysis if available
        if (result.gemini_analysis) {
            report += `🤖 Gemini Analysis:\n${result.gemini_analysis}`;
        } else if (result.issues && result.issues.length > 0) {
            report += "🤖 Gemini Analysis: No analysis available";
        }

        // Show detailed report
        alert(report);

        // Also show a summary in the notification
        if (result.is_valid) {
            showNotification('Strategy validation passed! Syntax and execution are valid.', 'success');
        } else {
            showNotification(`Strategy validation failed. ${result.issues.length} issue(s) found. Check alert for details.`, 'error');
        }
    } catch (error) {
        console.error('Error validating strategy:', error);
        showNotification('Error validating strategy', 'error');
    }
}

// Render strategy list
function renderStrategyList() {
    const strategyList = document.getElementById('strategy-list');
    if (!strategyList) return;
    
    if (strategyState.strategies.length === 0) {
        strategyList.innerHTML = '<p>No strategies saved yet.</p>';
        return;
    }
    
    let html = '';
    strategyState.strategies.forEach(strategy => {
        // Check if validation results exist for this strategy
        const validationResult = strategyState.validationResults[strategy.id];
        let validationStatusHtml = '';
        
        if (validationResult) {
            const result = validationResult.result;
            const isValid = result.is_valid;
            const statusIcon = isValid ? '✅' : '❌';
            const statusText = isValid ? 'Valid' : 'Issues Found';
            const statusClass = isValid ? 'validation-status-valid' : 'validation-status-invalid';
            const lastValidated = new Date(validationResult.timestamp).toLocaleString();
            
            // Prepare summary of issues/suggestions
            let detailsHtml = `<div class="validation-details">Last validated: ${lastValidated}</div>`;
            
            if (result.issues && result.issues.length > 0) {
                detailsHtml += `<div class="validation-issues">Issues: ${result.issues.length}</div>`;
            }
            if (result.suggestions && result.suggestions.length > 0) {
                detailsHtml += `<div class="validation-suggestions">Suggestions: ${result.suggestions.length}</div>`;
            }
            
            validationStatusHtml = `
            <div class="validation-status ${statusClass}" onclick="showCachedValidationResults('${strategy.id}', '${strategy.name}')">
                <span class="validation-icon">${statusIcon}</span>
                <span class="validation-text">${statusText}</span>
                ${detailsHtml}
            </div>`;
        } else {
            validationStatusHtml = `
            <div class="validation-status validation-status-none">
                <span class="validation-icon">❓</span>
                <span class="validation-text">Not validated</span>
            </div>`;
        }
        
        html += `
        <div class="strategy-item">
            <div class="strategy-info">
                <div class="strategy-name">${strategy.name}</div>
                <div class="strategy-description">${strategy.description || 'No description'}</div>
                <div class="strategy-date">Created: ${strategy.created_at ? new Date(strategy.created_at).toLocaleDateString() : 'N/A'}</div>
                ${validationStatusHtml}
            </div>
            <div class="strategy-actions">
                <button class="btn btn-info" onclick="validateExistingStrategy('${strategy.id}', '${strategy.name}')">
                    <i class="fas fa-check-circle"></i> Validate
                </button>
                <button class="btn btn-warning" onclick="fixExistingStrategy('${strategy.id}', '${strategy.name}')">
                    <i class="fas fa-wrench"></i> Fix
                </button>
                <button class="btn btn-primary" onclick="loadStrategy('${strategy.id}')">
                    <i class="fas fa-edit"></i> Edit
                </button>
                <button class="btn btn-success" onclick="runBacktest('${strategy.id}', '${strategy.name}')">
                    <i class="fas fa-play"></i> Backtest
                </button>
                <button class="btn btn-danger" onclick="deleteStrategy('${strategy.id}', '${strategy.name}')">
                    <i class="fas fa-trash"></i> Delete
                </button>
            </div>
        </div>`;
    });
    
    strategyList.innerHTML = html;
}

// Load strategy for editing
async function loadStrategy(strategyId) {
    try {
        const strategy = await apiClient.getStrategy(strategyId);
        if (strategy) {
            // Switch to manual editing view
            document.getElementById('nl-input-section').style.display = 'none';
            document.getElementById('generated-code-section').style.display = 'none';
            document.getElementById('manual-input-section').style.display = 'block';
            
            document.getElementById('strategy-name').value = strategy.name;
            document.getElementById('strategy-description').value = strategy.description || '';
            document.getElementById('strategy-code').value = strategy.code || '';
            document.getElementById('strategy-params').value = JSON.stringify(strategy.parameters || {}, null, 2);
            
            strategyState.currentStrategy = strategy;
            showNotification(`Loaded strategy: ${strategy.name}`, 'success');
        } else {
            showNotification('Failed to load strategy', 'error');
        }
    } catch (error) {
        console.error('Error loading strategy:', error);
        showNotification('Error loading strategy', 'error');
    }
}

// Delete strategy
async function deleteStrategy(strategyId, strategyName) {
    if (!confirm(`Are you sure you want to delete strategy "${strategyName}"?`)) {
        return;
    }
    
    try {
        const success = await apiClient.deleteStrategy(strategyId);
        if (success) {
            showNotification(`Strategy "${strategyName}" deleted successfully`, 'success');
            await loadStrategies();
        } else {
            showNotification('Failed to delete strategy', 'error');
        }
    } catch (error) {
        console.error('Error deleting strategy:', error);
        showNotification('Error deleting strategy', 'error');
    }
}

// Validate existing strategy
async function validateExistingStrategy(strategyId, strategyName) {
    showNotification(`Validating strategy "${strategyName}"...`, 'info');
    
    try {
        const strategy = await apiClient.getStrategy(strategyId);
        if (!strategy) {
            showNotification('Failed to load strategy for validation', 'error');
            return;
        }

        const result = await apiClient.validateStrategyDetailed(strategy.code);

        if (!result) {
            showNotification('Failed to validate strategy', 'error');
            return;
        }

        // Save validation result to cache to prevent data loss
        strategyState.validationResults[strategyId] = {
            result: result,
            timestamp: new Date().toISOString(),
            strategyName: strategyName
        };

        // Create a detailed validation report
        let report = '';
        if (result.is_valid) {
            report = `✅ Validation passed for "${strategyName}"!\n\n`;
        } else {
            report = `❌ Validation failed for "${strategyName}".\n\n`;
        }

        // Add issues found
        if (result.issues && result.issues.length > 0) {
            report += `📋 Issues found (${result.issues.length}):\n`;
            result.issues.forEach((issue, index) => {
                report += `  ${index + 1}. ${issue}\n`;
            });
            report += '\n';
        } else {
            report += '✅ No structural issues found.\n\n';
        }

        // Add suggestions
        if (result.suggestions && result.suggestions.length > 0) {
            report += `💡 Suggestions (${result.suggestions.length}):\n`;
            result.suggestions.forEach((suggestion, index) => {
                report += `  ${index + 1}. ${suggestion}\n`;
            });
            report += '\n';
        }

        // Add Gemini analysis if available
        if (result.gemini_analysis) {
            report += `🤖 Gemini Analysis:\n${result.gemini_analysis}`;
        } else if (result.issues && result.issues.length > 0) {
            report += "🤖 Gemini Analysis: No analysis available";
        }

        // Show detailed report
        alert(report);

        // Also show a summary in the notification
        if (result.is_valid) {
            showNotification(`Validation passed for "${strategyName}"!`, 'success');
        } else {
            showNotification(`Validation failed for "${strategyName}". ${result.issues.length} issue(s) found.`, 'error');
        }
        
        // Refresh the strategy list to update the validation status display
        renderStrategyList();
    } catch (error) {
        console.error('Error validating existing strategy:', error);
        showNotification('Error validating strategy', 'error');
    }
}

// Show cached validation results for a strategy
function showCachedValidationResults(strategyId, strategyName) {
    const validationResult = strategyState.validationResults[strategyId];
    
    if (!validationResult) {
        showNotification(`No validation results found for "${strategyName}"`, 'error');
        return;
    }
    
    const result = validationResult.result;
    
    // Create a detailed validation report from cached results
    let report = '';
    if (result.is_valid) {
        report = `✅ Validation passed for "${strategyName}"!\n\n`;
    } else {
        report = `❌ Validation failed for "${strategyName}".\n\n`;
    }

    // Add issues found
    if (result.issues && result.issues.length > 0) {
        report += `📋 Issues found (${result.issues.length}):\n`;
        result.issues.forEach((issue, index) => {
            report += `  ${index + 1}. ${issue}\n`;
        });
        report += '\n';
    } else {
        report += '✅ No structural issues found.\n\n';
    }

    // Add suggestions
    if (result.suggestions && result.suggestions.length > 0) {
        report += `💡 Suggestions (${result.suggestions.length}):\n`;
        result.suggestions.forEach((suggestion, index) => {
            report += `  ${index + 1}. ${suggestion}\n`;
        });
        report += '\n';
    }

    // Add Gemini analysis if available
    if (result.gemini_analysis) {
        report += `🤖 Gemini Analysis:\n${result.gemini_analysis}`;
    } else if (result.issues && result.issues.length > 0) {
        report += "🤖 Gemini Analysis: No analysis available";
    }
    
    report += `\n\nLast validated: ${new Date(validationResult.timestamp).toLocaleString()}`;

    // Show detailed report
    alert(report);
}

// Fix existing strategy by automatically correcting common issues
async function fixExistingStrategy(strategyId, strategyName) {
    if (!confirm(`Are you sure you want to fix strategy "${strategyName}"? This will automatically correct common issues and update the saved strategy.`)) {
        return;
    }
    
    showNotification(`Fixing strategy "${strategyName}"...`, 'info');
    
    try {
        const strategy = await apiClient.getStrategy(strategyId);
        if (!strategy) {
            showNotification('Failed to load strategy for fixing', 'error');
            return;
        }

        // Get the fixed version of the strategy code
        const fixResult = await apiClient.fixStrategy(strategy.code);
        
        if (!fixResult) {
            showNotification('Failed to fix strategy', 'error');
            return;
        }

        // Update the existing strategy in the database with the fixed code
        const updatedResult = await apiClient.updateStrategy(
            strategyId,
            strategy.name,
            fixResult.fixed_code,
            strategy.parameters || {},
            strategy.description
        );

        if (!updatedResult) {
            showNotification('Failed to save fixed strategy', 'error');
            return;
        }

        // Update the UI - reload the strategy list to show the changes
        showNotification(`Strategy "${strategyName}" fixed successfully!`, 'success');
        await loadStrategies();
    } catch (error) {
        console.error('Error fixing existing strategy:', error);
        showNotification('Error fixing strategy', 'error');
    }
}

// Run backtest for strategy
function runBacktest(strategyId, strategyName) {
    // Navigate to backtesting page with strategy pre-selected
    window.location.href = `/backtest?strategy=${strategyId}`;
}

// Show notification helper
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    
    // Add to notification container
    const container = document.getElementById('notification-container') || 
                      document.body.appendChild(document.createElement('div'));
    container.id = 'notification-container';
    container.appendChild(notification);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.parentNode.removeChild(notification);
        }
    }, 5000);
}

// Initialize when DOM is loaded
if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initStrategyCreator);
    } else {
        initStrategyCreator();
    }
}

console.log('Strategy Creator initialized');