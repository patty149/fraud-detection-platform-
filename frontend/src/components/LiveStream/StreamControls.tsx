/**
 * Stream Controls Component
 * Provides controls for starting/stopping real-time streaming
 */
import React, { useState, useEffect } from 'react';
import websocketService from '../../services/websocket';
import './StreamControls.css';

interface StreamControlsProps {
  onStreamStart?: () => void;
  onStreamStop?: () => void;
  onConnectionChange?: (connected: boolean) => void;
}

const StreamControls: React.FC<StreamControlsProps> = ({
  onStreamStart,
  onStreamStop,
  onConnectionChange
}) => {
  const [isConnected, setIsConnected] = useState(false);
  const [isStreaming, setIsStreaming] = useState(false);
  const [streamRate, setStreamRate] = useState(30);
  const [connectionStatus, setConnectionStatus] = useState('disconnected');
  const [reconnectAttempts, setReconnectAttempts] = useState(0);

  useEffect(() => {
    // Setup WebSocket event listeners
    websocketService.on('connected', () => {
      setIsConnected(true);
      setConnectionStatus('connected');
      setReconnectAttempts(0);
      onConnectionChange?.(true);
    });

    websocketService.on('disconnected', () => {
      setIsConnected(false);
      setConnectionStatus('disconnected');
      setIsStreaming(false);
      onConnectionChange?.(false);
    });

    websocketService.on('stream_status', (data: any) => {
      if (data.status === 'starting' || data.status === 'started') {
        setIsStreaming(true);
        onStreamStart?.();
      } else if (data.status === 'stopped') {
        setIsStreaming(false);
        onStreamStop?.();
      }
    });

    websocketService.on('error', (data: any) => {
      setConnectionStatus('error');
      console.error('WebSocket error:', data.error);
    });

    websocketService.on('max_reconnect_reached', () => {
      setConnectionStatus('failed');
    });

    // Cleanup on unmount
    return () => {
      websocketService.off('connected');
      websocketService.off('disconnected');
      websocketService.off('stream_status');
      websocketService.off('error');
      websocketService.off('max_reconnect_reached');
    };
  }, [onConnectionChange, onStreamStart, onStreamStop]);

  // Track reconnection attempts
  useEffect(() => {
    const interval = setInterval(() => {
      setReconnectAttempts(websocketService.getReconnectAttempts());
    }, 1000);

    return () => clearInterval(interval);
  }, []);

  const handleConnect = async () => {
    try {
      setConnectionStatus('connecting');
      await websocketService.connect();
    } catch (error) {
      console.error('Failed to connect:', error);
      setConnectionStatus('error');
    }
  };

  const handleDisconnect = () => {
    websocketService.disconnect();
    setIsConnected(false);
    setIsStreaming(false);
    setConnectionStatus('disconnected');
  };

  const handleStartStream = () => {
    if (isConnected) {
      websocketService.startStreaming(streamRate);
    }
  };

  const handleStopStream = () => {
    if (isConnected) {
      websocketService.stopStreaming();
    }
  };

  const handleRateChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    setStreamRate(parseInt(e.target.value));
  };

  const getStatusColor = () => {
    switch (connectionStatus) {
      case 'connected': return '#10B981'; // green
      case 'connecting': return '#F59E0B'; // yellow
      case 'error': return '#EF4444'; // red
      case 'failed': return '#7C2D12'; // dark red
      default: return '#6B7280'; // gray
    }
  };

  const getStatusText = () => {
    switch (connectionStatus) {
      case 'connected': return '🟢 Connected';
      case 'connecting': return '🟡 Connecting...';
      case 'error': return '🔴 Connection Error';
      case 'failed': return '❌ Connection Failed';
      default: return '⚪ Disconnected';
    }
  };

  return (
    <div className="stream-controls">
      <div className="controls-header">
        <h3>🔌 Real-time Stream Controls</h3>
        <div className="connection-status" style={{ color: getStatusColor() }}>
          {getStatusText()}
          {reconnectAttempts > 0 && (
            <span className="reconnect-info">
              (Attempt {reconnectAttempts}/5)
            </span>
          )}
        </div>
      </div>

      <div className="controls-section">
        <div className="connection-controls">
          <h4>Connection</h4>
          <div className="button-group">
            <button
              onClick={handleConnect}
              disabled={isConnected || connectionStatus === 'connecting'}
              className="btn btn-connect"
            >
              {connectionStatus === 'connecting' ? '⏳ Connecting...' : '🔌 Connect'}
            </button>
            <button
              onClick={handleDisconnect}
              disabled={!isConnected}
              className="btn btn-disconnect"
            >
              ⏹️ Disconnect
            </button>
          </div>
        </div>

        <div className="stream-controls-section">
          <h4>Stream Controls</h4>
          <div className="rate-selector">
            <label htmlFor="stream-rate">Transaction Rate:</label>
            <select
              id="stream-rate"
              value={streamRate}
              onChange={handleRateChange}
              disabled={isStreaming}
            >
              <option value={10}>🐌 Slow (10/min)</option>
              <option value={30}>⚡ Medium (30/min)</option>
              <option value={60}>🚀 Fast (60/min)</option>
              <option value={120}>💨 Ultra Fast (120/min)</option>
            </select>
          </div>

          <div className="button-group">
            <button
              onClick={handleStartStream}
              disabled={!isConnected || isStreaming}
              className="btn btn-start"
            >
              {isStreaming ? '🔄 Streaming...' : '▶️ Start Stream'}
            </button>
            <button
              onClick={handleStopStream}
              disabled={!isConnected || !isStreaming}
              className="btn btn-stop"
            >
              ⏹️ Stop Stream
            </button>
          </div>
        </div>

        {isStreaming && (
          <div className="streaming-indicator">
            <div className="pulse-dot"></div>
            <span>🔴 LIVE - Processing {streamRate} transactions/minute</span>
          </div>
        )}
      </div>

      <div className="controls-info">
        <p>💡 <strong>Tip:</strong> Start with Medium rate (30/min) for optimal performance</p>
        <p>🎯 <strong>Demo Mode:</strong> All transactions are synthetic data</p>
      </div>
    </div>
  );
};

export default StreamControls;