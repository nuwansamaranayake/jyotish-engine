import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';
import './index.css';

// Import module registrations
import './modules/register-all';

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
