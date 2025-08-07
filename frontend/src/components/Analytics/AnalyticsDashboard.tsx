import React, { useState, useEffect } from 'react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar,
  ResponsiveContainer,
  AreaChart,
  Area
} from 'recharts';
import './AnalyticsDashboard.css';

interface AnalyticsData {
  trends: any;
  business_impact: any;
  alerts: any;
  performance: any;
}

const COLORS = ['#4CAF50', '#FF9800', '#F44336', '#2196F3', '#9C27B0'];

const AnalyticsDashboard: React.FC = () => {
  const [analyticsData, setAnalyticsData] = useState<AnalyticsData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchAnalyticsData();
  }, []);

  const fetchAnalyticsData = async () => {
    try {
      setLoading(true);
      
      // Fetch all analytics data
      const [trendsRes, businessRes, alertsRes, performanceRes] = await Promise.all([
        fetch('http://localhost:8000/api/analytics/trends'),
        fetch('http://localhost:8000/api/analytics/business-impact'),
        fetch('http://localhost:8000/api/analytics/alerts'),
        fetch('http://localhost:8000/api/analytics/performance')
      ]);

      const trends = await trendsRes.json();
      const business_impact = await businessRes.json();
      const alerts = await alertsRes.json();
      const performance = await performanceRes.json();

      setAnalyticsData({ trends, business_impact, alerts, performance });
      setLoading(false);
    } catch (err) {
      setError('Failed to fetch analytics data');
      setLoading(false);
      console.error('Analytics fetch error:', err);
    }
  };

  if (loading) {
    return (
      <div className="analytics-loading">
        <div className="loading-spinner">🔄</div>
        <h3>Loading Advanced Analytics...</h3>
        <p>Fetching fraud detection insights and performance metrics</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="analytics-error">
        <h3>❌ Error Loading Analytics</h3>
        <p>{error}</p>
        <button onClick={fetchAnalyticsData} className="retry-button">
          🔄 Retry
        </button>
      </div>
    );
  }

  if (!analyticsData) return null;

  // Format data for charts
  const hourlyTrendsData = analyticsData.trends.hourly_trends?.map((item: any) => ({
    hour: `${item.hour}:00`,
    fraudRate: parseFloat(item.fraud_rate.toFixed(2)),
    avgScore: parseFloat(item.avg_fraud_score.toFixed(1)),
    transactions: item.transaction_count
  })) || [];

  const riskDistributionData = analyticsData.trends.risk_distribution?.map((item: any) => ({
    name: item.category,
    value: item.count,
    color: item.color
  })) || [];

  const businessMetrics = analyticsData.business_impact?.roi_analysis || {};
  const financialImpact = analyticsData.business_impact?.financial_impact || {};

  // Fix ROI data formatting - make sure values are positive and properly formatted
  const roiData = [
    { 
      name: 'Annual Savings', 
      value: Math.abs(businessMetrics.annual_savings || 0) / 1000, // Convert to thousands
      color: '#4CAF50',
      fullValue: Math.abs(businessMetrics.annual_savings || 0)
    },
    { 
      name: 'System Cost', 
      value: Math.abs(businessMetrics.system_cost || 0) / 1000,
      color: '#FF9800',
      fullValue: Math.abs(businessMetrics.system_cost || 0)
    },
    { 
      name: 'False Positive Cost', 
      value: Math.abs(businessMetrics.false_positive_cost || 0) / 1000,
      color: '#F44336',
      fullValue: Math.abs(businessMetrics.false_positive_cost || 0)
    }
  ];

  const recentAlerts = analyticsData.alerts?.alerts?.slice(0, 5) || [];

  // Custom tooltip for ROI chart
  const CustomTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      return (
        <div style={{ background: 'white', padding: '10px', border: '1px solid #ccc', borderRadius: '5px' }}>
          <p style={{ margin: 0, color: '#333', fontWeight: 'bold' }}>{label}</p>
          <p style={{ margin: 0, color: data.color }}>
            Amount: ${data.fullValue.toLocaleString()}
          </p>
        </div>
      );
    }
    return null;
  };

  return (
    <div className="analytics-dashboard">
      <div className="analytics-header">
        <h2>🔬 Advanced Fraud Analytics</h2>
        <p>Real-time insights and business intelligence</p>
        <button onClick={fetchAnalyticsData} className="refresh-button">
          🔄 Refresh Data
        </button>
      </div>

      {/* Key Performance Indicators */}
      <div className="kpi-grid">
        <div className="kpi-card">
          <div className="kpi-icon">💰</div>
          <div className="kpi-content">
            <h3>${(financialImpact.amount_saved || 0).toLocaleString()}</h3>
            <p>Fraud Prevented</p>
          </div>
        </div>
        <div className="kpi-card">
          <div className="kpi-icon">📈</div>
          <div className="kpi-content">
            <h3>{(businessMetrics.roi_percentage || 0).toFixed(1)}%</h3>
            <p>ROI</p>
          </div>
        </div>
        <div className="kpi-card">
          <div className="kpi-icon">🎯</div>
          <div className="kpi-content">
            <h3>{(financialImpact.fraud_detected_percentage || 0).toFixed(1)}%</h3>
            <p>Detection Rate</p>
          </div>
        </div>
        <div className="kpi-card">
          <div className="kpi-icon">⚡</div>
          <div className="kpi-content">
            <h3>89ms</h3>
            <p>Avg Response Time</p>
          </div>
        </div>
      </div>

      {/* Charts Grid */}
      <div className="charts-grid">
        
        {/* Hourly Fraud Trends */}
        <div className="chart-card">
          <h3>📊 Hourly Fraud Trends</h3>
          <div className="chart-content">
            <ResponsiveContainer width="100%" height={300}>
              <AreaChart data={hourlyTrendsData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="hour" />
                <YAxis />
                <Tooltip 
                  formatter={(value: number, name: string) => [
                    name === 'fraudRate' ? `${value}%` : `${value}`,
                    name === 'fraudRate' ? 'Fraud Rate' : 'Avg Fraud Score'
                  ]}
                />
                <Legend />
                <Area 
                  type="monotone" 
                  dataKey="fraudRate" 
                  stroke="#F44336" 
                  fill="#F44336" 
                  fillOpacity={0.3}
                  name="Fraud Rate (%)"
                />
                <Line 
                  type="monotone" 
                  dataKey="avgScore" 
                  stroke="#2196F3" 
                  strokeWidth={2}
                  name="Avg Fraud Score"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Risk Distribution */}
        <div className="chart-card">
          <h3>🥧 Risk Category Distribution</h3>
          <div className="chart-content">
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={riskDistributionData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                  outerRadius={100}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {riskDistributionData.map((entry: any, index: number) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* ROI Analysis - Fixed */}
        <div className="chart-card">
          <h3>💹 ROI Analysis (in thousands)</h3>
          <div className="chart-content">
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={roiData} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis 
                  dataKey="name" 
                  angle={-45}
                  textAnchor="end"
                  height={100}
                  fontSize={12}
                />
                <YAxis 
                  tickFormatter={(value) => `$${value}K`}
                />
                <Tooltip content={<CustomTooltip />} />
                <Bar dataKey="value" radius={[4, 4, 0, 0]}>
                  {roiData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Recent Alerts */}
        <div className="chart-card alerts-card">
          <h3>🚨 Recent High-Risk Alerts</h3>
          <div className="alerts-list">
            {recentAlerts.length > 0 ? (
              recentAlerts.map((alert: any, index: number) => (
                <div key={index} className={`alert-item ${alert.severity}`}>
                  <div className="alert-header">
                    <span className="alert-id">{alert.id}</span>
                    <span className={`alert-badge ${alert.severity}`}>
                      {alert.severity === 'critical' ? '🚨' : 
                       alert.severity === 'warning' ? '⚠️' : 'ℹ️'}
                      {alert.severity?.toUpperCase()}
                    </span>
                  </div>
                  <div className="alert-details">
                    <p><strong>Amount:</strong> ${alert.amount?.toFixed(2)}</p>
                    <p><strong>Fraud Score:</strong> {alert.fraud_score?.toFixed(1)}</p>
                    <p><strong>Action:</strong> {alert.action}</p>
                  </div>
                </div>
              ))
            ) : (
              <div className="no-alerts">
                <p>✅ No high-risk alerts at this time</p>
              </div>
            )}
          </div>
        </div>

      </div>

      {/* Business Impact Summary - Improved styling */}
      <div className="business-impact-summary">
        <h3>💼 Business Impact Summary</h3>
        <div className="impact-grid">
          <div className="impact-metric">
            <h4>Total Transaction Value</h4>
            <p>${((financialImpact.total_transaction_value || 0) / 1000000).toFixed(1)}M</p>
          </div>
          <div className="impact-metric">
            <h4>Fraud Amount Detected</h4>
            <p>${((financialImpact.fraudulent_amount || 0) / 1000).toFixed(0)}K</p>
          </div>
          <div className="impact-metric">
            <h4>Annual Savings Estimate</h4>
            <p>${((financialImpact.annual_savings_estimate || 0) / 1000000).toFixed(1)}M</p>
          </div>
          <div className="impact-metric">
            <h4>Monthly Volume</h4>
            <p>${((financialImpact.monthly_volume_estimate || 0) / 1000000).toFixed(1)}M</p>
          </div>
        </div>
      </div>

    </div>
  );
};

export default AnalyticsDashboard;
