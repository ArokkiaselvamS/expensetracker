import React, { useEffect, useState } from 'react';
import { getStats, getInvoices } from '../api';

const PURPOSE_ICONS = {
  'Grocery & Supermarket':'🛒','Vegetables & Fruits':'🥦','Food & Restaurant':'🍽️',
  'Dairy & Milk':'🥛','Electricity Bill':'⚡','Water Bill':'💧','Mobile & Internet':'📱',
  'Medical & Pharmacy':'💊','Petrol & Fuel':'⛽','Clothing & Shopping':'👗',
  'Electronics':'💻','Education':'📚','Transport':'🚗','Home & Hardware':'🏠','General Purchase':'🧾'
};

export default function Dashboard({ setPage }) {
  const [stats, setStats] = useState(null);
  const [recent, setRecent] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([getStats(), getInvoices({ limit: 6 })])
      .then(([s, inv]) => { setStats(s.data); setRecent(inv.data); })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '60vh', gap: 10 }}>
      <div className="spinner" /> <span style={{ color: 'var(--text-muted)' }}>Loading...</span>
    </div>
  );

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Dashboard</h1>
        <p className="page-subtitle">Overview of all your uploaded bills</p>
      </div>

      <div className="stats-grid">
        {[
          { label: 'Total Bills', value: stats?.total_invoices || 0, icon: '📄' },
          { label: 'Companies', value: stats?.total_companies || 0, icon: '🏢' },
          { label: 'Total Spent', value: `₹${(stats?.total_amount || 0).toLocaleString()}`, icon: '💰' },
          { label: 'Line Items', value: stats?.total_items || 0, icon: '📦' },
        ].map((s, i) => (
          <div className="stat-card" key={i}>
            <div className="stat-icon">{s.icon}</div>
            <div className="stat-value">{s.value}</div>
            <div className="stat-label">{s.label}</div>
          </div>
        ))}
      </div>

      {/* Quick upload CTA */}
      <div className="card" style={{ marginBottom: 20, display: 'flex', alignItems: 'center', gap: 20, background: 'linear-gradient(135deg, #eff6ff, #f0fdf4)' }}>
        <div style={{ fontSize: 44 }}>📋</div>
        <div>
          <div style={{ fontWeight: 800, fontSize: 17, marginBottom: 4 }}>Upload a Bill</div>
          <div style={{ color: 'var(--text-muted)', fontSize: 14, marginBottom: 12 }}>
            Extract date, total amount and purpose automatically
          </div>
          <button className="btn btn-primary" onClick={() => setPage('upload')}>
            📤 Upload Now
          </button>
        </div>
      </div>

      {/* Recent bills */}
      <div className="table-container">
        <div className="table-header">
          <div className="table-title">Recent Bills</div>
          <button className="btn btn-secondary btn-sm" onClick={() => setPage('invoices')}>View All →</button>
        </div>
        {recent.length === 0 ? (
          <div className="empty-state">
            <div className="empty-icon">📭</div>
            <div className="empty-title">No bills yet</div>
            <div className="empty-text">Upload your first bill to get started</div>
          </div>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Company</th>
                <th>Date</th>
                <th>Purpose</th>
                <th>Total</th>
              </tr>
            </thead>
            <tbody>
              {recent.map(inv => {
                const purpose = inv.purpose || inv.notes?.replace('Purpose: ', '') || 'General Purchase';
                const icon = PURPOSE_ICONS[purpose] || '🧾';
                return (
                  <tr key={inv.id} style={{ cursor: 'pointer' }} onClick={() => setPage(`invoice-${inv.id}`)}>
                    <td style={{ fontWeight: 600 }}>{inv.company?.name || <span style={{ color: 'var(--text-dim)' }}>Unknown</span>}</td>
                    <td style={{ fontFamily: 'var(--mono)', fontSize: 12, color: 'var(--text-muted)' }}>{inv.date || '—'}</td>
                    <td><span style={{ fontSize: 13 }}>{icon} {purpose}</span></td>
                    <td><span className="amount" style={{ color: 'var(--accent)' }}>{inv.total_amount != null ? `${inv.currency || '₹'} ${inv.total_amount.toLocaleString()}` : '—'}</span></td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
