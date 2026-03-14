import React from 'react';

export default function Sidebar({ currentPage, setPage, isOpen, onClose }) {
  const navItems = [
    { id: 'dashboard', icon: '⬡', label: 'Dashboard' },
    { id: 'upload', icon: '↑', label: 'Upload Bill' },
    { id: 'invoices', icon: '≡', label: 'All Invoices' },
    { id: 'companies', icon: '◈', label: 'Companies' },
  ];

  return (
    <>
      <div className={`sidebar-overlay ${isOpen ? 'open' : ''}`} onClick={onClose} />
      <aside className={`sidebar ${isOpen ? 'open' : ''}`}>
        <div className="sidebar-logo">
          <div className="logo-mark">
            <div className="logo-icon">📋</div>
            <div className="logo-text">Bill<span>Scan</span></div>
          </div>
        </div>
        <nav className="sidebar-nav">
          <div className="nav-label">Navigation</div>
          {navItems.map(item => (
            <button
              key={item.id}
              className={`nav-item ${currentPage === item.id ? 'active' : ''}`}
              onClick={() => { setPage(item.id); onClose(); }}
            >
              <span className="nav-icon">{item.icon}</span>
              {item.label}
            </button>
          ))}
        </nav>
        <div style={{ padding: '16px 20px', borderTop: '1px solid var(--border)', fontSize: '11px', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>
          AI-Powered Bill Parser v1.0
        </div>
      </aside>
    </>
  );
}
