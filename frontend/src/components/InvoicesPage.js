import React, { useEffect, useState } from 'react';
import { getInvoices, deleteInvoice } from '../api';

const PURPOSE_ICONS = {
  'Grocery & Supermarket':'🛒','Vegetables & Fruits':'🥦','Food & Restaurant':'🍽️',
  'Dairy & Milk':'🥛','Electricity Bill':'⚡','Water Bill':'💧','Mobile & Internet':'📱',
  'Medical & Pharmacy':'💊','Petrol & Fuel':'⛽','Clothing & Shopping':'👗',
  'Electronics':'💻','Education':'📚','Transport':'🚗','Home & Hardware':'🏠','General Purchase':'🧾'
};

export default function InvoicesPage({ setPage, showToast }) {
  const [invoices, setInvoices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [dateFrom, setDateFrom] = useState('');
  const [dateTo, setDateTo] = useState('');

  useEffect(() => { fetchInvoices(); }, []);

  async function fetchInvoices(params = {}) {
    setLoading(true);
    try {
      const res = await getInvoices(params);
      setInvoices(res.data);
    } finally { setLoading(false); }
  }

  function applyFilters() {
    const params = {};
    if (search) params.search = search;
    if (dateFrom) params.date_from = dateFrom;
    if (dateTo) params.date_to = dateTo;
    fetchInvoices(params);
  }

  function clearFilters() {
    setSearch(''); setDateFrom(''); setDateTo('');
    fetchInvoices();
  }

  async function handleDelete(id, e) {
    e.stopPropagation();
    if (!window.confirm('Delete this bill?')) return;
    await deleteInvoice(id);
    showToast('Bill deleted', 'success');
    fetchInvoices();
  }

  return (
    <div>
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: 12 }}>
        <div>
          <h1 className="page-title">All Bills</h1>
          <p className="page-subtitle">{invoices.length} bill{invoices.length !== 1 ? 's' : ''} uploaded</p>
        </div>
        <button className="btn btn-primary" onClick={() => setPage('upload')}>📤 Upload Bill</button>
      </div>

      <div className="filter-bar">
        <div className="search-wrapper">
          <span className="search-icon">🔍</span>
          <input className="input search-input" placeholder="Search by company..." value={search} onChange={e => setSearch(e.target.value)} onKeyDown={e => e.key === 'Enter' && applyFilters()} />
        </div>
        <input className="input" type="date" value={dateFrom} onChange={e => setDateFrom(e.target.value)} title="From date" style={{ minWidth: 130 }} />
        <input className="input" type="date" value={dateTo} onChange={e => setDateTo(e.target.value)} title="To date" style={{ minWidth: 130 }} />
        <button className="btn btn-primary btn-sm" onClick={applyFilters}>Filter</button>
        <button className="btn btn-secondary btn-sm" onClick={clearFilters}>Clear</button>
      </div>

      <div className="table-container">
        {loading ? (
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 48, gap: 10 }}>
            <div className="spinner" /> <span style={{ color: 'var(--text-muted)' }}>Loading...</span>
          </div>
        ) : invoices.length === 0 ? (
          <div className="empty-state">
            <div className="empty-icon">📭</div>
            <div className="empty-title">No bills found</div>
            <div className="empty-text">Upload a bill or clear filters</div>
          </div>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Company</th>
                <th>Date</th>
                <th>Purpose</th>
                <th>Total</th>
                <th>File</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {invoices.map(inv => {
                const purpose = inv.purpose || inv.notes?.replace('Purpose: ', '') || 'General Purchase';
                const icon = PURPOSE_ICONS[purpose] || '🧾';
                return (
                  <tr key={inv.id} style={{ cursor: 'pointer' }} onClick={() => setPage(`invoice-${inv.id}`)}>
                    <td style={{ fontWeight: 600 }}>{inv.company?.name || <span style={{ color: 'var(--text-dim)' }}>Unknown</span>}</td>
                    <td style={{ fontFamily: 'var(--mono)', fontSize: 12, color: 'var(--text-muted)' }}>{inv.date || '—'}</td>
                    <td><span style={{ fontSize: 13 }}>{icon} {purpose}</span></td>
                    <td><span className="amount" style={{ color: 'var(--accent)', fontWeight: 700 }}>{inv.total_amount != null ? `${inv.currency || '₹'} ${inv.total_amount.toLocaleString()}` : '—'}</span></td>
                    <td style={{ fontSize: 11, color: 'var(--text-dim)', fontFamily: 'var(--mono)' }}>{inv.file_name?.slice(0, 18)}{inv.file_name?.length > 18 ? '…' : ''}</td>
                    <td onClick={e => e.stopPropagation()} style={{ display: 'flex', gap: 6 }}>
                      <button className="btn btn-secondary btn-sm" onClick={() => setPage(`invoice-${inv.id}`)}>View</button>
                      <button className="btn btn-danger btn-sm" onClick={e => handleDelete(inv.id, e)}>✕</button>
                    </td>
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
