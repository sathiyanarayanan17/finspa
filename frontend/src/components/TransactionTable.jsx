import React from 'react';

function TransactionTable({ transactions }) {
  const getRiskBadge = (riskLevel) => {
    const styles = {
      low: { bg: '#064e3b', color: '#34d399', text: 'LOW' },
      medium: { bg: '#78350f', color: '#fbbf24', text: 'MEDIUM' },
      high: { bg: '#7f1d1d', color: '#f87171', text: 'HIGH' },
      critical: { bg: '#4c0519', color: '#fb7185', text: 'CRITICAL' }
    };
    const style = styles[riskLevel] || styles.low;
    return (
      <span style={{
        padding: '3px 8px', borderRadius: '4px', fontSize: '11px',
        fontWeight: '600', background: style.bg, color: style.color
      }}>
        {style.text}
      </span>
    );
  };

  const getDecisionBadge = (decision) => {
    const configs = {
      APPROVE: { icon: '✅', color: '#10b981' },
      BLOCK: { icon: '🚫', color: '#ef4444' },
      CHALLENGE: { icon: '⚠️', color: '#f59e0b' }
    };
    const config = configs[decision] || configs.APPROVE;
    return (
      <span style={{ color: config.color, fontWeight: '600', fontSize: '13px' }}>
        {config.icon} {decision}
      </span>
    );
  };

  return (
    <div style={{
      background: '#1e293b', borderRadius: '12px', padding: '20px',
      border: '1px solid #334155', marginTop: '20px'
    }}>
      <h3 style={{ color: '#f8fafc', marginBottom: '15px' }}>
        📋 Recent Transactions
      </h3>
      
      <div style={{ overflowX: 'auto' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse' }}>
          <thead>
            <tr style={{ borderBottom: '1px solid #334155' }}>
              {['Transaction ID', 'User', 'Amount', 'Category', 'City', 'Risk Score', 'Risk Level', 'Decision', 'Latency'].map(h => (
                <th key={h} style={{ 
                  padding: '10px 12px', textAlign: 'left', color: '#94a3b8',
                  fontSize: '12px', fontWeight: '600', textTransform: 'uppercase'
                }}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {transactions.slice(0, 20).map((txn, i) => (
              <tr key={i} style={{ 
                borderBottom: '1px solid #1e293b',
                background: txn.is_blocked ? '#1a0000' : 'transparent'
              }}>
                <td style={{ padding: '10px 12px', fontSize: '12px', color: '#cbd5e1', fontFamily: 'monospace' }}>
                  {txn.transaction_id?.slice(0, 16)}...
                </td>
                <td style={{ padding: '10px 12px', fontSize: '13px', color: '#e2e8f0' }}>
                  {txn.user_id}
                </td>
                <td style={{ padding: '10px 12px', fontSize: '13px', color: '#f8fafc', fontWeight: '600' }}>
                  ₹{txn.amount?.toLocaleString()}
                </td>
                <td style={{ padding: '10px 12px', fontSize: '12px', color: '#94a3b8' }}>
                  {txn.merchant_category}
                </td>
                <td style={{ padding: '10px 12px', fontSize: '12px', color: '#94a3b8' }}>
                  {txn.city}
                </td>
                <td style={{ padding: '10px 12px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <div style={{ 
                      width: '60px', height: '6px', borderRadius: '3px', 
                      background: '#334155', overflow: 'hidden' 
                    }}>
                      <div style={{ 
                        width: `${(txn.risk_score || 0) * 100}%`, height: '100%',
                        background: txn.risk_score > 0.7 ? '#ef4444' : txn.risk_score > 0.4 ? '#f59e0b' : '#10b981',
                        borderRadius: '3px'
                      }} />
                    </div>
                    <span style={{ fontSize: '12px', color: '#cbd5e1' }}>
                      {((txn.risk_score || 0) * 100).toFixed(0)}%
                    </span>
                  </div>
                </td>
                <td style={{ padding: '10px 12px' }}>{getRiskBadge(txn.risk_level)}</td>
                <td style={{ padding: '10px 12px' }}>{getDecisionBadge(txn.decision)}</td>
                <td style={{ padding: '10px 12px', fontSize: '12px', color: '#94a3b8' }}>
                  {txn.processing_time_ms}ms
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default TransactionTable;
