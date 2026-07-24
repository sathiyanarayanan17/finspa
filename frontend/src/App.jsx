import React, { useState, useEffect, useCallback } from 'react';
import Dashboard from './components/Dashboard';
import TransactionTable from './components/TransactionTable';
import RiskChart from './components/RiskChart';

const API_BASE = 'http://localhost:8000';

function App() {
  const [stats, setStats] = useState(null);
  const [transactions, setTransactions] = useState([]);
  const [riskDist, setRiskDist] = useState(null);
  const [loading, setLoading] = useState(true);
  const [simulating, setSimulating] = useState(false);
  const [testResult, setTestResult] = useState(null);

  // Test transaction form
  const [testForm, setTestForm] = useState({
    amount: 5000,
    merchant_category: 'online_shopping',
    city: 'Mumbai',
    is_new_device: false,
    beneficiary_is_new: false,
  });

  const fetchData = useCallback(async () => {
    try {
      const [statsRes, txnRes, riskRes] = await Promise.all([
        fetch(`${API_BASE}/api/v1/dashboard/stats`),
        fetch(`${API_BASE}/api/v1/dashboard/transactions?limit=30`),
        fetch(`${API_BASE}/api/v1/dashboard/risk-distribution`),
      ]);

      if (statsRes.ok) setStats(await statsRes.json());
      if (txnRes.ok) setTransactions(await txnRes.json());
      if (riskRes.ok) setRiskDist(await riskRes.json());
      setLoading(false);
    } catch (err) {
      console.error('API Error:', err);
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 5000);
    return () => clearInterval(interval);
  }, [fetchData]);

  const simulateTransactions = async () => {
    setSimulating(true);
    try {
      const res = await fetch(`${API_BASE}/api/v1/simulate?count=20`, { method: 'POST' });
      if (res.ok) {
        await fetchData();
      }
    } catch (err) {
      console.error('Simulation error:', err);
    }
    setSimulating(false);
  };

  const testTransaction = async () => {
    try {
      const txn = {
        transaction_id: `TEST_${Date.now()}`,
        user_id: 'USER_TEST_001',
        amount: parseFloat(testForm.amount),
        merchant_category: testForm.merchant_category,
        device_type: 'android',
        device_fingerprint: 'DEV_TEST_001',
        city: testForm.city,
        upi_app: 'GooglePay',
        is_new_device: testForm.is_new_device,
        beneficiary_is_new: testForm.beneficiary_is_new,
        is_international: false,
      };

      const res = await fetch(`${API_BASE}/api/v1/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(txn),
      });

      if (res.ok) {
        const result = await res.json();
        setTestResult(result);
        await fetchData();
      }
    } catch (err) {
      console.error('Test error:', err);
    }
  };

  return (
    <div style={{ minHeight: '100vh', background: '#0f172a', padding: '20px' }}>
      {/* Header */}
      <header style={{ 
        display: 'flex', justifyContent: 'space-between', alignItems: 'center',
        marginBottom: '30px', padding: '20px', background: '#1e293b', 
        borderRadius: '12px', border: '1px solid #334155'
      }}>
        <div>
          <h1 style={{ fontSize: '24px', color: '#f8fafc', display: 'flex', alignItems: 'center', gap: '10px' }}>
            🛡️ UPI Fraud Detection Dashboard
          </h1>
          <p style={{ color: '#94a3b8', marginTop: '4px' }}>Real-time AI-powered transaction monitoring</p>
        </div>
        <div style={{ display: 'flex', gap: '10px' }}>
          <button 
            onClick={simulateTransactions} 
            disabled={simulating}
            style={{
              padding: '10px 20px', borderRadius: '8px', border: 'none',
              background: simulating ? '#475569' : '#3b82f6', color: 'white',
              cursor: simulating ? 'not-allowed' : 'pointer', fontWeight: '600'
            }}
          >
            {simulating ? '⏳ Simulating...' : '🎲 Simulate 20 Transactions'}
          </button>
        </div>
      </header>

      {loading ? (
        <div style={{ textAlign: 'center', padding: '60px', color: '#94a3b8' }}>
          <h2>Loading dashboard...</h2>
          <p style={{ marginTop: '10px' }}>Make sure the backend is running on port 8000</p>
        </div>
      ) : (
        <>
          {/* Stats Cards */}
          {stats && <Dashboard stats={stats} />}

          {/* Charts */}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px', margin: '20px 0' }}>
            {riskDist && <RiskChart data={riskDist} />}
            
            {/* Test Transaction Panel */}
            <div style={{ 
              background: '#1e293b', borderRadius: '12px', padding: '20px',
              border: '1px solid #334155'
            }}>
              <h3 style={{ color: '#f8fafc', marginBottom: '15px' }}>🧪 Test a Transaction</h3>
              
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px' }}>
                <div>
                  <label style={{ color: '#94a3b8', fontSize: '12px' }}>Amount (₹)</label>
                  <input 
                    type="number" value={testForm.amount}
                    onChange={e => setTestForm({...testForm, amount: e.target.value})}
                    style={{ width: '100%', padding: '8px', borderRadius: '6px', border: '1px solid #475569', background: '#0f172a', color: '#f8fafc' }}
                  />
                </div>
                <div>
                  <label style={{ color: '#94a3b8', fontSize: '12px' }}>City</label>
                  <select 
                    value={testForm.city}
                    onChange={e => setTestForm({...testForm, city: e.target.value})}
                    style={{ width: '100%', padding: '8px', borderRadius: '6px', border: '1px solid #475569', background: '#0f172a', color: '#f8fafc' }}
                  >
                    <option value="Mumbai">Mumbai</option>
                    <option value="Delhi">Delhi</option>
                    <option value="Bangalore">Bangalore</option>
                    <option value="Chennai">Chennai</option>
                    <option value="Kolkata">Kolkata</option>
                  </select>
                </div>
                <div>
                  <label style={{ color: '#94a3b8', fontSize: '12px' }}>Category</label>
                  <select 
                    value={testForm.merchant_category}
                    onChange={e => setTestForm({...testForm, merchant_category: e.target.value})}
                    style={{ width: '100%', padding: '8px', borderRadius: '6px', border: '1px solid #475569', background: '#0f172a', color: '#f8fafc' }}
                  >
                    <option value="grocery">Grocery</option>
                    <option value="online_shopping">Online Shopping</option>
                    <option value="transfer_p2p">P2P Transfer</option>
                    <option value="fuel">Fuel</option>
                    <option value="restaurant">Restaurant</option>
                  </select>
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '5px', paddingTop: '18px' }}>
                  <label style={{ color: '#94a3b8', fontSize: '12px' }}>
                    <input type="checkbox" checked={testForm.is_new_device}
                      onChange={e => setTestForm({...testForm, is_new_device: e.target.checked})}
                    /> New Device
                  </label>
                  <label style={{ color: '#94a3b8', fontSize: '12px' }}>
                    <input type="checkbox" checked={testForm.beneficiary_is_new}
                      onChange={e => setTestForm({...testForm, beneficiary_is_new: e.target.checked})}
                    /> New Beneficiary
                  </label>
                </div>
              </div>
              
              <button onClick={testTransaction} style={{
                width: '100%', marginTop: '15px', padding: '10px',
                borderRadius: '8px', border: 'none', background: '#10b981',
                color: 'white', fontWeight: '600', cursor: 'pointer'
              }}>
                ⚡ Analyze Transaction
              </button>
              
              {testResult && (
                <div style={{ 
                  marginTop: '15px', padding: '12px', borderRadius: '8px',
                  background: testResult.decision === 'BLOCK' ? '#7f1d1d' : 
                              testResult.decision === 'CHALLENGE' ? '#78350f' : '#064e3b',
                  border: `1px solid ${testResult.decision === 'BLOCK' ? '#dc2626' : 
                           testResult.decision === 'CHALLENGE' ? '#f59e0b' : '#10b981'}`
                }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span style={{ fontWeight: '700', fontSize: '16px' }}>
                      {testResult.decision === 'BLOCK' ? '🚫' : testResult.decision === 'CHALLENGE' ? '⚠️' : '✅'} {testResult.decision}
                    </span>
                    <span style={{ color: '#94a3b8' }}>
                      Risk: {(testResult.risk_score * 100).toFixed(1)}% | {testResult.processing_time_ms}ms
                    </span>
                  </div>
                  {testResult.explanations && testResult.explanations.length > 0 && (
                    <div style={{ marginTop: '8px', fontSize: '12px', color: '#cbd5e1' }}>
                      {testResult.explanations.slice(0, 3).map((exp, i) => (
                        <div key={i}>• {exp.description}</div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>

          {/* Transaction Table */}
          <TransactionTable transactions={transactions} />
        </>
      )}
    </div>
  );
}

export default App;
