/**
 * Simple WebSocket service for real-time fraud detection
 * Uses native WebSocket API for direct connection to FastAPI backend
 */

export interface Transaction {
  transaction_id: string;
  user_id: number;
  merchant_id: number;
  amount: number;
  currency: string;
  device_type: string;
  payment_method: string;
  timestamp: string;
}

export interface FraudPrediction {
  fraud_score: number;
  risk_category: 'low' | 'medium' | 'high';
  fraud_prediction: boolean;
  confidence: number;
  recommendation: string;
}

export interface TransactionUpdate {
  transaction: Transaction;
  prediction: FraudPrediction;
  stats: StreamStats;
  transaction_id: string;
}

export interface StreamStats {
  total_transactions: number;
  fraud_detected: number;
  fraud_percentage: number;
  transactions_per_minute: number;
  last_update: string | null;
}

export interface FraudAlert {
  transaction: Transaction;
  prediction: FraudPrediction;
  alert_level: 'low' | 'medium' | 'high';
  message: string;
}

export interface WebSocketMessage {
  type: string;
  data?: any;
  timestamp: string;
  broadcast_timestamp?: string;
  active_connections?: number;
}

export type WebSocketEventCallback = (data: any) => void;

class SimpleWebSocketService {
  private ws: WebSocket | null = null;
  private url: string;
  private isConnected: boolean = false;
  private reconnectAttempts: number = 0;
  private maxReconnectAttempts: number = 5;
  private reconnectInterval: number = 3000;
  private eventCallbacks: Map<string, WebSocketEventCallback[]> = new Map();

  constructor(url: string = 'ws://localhost:8000/api/ws') {
    this.url = url;
  }

  /**
   * Connect to WebSocket server
   */
  connect(): Promise<void> {
    return new Promise((resolve, reject) => {
      try {
        console.log('🔌 Connecting to WebSocket:', this.url);
        this.ws = new WebSocket(this.url);

        this.ws.onopen = () => {
          console.log('🚀 Connected to fraud detection WebSocket');
          this.isConnected = true;
          this.reconnectAttempts = 0;
          this.emitEvent('connected', { status: 'connected' });
          resolve();
        };

        this.ws.onclose = () => {
          console.log('🔌 WebSocket connection closed');
          this.isConnected = false;
          this.emitEvent('disconnected', { status: 'disconnected' });
          this.handleReconnect();
        };

        this.ws.onerror = (error) => {
          console.error('❌ WebSocket error:', error);
          this.emitEvent('error', { error: 'Connection failed' });
          reject(error);
        };

        this.ws.onmessage = (event) => {
          try {
            const message: WebSocketMessage = JSON.parse(event.data);
            console.log('📨 Received message:', message.type);
            this.handleMessage(message);
          } catch (error) {
            console.error('Error parsing WebSocket message:', error);
          }
        };

      } catch (error) {
        console.error('Failed to initialize WebSocket:', error);
        reject(error);
      }
    });
  }

  /**
   * Handle incoming WebSocket messages
   */
  private handleMessage(message: WebSocketMessage): void {
    // Emit the general message event
    this.emitEvent('message', message);
    
    // Emit specific event based on message type
    switch (message.type) {
      case 'transaction_update':
        console.log('📊 Transaction update:', message.data?.transaction_id);
        this.emitEvent('transaction_update', message.data);
        break;
        
      case 'fraud_alert':
        console.log('🚨 Fraud alert:', message.data?.alert_level);
        this.emitEvent('fraud_alert', message.data);
        break;
        
      case 'metrics_update':
        console.log('📈 Metrics update received');
        this.emitEvent('metrics_update', message.data);
        break;
        
      case 'stream_status':
        console.log('🔄 Stream status:', message.data?.status);
        this.emitEvent('stream_status', message.data);
        break;
        
      case 'connection_status':
        console.log('🔗 Connection status:', message.data?.status);
        this.emitEvent('connection_status', message.data);
        break;
        
      case 'initial_data':
        console.log('🎯 Initial data received');
        this.emitEvent('initial_data', message.data);
        break;
        
      default:
        // Emit the message type as event name
        this.emitEvent(message.type, message.data || message);
    }
  }

  /**
   * Handle reconnection logic
   */
  private handleReconnect(): void {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++;
      console.log(`🔄 Attempting to reconnect (${this.reconnectAttempts}/${this.maxReconnectAttempts})`);
      
      setTimeout(() => {
        this.connect().catch(() => {
          console.log('Reconnection failed, will retry...');
        });
      }, this.reconnectInterval);
    } else {
      console.error('❌ Max reconnection attempts reached');
      this.emitEvent('max_reconnect_reached', {});
    }
  }

  /**
   * Send message to server
   */
  send(type: string, data?: any): void {
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN) {
      console.warn('⚠️ Cannot send message: WebSocket not connected');
      return;
    }

    const message = {
      type,
      data,
      timestamp: new Date().toISOString()
    };

    this.ws.send(JSON.stringify(message));
    console.log('📤 Sent message:', type);
  }

  /**
   * Start transaction streaming
   */
  startStreaming(rate: number = 30): void {
    console.log(`🚀 Starting stream at ${rate} transactions/minute`);
    this.send('start_stream', { rate });
  }

  /**
   * Stop transaction streaming
   */
  stopStreaming(): void {
    console.log('⏹️ Stopping stream');
    this.send('stop_stream');
  }

  /**
   * Get current statistics
   */
  getStats(): void {
    this.send('get_stats');
  }

  /**
   * Reset statistics
   */
  resetStats(): void {
    this.send('reset_stats');
  }

  /**
   * Send ping to check connection
   */
  ping(): void {
    this.send('ping');
  }

  /**
   * Subscribe to events
   */
  on(event: string, callback: WebSocketEventCallback): void {
    if (!this.eventCallbacks.has(event)) {
      this.eventCallbacks.set(event, []);
    }
    this.eventCallbacks.get(event)!.push(callback);
  }

  /**
   * Unsubscribe from events
   */
  off(event: string, callback?: WebSocketEventCallback): void {
    if (!this.eventCallbacks.has(event)) return;

    if (callback) {
      const callbacks = this.eventCallbacks.get(event)!;
      const index = callbacks.indexOf(callback);
      if (index > -1) {
        callbacks.splice(index, 1);
      }
    } else {
      this.eventCallbacks.delete(event);
    }
  }

  /**
   * Emit event to all subscribers
   */
  private emitEvent(event: string, data: any): void {
    if (this.eventCallbacks.has(event)) {
      this.eventCallbacks.get(event)!.forEach(callback => {
        try {
          callback(data);
        } catch (error) {
          console.error(`Error in event callback for ${event}:`, error);
        }
      });
    }
  }

  /**
   * Disconnect from WebSocket
   */
  disconnect(): void {
    if (this.ws) {
      this.ws.close();
      this.ws = null;
      this.isConnected = false;
      console.log('🔌 WebSocket disconnected');
    }
  }

  /**
   * Get connection status
   */
  getConnectionStatus(): boolean {
    return this.isConnected && this.ws?.readyState === WebSocket.OPEN;
  }

  /**
   * Get number of reconnection attempts
   */
  getReconnectAttempts(): number {
    return this.reconnectAttempts;
  }
}

// Export singleton instance
export const websocketService = new SimpleWebSocketService();
export default websocketService;