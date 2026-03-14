import React, { useState, useEffect } from 'react';
import './index.css';
import Sidebar from './components/Sidebar';
import Dashboard from './components/Dashboard';
import UploadPage from './components/UploadPage';
import InvoicesPage from './components/InvoicesPage';
import InvoiceDetail from './components/InvoiceDetail';
import CompaniesPage from './components/CompaniesPage';

function Toast({ message, type, onDismiss }) {
  useEffect(() => {
    const t = setTimeout(onDismiss, 4000);
    return () => clearTimeout(t);
  }, [onDismiss]);
  return (
    <div className={`toast toast-${type}`} onClick={onDismiss}>
      {type === 'success' ? '✓' : '⚠'} {message}
    </div>
  );
}

export default function App() {
  const [page, setPage] = useState('dashboard');
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [toast, setToast] = useState(null);

  function showToast(message, type = 'success') {
    setToast({ message, type });
  }

  function renderPage() {
    if (page.startsWith('invoice-')) {
      const id = parseInt(page.split('-')[1]);
      return <InvoiceDetail invoiceId={id} setPage={setPage} showToast={showToast} />;
    }
    switch (page) {
      case 'dashboard': return <Dashboard setPage={setPage} />;
      case 'upload': return <UploadPage setPage={setPage} showToast={showToast} />;
      case 'invoices': return <InvoicesPage setPage={setPage} showToast={showToast} />;
      case 'companies': return <CompaniesPage setPage={setPage} />;
      default: return <Dashboard setPage={setPage} />;
    }
  }

  return (
    <div className="app-layout">
      <button className="mobile-toggle" onClick={() => setSidebarOpen(o => !o)}>☰</button>
      <Sidebar
        currentPage={page.startsWith('invoice-') ? 'invoices' : page}
        setPage={setPage}
        isOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />
      <main className="main-content">
        {renderPage()}
      </main>
      {toast && (
        <Toast message={toast.message} type={toast.type} onDismiss={() => setToast(null)} />
      )}
    </div>
  );
}
