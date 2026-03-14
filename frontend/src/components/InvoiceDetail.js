import React, { useEffect, useState } from 'react';
import { getInvoice, deleteInvoice } from '../api';

const PURPOSE_COLORS = {
  'Grocery & Supermarket': { bg: '#eff6ff', color: '#2563eb', border: '#bfdbfe', icon: '🛒' },
  'Vegetables & Fruits':   { bg: '#f0fdf4', color: '#16a34a', border: '#bbf7d0', icon: '🥦' },
  'Food & Restaurant':     { bg: '#fff7ed', color: '#ea580c', border: '#fed7aa', icon: '🍽️' },
  'Dairy & Milk':          { bg: '#f0fdf4', color: '#15803d', border: '#bbf7d0', icon: '🥛' },
  'Electricity Bill':      { bg: '#fefce8', color: '#ca8a04', border: '#fde68a', icon: '⚡' },
  'Water Bill':            { bg: '#eff6ff', color: '#0284c7', border: '#bae6fd', icon: '💧' },
  'Mobile & Internet':     { bg: '#faf5ff', color: '#7c3aed', border: '#ddd6fe', icon: '📱' },
  'Medical & Pharmacy':    { bg: '#fff1f2', color: '#e11d48', border: '#fecdd3', icon: '💊' },
  'Petrol & Fuel':         { bg: '#fff7ed', color: '#c2410c', border: '#fed7aa', icon: '⛽' },
  'Clothing & Shopping':   { bg: '#fdf4ff', color: '#a21caf', border: '#f5d0fe', icon: '👗' },
  'Electronics':           { bg: '#eff6ff', color: '#1d4ed8', border: '#bfdbfe', icon: '💻' },
  'Education':             { bg: '#f0fdf4', color: '#166534', border: '#bbf7d0', icon: '📚' },
  'Transport':             { bg: '#fff7ed', color: '#b45309', border: '#fde68a', icon: '🚗' },
  'Home & Hardware':       { bg: '#fafaf9', color: '#57534e', border: '#d6d3d1', icon: '🏠' },
  'General Purchase':      { bg: '#f8fafc', color: '#475569', border: '#e2e8f0', icon: '🧾' },
};

export default function InvoiceDetail({ invoiceId, setPage, showToast }) {
  const [invoice, setInvoice] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getInvoice(invoiceId).then(r => setInvoice(r.data)).finally(() => setLoading(false));
  }, [invoiceId]);

  async function handleDelete() {
    if (!window.confirm('Delete this bill?')) return;
    await deleteInvoice(invoiceId);
    showToast('Bill deleted', 'success');
    setPage('invoices');
  }

  if (loading) return <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '60vh', gap: 10 }}><div className="spinner" /><span style={{ color: 'var(--text-muted)' }}>Loading...</span></div>;
  if (!invoice) return <div className="empty-state"><div className="empty-icon">⚠️</div><div className="empty-title">Bill not found</div><button className="btn btn-secondary" style={{ marginTop: 16 }} onClick={() => setPage('invoices')}>← Back</button></div>;

  const purpose = invoice.purpose || invoice.notes?.replace('Purpose: ', '') || 'General Purchase';
  const ps = PURPOSE_COLORS[purpose] || PURPOSE_COLORS['General Purchase'];

  return (
    <div style={{ maxWidth: 620 }}>
      <div className="page-header">
        <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 10, flexWrap: 'wrap' }}>
          <button className="btn btn-secondary btn-sm" onClick={() => setPage('invoices')}>← Back</button>
          <span style={{ padding: '4px 12px', borderRadius: 20, background: ps.bg, color: ps.color, border: `1px solid ${ps.border}`, fontSize: 13, fontWeight: 700 }}>
            {ps.icon} {purpose}
          </span>
        </div>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10 }}>
          <div>
            <h1 className="page-title">{invoice.company?.name || 'Unknown Company'}</h1>
            <p className="page-subtitle">{invoice.file_name} · Uploaded {new Date(invoice.created_at).toLocaleDateString()}</p>
          </div>
          <button className="btn btn-danger btn-sm" onClick={handleDelete}>🗑 Delete</button>
        </div>
      </div>

      {/* 3 big cards */}
      <div className="big-result" style={{ marginBottom: 16 }}>
        <div className="big-result-item">
          <div className="big-result-icon">📅</div>
          <div className="big-result-label">Date</div>
          <div className="big-result-value" style={{ fontSize: invoice.date ? 18 : 14, color: invoice.date ? 'var(--text)' : 'var(--text-dim)' }}>
            {invoice.date || 'Not found'}
          </div>
        </div>
        <div className="big-result-item">
          <div className="big-result-icon">💰</div>
          <div className="big-result-label">Total Amount</div>
          <div className="big-result-value accent" style={{ fontSize: invoice.total_amount ? 22 : 14 }}>
            {invoice.total_amount != null ? `${invoice.currency || '₹'} ${invoice.total_amount.toLocaleString()}` : 'Not found'}
          </div>
        </div>
        <div className="big-result-item">
          <div className="big-result-icon">{ps.icon}</div>
          <div className="big-result-label">Purpose</div>
          <div style={{ fontSize: 13, fontWeight: 700, color: ps.color }}>{purpose}</div>
        </div>
      </div>

      {/* Company info */}
      {invoice.company && (
        <div className="detail-section">
          <div className="detail-section-title">🏢 Company Info</div>
          {[['Name', invoice.company.name], ['Phone', invoice.company.phone], ['Email', invoice.company.email]].filter(([,v]) => v).map(([k,v]) => (
            <div className="detail-row" key={k}>
              <span className="detail-key">{k}</span>
              <span className="detail-value">{v}</span>
            </div>
          ))}
          {invoice.payment_info && (
            <div className="detail-row">
              <span className="detail-key">Payment</span>
              <span className="detail-value">{invoice.payment_info}</span>
            </div>
          )}
        </div>
      )}

      {/* Raw text */}
      {invoice.raw_text && (
        <div className="detail-section">
          <div className="detail-section-title">📄 Raw Text from Bill</div>
          <div style={{ fontFamily: 'var(--mono)', fontSize: 12, color: 'var(--text-muted)', whiteSpace: 'pre-wrap', lineHeight: 1.7, maxHeight: 200, overflowY: 'auto', background: 'var(--surface2)', padding: 12, borderRadius: 8 }}>
            {invoice.raw_text.trim()}
          </div>
        </div>
      )}
    </div>
  );
}
