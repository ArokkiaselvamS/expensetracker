import React, { useState, useRef } from 'react';
import { uploadBill } from '../api';

function formatBytes(bytes) {
  if (bytes < 1024) return bytes + ' B';
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
}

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

function getPurposeStyle(purpose) {
  return PURPOSE_COLORS[purpose] || PURPOSE_COLORS['General Purchase'];
}

export default function UploadPage({ setPage, showToast }) {
  const [dragOver, setDragOver] = useState(false);
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [results, setResults] = useState([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [error, setError] = useState(null);
  const inputRef = useRef();

  function handleFile(f) {
    if (f.size > 20 * 1024 * 1024) { setError('File too large. Max 20MB.'); return; }
    setFile(f); setResults([]); setError(null); setCurrentIndex(0);
  }

  function onDrop(e) {
    e.preventDefault(); setDragOver(false);
    const f = e.dataTransfer.files[0];
    if (f) handleFile(f);
  }

  async function handleUpload() {
    if (!file) return;
    setUploading(true); setProgress(0); setError(null);
    const fd = new FormData();
    fd.append('file', file);
    try {
      const res = await uploadBill(fd, p => setProgress(p));
      const data = Array.isArray(res.data) ? res.data : [res.data];
      setResults(data);
      setCurrentIndex(0);
      showToast(`${data.length} bill${data.length > 1 ? 's' : ''} extracted successfully!`, 'success');
    } catch (err) {
      const msg = err.response?.data?.detail || 'Upload failed. Please try again.';
      setError(msg);
      showToast(msg, 'error');
    } finally {
      setUploading(false);
    }
  }

  function reset() { setFile(null); setResults([]); setError(null); setProgress(0); setCurrentIndex(0); }

  const result = results[currentIndex];
  const purpose = result?.purpose || result?.invoice?.notes?.replace('Purpose: ', '') || 'General Purchase';
  const ps = getPurposeStyle(purpose);

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Upload Bill</h1>
        <p className="page-subtitle">Extract date, total amount and purpose from any bill</p>
      </div>

      {results.length === 0 ? (
        <div style={{ maxWidth: 580 }}>
          <div
            className={`upload-zone ${dragOver ? 'drag-over' : ''}`}
            onClick={() => !file && inputRef.current.click()}
            onDragOver={e => { e.preventDefault(); setDragOver(true); }}
            onDragLeave={() => setDragOver(false)}
            onDrop={onDrop}
          >
            <input ref={inputRef} type="file"
              accept="image/*,.pdf,.avif,.heic,.heif,.tiff,.bmp,.gif,.webp"
              style={{ display: 'none' }}
              onChange={e => e.target.files[0] && handleFile(e.target.files[0])}
            />
            <div className="upload-icon">{file ? '📄' : '📤'}</div>
            {file ? (
              <div>
                <div className="upload-title">{file.name}</div>
                <div className="upload-subtitle" style={{ color: 'var(--accent2)' }}>
                  {formatBytes(file.size)} · Ready to upload
                </div>
              </div>
            ) : (
              <div>
                <div className="upload-title">Drop your bill here</div>
                <div className="upload-subtitle">or click to browse files</div>
              </div>
            )}
            <div className="upload-formats">
              {['JPG', 'PNG', 'PDF', 'AVIF', 'WEBP', 'BMP'].map(f => (
                <span key={f} className="badge badge-gray">{f}</span>
              ))}
            </div>
          </div>

          {error && (
            <div style={{ marginTop: 10, padding: '10px 14px', background: 'var(--error-light)', border: '1px solid #fecaca', borderRadius: 8, color: 'var(--error)', fontSize: 13 }}>
              ⚠ {error}
            </div>
          )}

          {uploading && (
            <div style={{ marginTop: 14 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 6, fontSize: 13, color: 'var(--text-muted)' }}>
                <span>Reading bill...</span>
                <span style={{ fontFamily: 'var(--mono)' }}>{progress}%</span>
              </div>
              <div className="progress-bar">
                <div className="progress-fill" style={{ width: `${Math.max(progress, 10)}%` }} />
              </div>
            </div>
          )}

          {file && !uploading && (
            <div style={{ display: 'flex', gap: 10, marginTop: 16 }}>
              <button className="btn btn-primary" onClick={handleUpload} style={{ flex: 1 }}>
                🔍 Extract Bill Info
              </button>
              <button className="btn btn-secondary" onClick={reset}>Clear</button>
            </div>
          )}

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 12, marginTop: 28 }}>
            {[
              { icon: '📅', title: 'Date', text: 'Automatically finds the bill date' },
              { icon: '💰', title: 'Total Amount', text: 'Extracts the final amount paid' },
              { icon: '🏷️', title: 'Purpose', text: 'Identifies what the bill is for' },
            ].map((c, i) => (
              <div key={i} className="card" style={{ textAlign: 'center' }}>
                <div style={{ fontSize: 24, marginBottom: 8 }}>{c.icon}</div>
                <div style={{ fontWeight: 700, fontSize: 13, marginBottom: 4 }}>{c.title}</div>
                <div style={{ fontSize: 12, color: 'var(--text-muted)' }}>{c.text}</div>
              </div>
            ))}
          </div>
        </div>
      ) : (
        <div className="result-enter" style={{ maxWidth: 620 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 20, flexWrap: 'wrap' }}>
            <div style={{ background: 'var(--accent2-light)', border: '1px solid #bbf7d0', borderRadius: 8, padding: '7px 14px', color: 'var(--accent2)', fontSize: 13, fontWeight: 600 }}>
              ✓ Extracted {results.length} Bill{results.length > 1 ? 's' : ''}
            </div>
            
            {results.length > 1 && (
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, background: 'var(--surface2)', padding: '4px 8px', borderRadius: 8 }}>
                <button className="btn btn-secondary btn-sm" disabled={currentIndex === 0} onClick={() => setCurrentIndex(c => c - 1)}>←</button>
                <span style={{ fontSize: 12, fontWeight: 600, minWidth: 60, textAlign: 'center' }}>
                  {currentIndex + 1} / {results.length}
                </span>
                <button className="btn btn-secondary btn-sm" disabled={currentIndex === results.length - 1} onClick={() => setCurrentIndex(c => c + 1)}>→</button>
              </div>
            )}

            <button className="btn btn-secondary btn-sm" onClick={reset}>Upload Another</button>
            <button className="btn btn-secondary btn-sm" onClick={() => setPage('invoices')}>View All →</button>
          </div>

          {/* 3 big cards: Date, Total, Purpose */}
          <div className="big-result">
            <div className="big-result-item">
              <div className="big-result-icon">📅</div>
              <div className="big-result-label">Date</div>
              <div className="big-result-value" style={{ fontSize: (result?.date || result?.invoice?.date) ? 18 : 14, color: (result?.date || result?.invoice?.date) ? 'var(--text)' : 'var(--text-dim)' }}>
                {result?.date || result?.invoice?.date || 'Not found'}
              </div>
            </div>

            <div className="big-result-item">
              <div className="big-result-icon">💰</div>
              <div className="big-result-label">Total Amount</div>
              <div className="big-result-value accent" style={{ fontSize: (result?.total_amount || result?.invoice?.total_amount) ? 22 : 14 }}>
                {(result?.total_amount != null || result?.invoice?.total_amount != null)
                  ? `${result?.currency || result?.invoice?.currency || '₹'} ${(result?.total_amount || result?.invoice?.total_amount).toLocaleString()}`
                  : 'Not found'}
              </div>
            </div>

            <div className="big-result-item">
              <div className="big-result-icon">{ps.icon}</div>
              <div className="big-result-label">Purpose</div>
              <div style={{ display: 'inline-block', padding: '4px 12px', borderRadius: 20, background: ps.bg, color: ps.color, border: `1px solid ${ps.border}`, fontSize: 13, fontWeight: 700 }}>
                {purpose}
              </div>
            </div>
          </div>

          {/* Company info if found */}
          {(result?.company?.name || result?.invoice?.company?.name) && (
            <div className="detail-section">
              <div className="detail-section-title">🏢 From</div>
              <div className="detail-row">
                <span className="detail-key">Company</span>
                <span className="detail-value">{result?.company?.name || result?.invoice?.company?.name}</span>
              </div>
              {(result?.company?.phone || result?.invoice?.company?.phone) && (
                <div className="detail-row">
                  <span className="detail-key">Phone</span>
                  <span className="detail-value">{result?.company?.phone || result?.invoice?.company?.phone}</span>
                </div>
              )}
              {(result?.company?.email || result?.invoice?.company?.email) && (
                <div className="detail-row">
                  <span className="detail-key">Email</span>
                  <span className="detail-value">{result?.company?.email || result?.invoice?.company?.email}</span>
                </div>
              )}
              { (result?.payment_info || result?.invoice?.payment_info) && (
                <div className="detail-row">
                  <span className="detail-key">Payment</span>
                  <span className="detail-value">{result.payment_info || result.invoice.payment_info}</span>
                </div>
              )}
            </div>
          )}

          {/* Raw text preview */}
          <div className="detail-section">
            <div className="detail-section-title">📄 Raw Text Read from Bill {results.length > 1 ? `(Page ${currentIndex + 1})` : ''}</div>
            <div style={{ fontFamily: 'var(--mono)', fontSize: 12, color: 'var(--text-muted)', whiteSpace: 'pre-wrap', lineHeight: 1.7, maxHeight: 180, overflowY: 'auto', background: 'var(--surface2)', padding: 12, borderRadius: 8 }}>
              {result?.raw_text?.trim() || 'No text extracted'}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
