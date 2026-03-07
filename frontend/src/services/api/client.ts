import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_URL
    || (window.location.hostname === 'localhost'
        ? 'http://localhost:8000'
        : `${window.location.origin}/api`);

export const apiClient = axios.create({
  baseURL: API_BASE,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Response interceptor
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);
