import React, { useState, useEffect } from 'react';
import './App.css';
import AnalyticsDashboard from './components/Analytics/AnalyticsDashboard';

// Simple Live Demo Component (No WebSocket Issues)
const SimpleLiveDemo = () => {
  const [isRunning, setIsRunning] = useState(false);
  const [transactions, setTransactions] = useState<any[]>([]);
  const [stats, setStats] = useState({
    total: 0,
    fraud: 0,
    fraudPercentage: 0,
    avgAmount: 0,
    totalAmount: 0
  });

  // Generate a realistic transaction
  const generateTransaction = () => {
    const transactionId = `TXN_${Date.now()}_${Math.floor(Math.random() * 1000)}`;
    const amount = Math.floor(Math.random() * 4000) + 10;
    const fraudScore = Math.random() * 100;
    const isFraud = fraudScore > 75;
    
    const merchants = ['Amazon', 'Walmart', 'Target', 'Best Buy', 'Apple Store', 'Starbucks', 'McDonald\'s', 'Shell', 'CVS', 'Home Depot'];
    const devices = ['Mobile', 'Desktop', 'Tablet'];
    const paymentMethods = ['Visa ****1234', 'Mastercard ****5678', 'PayPal', 'Apple Pay'];
    
    return {
      id: transactionId,
      amount: amount,
      fraudScore: Math.round(fraudScore * 10) / 10,
      isFraud: isFraud,
      timestamp: new Date().toLocaleTimeString(),
      merchant: merchants[Math.floor(Math.random() * merchants.length)],
      userId: `USER_${Math.floor(Math.random() * 9000) + 1000}`,
      device: devices[Math.floor(Math.random() * devices.length)],
      payment: paymentMethods[Math.floor(Math.random() * paymentMethods.length)],
      status: isFraud ? '🚨 FRAUD' : '✅ NORMAL',
      riskLevel: fraudScore > 75 ? 'HIGH' : fraudScore > 40 ? 'MEDIUM' : 'LOW',
      location: `${['New York', 'Los Angeles', 'Chicago', 'Houston', 'Miami'][Math.floor(Math.random() * 5)]}, ${['NY', 'CA', 'IL', 'TX', 'FL'][Math.floor(Math.random() * 5)]}`
    };
  };

  // Start/stop the demo
  const toggleDemo = () => {
    setIsRunning(!isRunning);
    if (!isRunning) {
      // Clear previous data
      setTransactions([]);
      setStats({ total: 0, fraud: 0, fraudPercentage: 0, avgAmount: 0, totalAmount: 0 });
    }
  };

  // Process transactions when running
  useEffect(() => {
    if (!isRunning) return;

    const interval = setInterval(() => {
      const newTransaction = generateTransaction();
      
      setTransactions(prev => {
        const updated = [newTransaction, ...prev.slice(0, 14)]; // Keep last 15
        return updated;
      });
      
      setStats(prev => {
        const newTotal = prev.total + 1;
        const newFraud = prev.fraud + (newTransaction.isFraud ? 1 : 0);
        const newTotalAmount = prev.totalAmount + newTransaction.amount;
        return {
          total: newTotal,
          fraud: newFraud,
          fraudPercentage: Math.round((newFraud / newTotal) * 100 * 10) / 10,
          avgAmount: Math.round((newTotalAmount / newTotal) * 100) / 100,
          totalAmount: newTotalAmount
        };
      });
    }, 1500); // Every 1.5 seconds

    return () => clearInterval(interval);
  }, [isRunning]);

  return (
    <div style={{
      background: 'linear-gradient(135deg, #1e293b 0%, #334155 100%)',
      borderRadius: '16px',
      padding: '32px',
      margin: '20px 0',
      color: 'white',
      boxShadow: '0 20px 40px rgba(0, 0, 0, 0.4)'
    }}>
      <div style={{ 
        display: 'flex', 
        justifyContent: 'space-between', 
        alignItems: 'center',
        marginBottom: '24px'
      }}>
        <h3 style={{ 
          margin: 0, 
          display: 'flex', 
          alignItems: 'center', 
          gap: '12px',
          fontSize: '1.5rem',
          fontWeight: '700'
        }}>
          🔴 Live Fraud Detection Engine
          {isRunning && (
            <div style={{ 
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
              background: 'rgba(239, 68, 68, 0.2)',
              padding: '4px 12px',
              borderRadius: '20px',
              fontSize: '0.8rem'
            }}>
              <div style={{ 
                width: '8px', 
                height: '8px', 
                background: '#ef4444', 
                borderRadius: '50%',
                animation: 'pulse 1s infinite'
              }} />
              LIVE
            </div>
          )}
        </h3>

        <button
          onClick={toggleDemo}
          style={{
            background: isRunning 
              ? 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)' 
              : 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
            color: 'white',
            border: 'none',
            padding: '14px 28px',
            borderRadius: '10px',
            fontSize: '1rem',
            fontWeight: '600',
            cursor: 'pointer',
            transition: 'all 0.3s ease',
            boxShadow: '0 4px 15px rgba(0, 0, 0, 0.2)'
          }}
          onMouseOver={(e) => {
            e.currentTarget.style.transform = 'translateY(-2px)';
            e.currentTarget.style.boxShadow = '0 6px 20px rgba(0, 0, 0, 0.3)';
          }}
          onMouseOut={(e) => {
            e.currentTarget.style.transform = 'translateY(0)';
            e.currentTarget.style.boxShadow = '0 4px 15px rgba(0, 0, 0, 0.2)';
          }}
        >
          {isRunning ? '⏹️ Stop Detection' : '▶️ Start Live Detection'}
        </button>
      </div>

      {/* Live Statistics Dashboard */}
      <div style={{ 
        display: 'grid', 
        gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
        gap: '20px',
        marginBottom: '32px'
      }}>
        <div style={{
          background: 'linear-gradient(135deg, rgba(59, 130, 246, 0.2) 0%, rgba(37, 99, 235, 0.1) 100%)',
          padding: '20px',
          borderRadius: '12px',
          textAlign: 'center',
          border: '1px solid rgba(59, 130, 246, 0.3)'
        }}>
          <div style={{ fontSize: '2.5rem', fontWeight: 'bold', color: '#60a5fa' }}>{stats.total}</div>
          <div style={{ fontSize: '0.9rem', opacity: 0.8, marginTop: '4px' }}>Total Transactions</div>
        </div>
        
        <div style={{
          background: 'linear-gradient(135deg, rgba(239, 68, 68, 0.2) 0%, rgba(220, 38, 38, 0.1) 100%)',
          padding: '20px',
          borderRadius: '12px',
          textAlign: 'center',
          border: '1px solid rgba(239, 68, 68, 0.3)'
        }}>
          <div style={{ fontSize: '2.5rem', fontWeight: 'bold', color: '#f87171' }}>{stats.fraud}</div>
          <div style={{ fontSize: '0.9rem', opacity: 0.8, marginTop: '4px' }}>Fraud Detected</div>
        </div>
        
        <div style={{
          background: 'linear-gradient(135deg, rgba(245, 158, 11, 0.2) 0%, rgba(217, 119, 6, 0.1) 100%)',
          padding: '20px',
          borderRadius: '12px',
          textAlign: 'center',
          border: '1px solid rgba(245, 158, 11, 0.3)'
        }}>
          <div style={{ fontSize: '2.5rem', fontWeight: 'bold', color: '#fbbf24' }}>{stats.fraudPercentage}%</div>
          <div style={{ fontSize: '0.9rem', opacity: 0.8, marginTop: '4px' }}>Fraud Rate</div>
        </div>
        
        <div style={{
          background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.2) 0%, rgba(5, 150, 105, 0.1) 100%)',
          padding: '20px',
          borderRadius: '12px',
          textAlign: 'center',
          border: '1px solid rgba(16, 185, 129, 0.3)'
        }}>
          <div style={{ fontSize: '2.5rem', fontWeight: 'bold', color: '#34d399' }}>${stats.avgAmount}</div>
          <div style={{ fontSize: '0.9rem', opacity: 0.8, marginTop: '4px' }}>Avg Amount</div>
        </div>
      </div>

      {/* Live Transaction Feed */}
      <div style={{
        background: 'rgba(0, 0, 0, 0.4)',
        borderRadius: '12px',
        padding: '24px',
        border: '1px solid rgba(255, 255, 255, 0.1)'
      }}>
        <h4 style={{ margin: '0 0 20px 0', fontSize: '1.2rem', fontWeight: '600' }}>📊 Live Transaction Stream</h4>
        
        {transactions.length === 0 ? (
          <div style={{ 
            textAlign: 'center', 
            opacity: 0.6, 
            fontStyle: 'italic',
            padding: '40px',
            fontSize: '1.1rem'
          }}>
            {isRunning ? (
              <div>
                <div style={{ fontSize: '2rem', marginBottom: '12px' }}>⚡</div>
                Processing transactions in real-time...
              </div>
            ) : (
              <div>
                <div style={{ fontSize: '2rem', marginBottom: '12px' }}>🚀</div>
                Click "Start Live Detection" to begin monitoring fraud in real-time
              </div>
            )}
          </div>
        ) : (
          <div style={{ maxHeight: '400px', overflowY: 'auto' }}>
            {transactions.map((tx, index) => (
              <div key={tx.id} style={{
                display: 'grid',
                gridTemplateColumns: '2fr 1fr 1fr 1fr',
                gap: '16px',
                alignItems: 'center',
                padding: '16px',
                marginBottom: '12px',
                background: tx.isFraud 
                  ? 'linear-gradient(135deg, rgba(239, 68, 68, 0.15) 0%, rgba(220, 38, 38, 0.05) 100%)' 
                  : 'linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(5, 150, 105, 0.05) 100%)',
                border: `1px solid ${tx.isFraud ? 'rgba(239, 68, 68, 0.3)' : 'rgba(16, 185, 129, 0.3)'}`,
                borderRadius: '8px',
                fontSize: '0.9rem',
                animation: index === 0 ? 'slideIn 0.6s ease-out' : 'none'
              }}>
                <div>
                  <div style={{ fontWeight: 'bold', marginBottom: '4px' }}>{tx.id}</div>
                  <div style={{ opacity: 0.8, fontSize: '0.85rem' }}>
                    {tx.merchant} • {tx.location}
                  </div>
                  <div style={{ opacity: 0.7, fontSize: '0.8rem' }}>
                    {tx.device} • {tx.payment}
                  </div>
                </div>
                
                <div style={{ textAlign: 'center' }}>
                  <div style={{ fontSize: '1.1rem', fontWeight: 'bold' }}>${tx.amount}</div>
                  <div style={{ opacity: 0.8, fontSize: '0.85rem' }}>{tx.timestamp}</div>
                </div>
                
                <div style={{ textAlign: 'center' }}>
                  <div style={{ 
                    fontWeight: 'bold',
                    color: tx.riskLevel === 'HIGH' ? '#f87171' : tx.riskLevel === 'MEDIUM' ? '#fbbf24' : '#34d399'
                  }}>
                    {tx.riskLevel} RISK
                  </div>
                  <div style={{ opacity: 0.8, fontSize: '0.85rem' }}>Score: {tx.fraudScore}</div>
                </div>
                
                <div style={{ textAlign: 'center' }}>
                  <div style={{ 
                    fontWeight: 'bold',
                    fontSize: '1.1rem',
                    color: tx.isFraud ? '#f87171' : '#34d399'
                  }}>
                    {tx.status}
                  </div>
                  <div style={{ 
                    fontSize: '0.8rem', 
                    opacity: 0.8,
                    marginTop: '2px'
                  }}>
                    {tx.isFraud ? 'BLOCKED' : 'APPROVED'}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      <style>{`
        @keyframes pulse {
          0%, 100% { opacity: 1; transform: scale(1); }
          50% { opacity: 0.7; transform: scale(1.1); }
        }
        @keyframes slideIn {
          from {
            transform: translateY(-20px);
            opacity: 0;
          }
          to {
            transform: translateY(0);
            opacity: 1;
          }
        }
      `}</style>
    </div>
  );
};

// Main App Component
function App() {
  return (
    <div className="App">
      <header className="app-header">
        <h1>🛡️ Real-time Fraud Detection Platform</h1>
        <div className="mode-info">
          <span>📊 Analytics Dashboard + 🔴 Live Detection Engine</span>
        </div>
      </header>

      <main className="main-content">
        <div style={{ marginBottom: '40px' }}>
          <h2 style={{ color: '#e2e8f0', marginBottom: '8px', textAlign: 'left' }}>📊 Advanced Analytics Dashboard</h2>
          <p style={{ opacity: 0.8, marginBottom: '20px', textAlign: 'left' }}>
            Historical fraud detection insights and performance metrics
          </p>
          <AnalyticsDashboard />
        </div>

        <div>
          <h2 style={{ color: '#e2e8f0', marginBottom: '8px', textAlign: 'left' }}>🔴 Live Fraud Detection Engine</h2>
          <p style={{ opacity: 0.8, marginBottom: '20px', textAlign: 'left' }}>
            Real-time transaction monitoring with ML-powered fraud detection
          </p>
          <SimpleLiveDemo />
        </div>
      </main>

      <footer className="app-footer">
        <p>
          🛡️ Advanced fraud detection with real-time monitoring and comprehensive analytics • 
          Built with React, TypeScript, and Machine Learning
        </p>
      </footer>
    </div>
  );
}

export default App;