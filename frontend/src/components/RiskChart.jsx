import React from 'react';

function RiskChart({ data }) {
  const total = (data.low || 0) + (data.medium || 0) + (data.high || 0) + (data.critical || 0);
  
  const segments = [
    { label: 'Low Risk', value: data.low || 0, color: '#10b981' },
    { label: 'Medium Risk', value: data.medium || 0, color: '#f59e0b' },
    { label: 'High Risk', value: data.high || 0, color: '#ef4444' },
    { label: 'Critical', value: data.critical || 0, color: '#dc2626' }
  ];

  return (
    <div style={{
      background: '#1e293b', borderRadius: '12px', padding: '20px',
      border: '1px solid #334155'
    }}>
      <h3 style={{ color: '#f8fafc', marginBottom: '20px' }}>📊 Risk Distribution</h3>
      
      {/* Bar chart */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
        {segments.map((seg, i) => {
          const percentage = total > 0 ? (seg.value / total) * 100 : 0;
          return (
            <div key={i}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
                <span style={{ color: '#cbd5e1', fontSize: '13px' }}>{seg.label}</span>
                <span style={{ color: '#94a3b8', fontSize: '13px' }}>
                  {seg.value} ({percentage.toFixed(1)}%)
                </span>
              </div>
              <div style={{ 
                width: '100%', height: '24px', background: '#0f172a', 
                borderRadius: '6px', overflow: 'hidden'
              }}>
                <div style={{
                  width: `${percentage}%`, height: '100%',
                  background: `linear-gradient(90deg, ${seg.color}88, ${seg.color})`,
                  borderRadius: '6px',
                  transition: 'width 0.5s ease',
                  display: 'flex', alignItems: 'center', justifyContent: 'center'
                }}>
                  {percentage > 10 && (
                    <span style={{ fontSize: '11px', color: 'white', fontWeight: '600' }}>
                      {percentage.toFixed(0)}%
                    </span>
                  )}
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Summary */}
      <div style={{ 
        marginTop: '20px', padding: '12px', background: '#0f172a', 
        borderRadius: '8px', display: 'flex', justifyContent: 'space-around'
      }}>
        <div style={{ textAlign: 'center' }}>
          <p style={{ color: '#94a3b8', fontSize: '11px' }}>Total Scored</p>
          <p style={{ color: '#f8fafc', fontSize: '18px', fontWeight: '700' }}>{total}</p>
        </div>
        <div style={{ textAlign: 'center' }}>
          <p style={{ color: '#94a3b8', fontSize: '11px' }}>Flagged</p>
          <p style={{ color: '#ef4444', fontSize: '18px', fontWeight: '700' }}>
            {(data.high || 0) + (data.critical || 0)}
          </p>
        </div>
        <div style={{ textAlign: 'center' }}>
          <p style={{ color: '#94a3b8', fontSize: '11px' }}>Safe</p>
          <p style={{ color: '#10b981', fontSize: '18px', fontWeight: '700' }}>{data.low || 0}</p>
        </div>
      </div>
    </div>
  );
}

export default RiskChart;
