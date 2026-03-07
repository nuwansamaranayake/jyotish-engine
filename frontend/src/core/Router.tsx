import { Routes, Route, Navigate } from 'react-router-dom';
import { moduleRegistry } from './registry/ModuleRegistry';
import HomePage from '@/pages/HomePage';
import DashboardPage from '@/pages/DashboardPage';
import NotFoundPage from '@/pages/NotFoundPage';

export function AppRouter() {
  const moduleRoutes = moduleRegistry.getAllRoutes();
  
  return (
    <Routes>
      {/* Core routes */}
      <Route path="/" element={<HomePage />} />
      <Route path="/dashboard" element={<DashboardPage />} />
      
      {/* Dynamic module routes */}
      {moduleRoutes.map((route) => (
        <Route
          key={route.path}
          path={route.path}
          element={<route.element />}
        />
      ))}
      
      {/* 404 */}
      <Route path="/404" element={<NotFoundPage />} />
      <Route path="*" element={<Navigate to="/404" replace />} />
    </Routes>
  );
}
