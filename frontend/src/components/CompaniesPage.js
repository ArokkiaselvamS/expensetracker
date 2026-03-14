import React, { useEffect, useState } from 'react';
import { getCompanies, getCompanyInvoices } from '../api';

export default function CompaniesPage({ setPage }) {
  const [companies, setCompanies] = useState([]);
  const [selected, setSelected] = useState(null);
  const [invoices, setInvoices] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getCompanies().then(r => {
      setCompanies(r.data);
      setLoading(false);
    });
  }, []);

  async function selectCompany(c) {
    setSelected(c);
    const r = await getCompanyInvoices(c.id);
    setInvoices(r.data);
  }

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Companies</h1>
        <p className="page-subtitle">{companies.length} companies extracted from invoices</p>
      </div>

      {loading ? (
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 48, gap: 12 }}>
          <div className="spinner" /> <span style={{ color: 'var(--text-muted)' }}>Loading...</span>
        </div>
      ) : companies.length === 0 ? (
        <div className="empty-state">
          <div className="empty-icon">🏢</div>
          <div className="empty-title">No companies yet</div>
          <div className="empty-text">Companies are automatically extracted when you upload bills</div>
        </div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: selected ? '300px 1fr' : 'repeat(auto-fill, minmax(240px, 1fr))', gap: 16 }}>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
            {companies.map(c => (
              <div
                key={c.id}
                className="card"
                style={{ cursor: 'pointer', border: selected?.id === c.id ? '1px solid var(--accent)' : '1px solid var(--border)', transition: 'all 0.2s' }}
                onClick={() => selectCompany(c)}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                  <div style={{ width: 40, height: 40, background: 'linear-gradient(135deg, var(--accent), var(--accent3))', borderRadius: 10, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'var(--font-display)', fontWeight: 800, color: '#fff', fontSize: 16, flexShrink: 0 }}>
                    {c.name.charAt(0).toUpperCase()}
                  </div>
                  <div>
                    <div style={{ fontWeight: 700, fontSize: 14 }}>{c.name}</div>
                    {c.email && <div style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 2 }}>{c.email}</div>}
                    {c.phone && <div style={{ fontSize: 12, color: 'var(--text-dim)', marginTop: 1 }}>{c.phone}</div>}
                  </div>
                </div>
              </div>
            ))}
          </div>

          {selected && (
            <div>
              <div className="detail-section" style={{ marginBottom: 16 }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 16 }}>
                  <div className="detail-section-title" style={{ margin: 0 }}>🏢 {selected.name}</div>
                  <button className="btn btn-secondary btn-sm" onClick={() => setSelected(null)}>✕ Close</button>
                </div>
                {[
                  ['Address', selected.address],
                  ['Phone', selected.phone],
                  ['Email', selected.email],
                  ['Website', selected.website],
                  ['Tax ID', selected.tax_id],
                ].filter(([, v]) => v).map(([k, v]) => (
                  <div className="detail-row" key={k}>
                    <span className="detail-key">{k}</span>
                    <span className="detail-value">{v}</span>
                  </div>
                ))}
              </div>

              <div className="table-container">
                <div className="table-header">
                  <div className="table-title">Invoices from {selected.name}</div>
                </div>
                {invoices.length === 0 ? (
                  <div className="empty-state" style={{ padding: 32 }}>
                    <div className="empty-text">No invoices found</div>
                  </div>
                ) : (
                  <table>
                    <thead>
                      <tr>
                        <th>Invoice #</th>
                        <th>Date</th>
                        <th>Items</th>
                        <th>Amount</th>
                        <th></th>
                      </tr>
                    </thead>
                    <tbody>
                      {invoices.map(inv => (
                        <tr key={inv.id} style={{ cursor: 'pointer' }} onClick={() => setPage(`invoice-${inv.id}`)}>
                          <td><span className="badge badge-accent">{inv.invoice_number || `#${inv.id}`}</span></td>
                          <td style={{ fontFamily: 'var(--font-mono)', fontSize: 12, color: 'var(--text-muted)' }}>{inv.date || '—'}</td>
                          <td style={{ fontFamily: 'var(--font-mono)', fontSize: 13 }}>{inv.item_count || 0}</td>
                          <td><span className="amount" style={{ color: 'var(--accent)' }}>{inv.total_amount != null ? `$${inv.total_amount.toLocaleString()}` : '—'}</span></td>
                          <td><button className="btn btn-secondary btn-sm">View →</button></td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                )}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
