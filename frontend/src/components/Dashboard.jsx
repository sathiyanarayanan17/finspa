import React from 'react';

function Dashboard({ stats }) {
  const cards = [
    {
      title: 'Total Transactions',
      value: stats.total_transactions.toLocaleString(),
      icon: '📊',
      color: '#3b82f6'
    },
    {
      title: 'Blocked (Fraud)',
      value: stats.blocked_transactions.toLocaleString(),
      icon: '🚫',
      color: '#ef4444'
    },
    {
      title: 'Amount Processed',
      value: `₹${(stats.total_amount_processed / 100000).toFixed(1)}L`,
      icon: '💰',
      color: '#10b981'
    },
    {
      title: 'Amount Blocked',
      value: `₹${(stats.total_amount_blocked / 100000).toFixed(1)}L`,
      icon: '🛡️',
      color: '#f59e0b'
    },
    {
      title: 'Avg Risk Score',
      value: `${(stats.avg_risk_score * 100).toFixed(1)}%`,
      icon: '⚡',
      color: stats.avg_risk_score > 0.3 ? '#ef4444' : '#10b981'
    },
    {
      title: 'Detection Rate',
      value: `${stats.fraud_detection_rate}%`,
      icon: '🎯',
      color: '#8b5cf6'
    },
    {
      title: 'False Positive Rate',
      value: `${stats.false_positive_rate}%`,
      icon: '📉',
      color: '#06b6d4'
    },
    {
      title: 'Avg Latency',
      value: `${stats.avg_processing_time_ms}ms`,
      icon: '⏱️',
      color: stats.avg_processing_time_ms < 100 ? '#10b981' : '#f59e0b'
    }
  ];

  return (
    <div style={{ 
      display: 'grid', 
      gridTemplateColumns: 'repeat(4, 1fr)', 
      gap: '15px',
      marginBottom: '20px'
    }}>
      {cards.map((card, i) => (
        <div key={i} style={{
          background: '#1e293b',
          borderRadius: '12px',
          padding: '20px',
          border: '1px solid #334155',
          borderLeft: `4px solid ${card.color}`,
          transition: 'transform 0.2s'
        }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
            <div>
              <p style={{ color: '#94a3b8', fontSize: '13px', marginBottom: '6px' }}>{card.title}</p>
              <p style={{ color: '#f8fafc', fontSize: '22px', fontWeight: '700' }}>{card.value}</p>
            </div>
            <span style={{ fontSize: '28px' }}>{card.icon}</span>
          </div>
        </div>
      ))}
    </div>
  );
}

export default Dashboard;
