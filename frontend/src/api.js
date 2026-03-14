import axios from 'axios';

const API = axios.create({
  baseURL: 'http://localhost:8000',
  timeout: 120000,
});

export const uploadBill = (formData, onProgress) =>
  API.post('/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: (e) => {
      if (onProgress) onProgress(Math.round((e.loaded / e.total) * 100));
    },
  });

export const getInvoices = (params) => API.get('/invoices', { params });
export const getInvoice = (id) => API.get(`/invoices/${id}`);
export const deleteInvoice = (id) => API.delete(`/invoices/${id}`);
export const getCompanies = () => API.get('/companies');
export const getCompanyInvoices = (id) => API.get(`/companies/${id}/invoices`);
export const getCategories = () => API.get('/categories');
export const getStats = () => API.get('/stats');

export default API;
