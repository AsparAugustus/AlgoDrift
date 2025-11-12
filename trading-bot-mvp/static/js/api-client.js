/**
 * API Client for trading bot backend
 * Handles all communication with FastAPI backend
 */

class APIClient {
    constructor(baseURL = '/api') {
        this.baseURL = baseURL;
        this.wsURL = window.location.protocol === 'https:' ? 'wss:' : 'ws:' + '//' + window.location.host;
    }

    // ===== STRATEGIES =====

    async getStrategies() {
        try {
            const response = await fetch(`${this.baseURL}/strategies/`);
            if (!response.ok) throw new Error('Failed to fetch strategies');
            return await response.json();
        } catch (error) {
            console.error('Error fetching strategies:', error);
            return [];
        }
    }

    async getStrategy(strategyId) {
        try {
            const response = await fetch(`${this.baseURL}/strategies/${strategyId}`);
            if (!response.ok) throw new Error('Strategy not found');
            return await response.json();
        } catch (error) {
            console.error('Error fetching strategy:', error);
            return null;
        }
    }

    async createStrategy(name, code, params, description = '') {
        try {
            const response = await fetch(`${this.baseURL}/strategies/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ name, code, params, description })
            });
            
            if (!response.ok) {
                // Try to get error details from response
                let errorMessage = 'Failed to create strategy';
                try {
                    const errorData = await response.json();
                    errorMessage = errorData.detail || errorMessage;
                } catch (e) {
                    // If response isn't JSON, use status text
                    errorMessage = response.statusText || errorMessage;
                }
                throw new Error(errorMessage);
            }
            
            return await response.json();
        } catch (error) {
            console.error('Error creating strategy:', error);
            return null;
        }
    }

    async deleteStrategy(strategyId) {
        try {
            const response = await fetch(`${this.baseURL}/strategies/${strategyId}`, {
                method: 'DELETE'
            });
            return response.ok;
        } catch (error) {
            console.error('Error deleting strategy:', error);
            return false;
        }
    }

    // ===== BACKTESTING =====

    async runBacktest(strategyId, symbol, startDate, endDate, initialCapital = 10000) {
        try {
            const response = await fetch(`${this.baseURL}/backtest/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    strategy_id: strategyId,
                    symbol: symbol,
                    start_date: startDate,
                    end_date: endDate,
                    initial_capital: initialCapital
                })
            });
            if (!response.ok) throw new Error('Backtest failed');
            return await response.json();
        } catch (error) {
            console.error('Error running backtest:', error);
            return null;
        }
    }

    async getBacktestResults(resultId) {
        try {
            const response = await fetch(`${this.baseURL}/backtest/${resultId}`);
            if (!response.ok) throw new Error('Results not found');
            return await response.json();
        } catch (error) {
            console.error('Error fetching backtest results:', error);
            return null;
        }
    }

    // ===== TRADING =====

    async getPositions() {
        try {
            const response = await fetch(`${this.baseURL}/trading/positions/`);
            if (!response.ok) throw new Error('Failed to fetch positions');
            return await response.json();
        } catch (error) {
            console.error('Error fetching positions:', error);
            return [];
        }
    }

    async placeOrder(symbol, side, quantity, price) {
        try {
            const response = await fetch(`${this.baseURL}/trading/place_order/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ symbol, side, quantity, price })
            });
            if (!response.ok) throw new Error('Failed to place order');
            return await response.json();
        } catch (error) {
            console.error('Error placing order:', error);
            return null;
        }
    }

    // ===== DATA =====

    async getOHLCV(symbol, timeframe, limit = 100) {
        try {
            const response = await fetch(`${this.baseURL}/data/ohlcv/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ symbol, timeframe, limit })
            });
            if (!response.ok) throw new Error('Failed to fetch OHLCV data');
            return await response.json();
        } catch (error) {
            console.error('Error fetching OHLCV data:', error);
            return [];
        }
    }

    // ===== HEALTH =====

    async healthCheck() {
        try {
            const response = await fetch(`${this.baseURL}/health/`);
            if (!response.ok) throw new Error('Health check failed');
            return await response.json();
        } catch (error) {
            console.error('Health check error:', error);
            return null;
        }
    }
    
    // ===== VALIDATION =====
    
    async validateStrategy(code) {
        try {
            const response = await fetch(`${this.baseURL}/strategies/validate`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ code: code })
            });
            if (!response.ok) throw new Error('Strategy validation failed');
            return await response.json();
        } catch (error) {
            console.error('Error validating strategy:', error);
            return null;
        }
    }
    
    async validateStrategyDetailed(code) {
        try {
            const response = await fetch(`${this.baseURL}/strategy-validation/validate`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ code: code })
            });
            if (!response.ok) throw new Error('Strategy validation failed');
            return await response.json();
        } catch (error) {
            console.error('Error validating strategy:', error);
            return null;
        }
    }
    
    async fixStrategy(code) {
        try {
            const response = await fetch(`${this.baseURL}/strategy-validation/fix`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ code: code })
            });
            if (!response.ok) throw new Error('Strategy fixing failed');
            return await response.json();
        } catch (error) {
            console.error('Error fixing strategy:', error);
            return null;
        }
    }

    async updateStrategy(strategyId, name, code, params = {}, description = '') {
        try {
            const response = await fetch(`${this.baseURL}/strategies/${strategyId}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    name: name,
                    code: code,
                    params: params,
                    description: description
                })
            });
            if (!response.ok) {
                const errorData = await response.json().catch(() => ({ detail: 'Unknown error' }));
                throw new Error(errorData.detail || 'Update strategy failed');
            }
            return await response.json();
        } catch (error) {
            console.error('Error updating strategy:', error);
            return null;
        }
    }

    // ===== AI STRATEGY GENERATION WITH PROGRESS =====

    async generateStrategyWithAI(description) {
        try {
            const response = await fetch(`${this.baseURL}/ai/generate-strategy`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ description: description })
            });
            if (!response.ok) {
                const errorData = await response.json().catch(() => ({ detail: 'Unknown error' }));
                throw new Error(errorData.detail || 'AI strategy generation failed');
            }
            return await response.json();
        } catch (error) {
            console.error('Error initiating AI strategy generation:', error);
            return null;
        }
    }

    async getGenerationProgress(taskId) {
        try {
            const response = await fetch(`${this.baseURL}/ai/strategy-generation-progress/${taskId}`);
            if (!response.ok) {
                const errorData = await response.json().catch(() => ({ detail: 'Unknown error' }));
                throw new Error(errorData.detail || 'Failed to get progress');
            }
            return await response.json();
        } catch (error) {
            console.error('Error getting generation progress:', error);
            return null;
        }
    }

    // Function to generate strategy with progress tracking
    async generateStrategyWithProgress(description, onProgressCallback) {
        // Initiate generation
        const initResult = await this.generateStrategyWithAI(description);
        if (!initResult) {
            throw new Error('Failed to initiate strategy generation');
        }

        const taskId = initResult.task_id;
        let status = null;

        // Poll for progress until completion
        while (true) {
            status = await this.getGenerationProgress(taskId);
            if (!status) {
                throw new Error('Failed to get progress status');
            }

            // Call the progress callback
            if (onProgressCallback) {
                onProgressCallback({
                    progress: status.progress,
                    stage: status.stage,
                    message: status.message,
                    status: status.status
                });
            }

            // Check if complete
            if (status.status === 'completed') {
                return status.result; // Return the generated strategy
            } else if (status.status === 'failed') {
                throw new Error(`Strategy generation failed: ${status.error}`);
            }

            // Wait before next check (to avoid overwhelming the server)
            await new Promise(resolve => setTimeout(resolve, 1000)); // 1 second delay
        }
    }
}

// Create global instance
const apiClient = new APIClient();