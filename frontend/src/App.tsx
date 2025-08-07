import React, { useState } from 'react';
import AnalyticsDashboard from './components/Analytics/AnalyticsDashboard';
import './App.css';

function App() {
  const [currentView, setCurrentView] = useState<'dashboard' | 'analytics'>('dashboard');

  if (currentView === 'analytics') {
    return (
      <div className="app-container">
        <nav className="app-nav">
          <h1>🛡️ Fraud Detection Platform</h1>
          <div className="nav-buttons">
            <button 
              onClick={() => setCurrentView('dashboard')} 
              className="nav-button"
            >
              📊 Dashboard
            </button>
            <button 
              onClick={() => setCurrentView('analytics')} 
              className="nav-button active"
            >
              🔬 Analytics
            </button>
          </div>
        </nav>
        <AnalyticsDashboard />
      </div>
    );
  }

  // Original dashboard content (keeping your existing dashboard)
  return (
    <div className="app-container">
      <nav className="app-nav">
        <h1>🛡️ Fraud Detection Platform</h1>
        <div className="nav-buttons">
          <button 
            onClick={() => setCurrentView('dashboard')} 
            className="nav-button active"
          >
            📊 Dashboard
          </button>
          <button 
            onClick={() => setCurrentView('analytics')} 
            className="nav-button"
          >
            🔬 Analytics
          </button>
        </div>
      </nav>

      <div className="App">
        <header className="App-header">
          <h2>Real-time Fraud Detection</h2>
        </header>
        
        {/* Your existing dashboard content will go here */}
        <main className="main-content">
          <div className="dashboard-grid">
            <div className="dashboard-card">
              <h3>🚀 Advanced Analytics Available!</h3>
              <p>Click the "Analytics" tab above to see:</p>
              <ul style={{textAlign: 'left'}}>
                <li>📊 Real-time fraud trend charts</li>
                <li>💰 Business impact & ROI analysis</li>
                <li>🎯 Model performance metrics</li>
                <li>🚨 Live fraud alerts</li>
              </ul>
              <button 
                onClick={() => setCurrentView('analytics')}
                style={{
                  background: '#4CAF50',
                  color: 'white',
                  border: 'none',
                  padding: '1rem 2rem',
                  borderRadius: '8px',
                  cursor: 'pointer',
                  fontSize: '1rem',
                  marginTop: '1rem'
                }}
              >
                🔬 View Advanced Analytics
              </button>
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}

export default App;
