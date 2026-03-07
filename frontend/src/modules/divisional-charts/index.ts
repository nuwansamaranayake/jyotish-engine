import { lazy } from 'react';
import type { ModuleDefinition } from '@/shared/types';
import { divisionalChartsAPI } from './api/divisional-charts';

export const divisionalChartsModule: ModuleDefinition = {
  id: 'divisional-charts',
  name: 'Divisional Charts',
  description: 'Varga charts (D1-D60) for different life areas',
  version: '1.0.0',
  enabled: true,
  navigation: {
    label: 'Divisional Charts',
    icon: 'GridView',
    path: '/divisional-charts',
    category: 'charts',
    order: 11,
  },
  routes: [
    {
      path: '/divisional-charts',
      element: lazy(() => import('./pages/DivisionalChartsPage')),
    },
  ],
  apis: {
    calculate: divisionalChartsAPI.calculate,
  },
  dependencies: ['birth-data'],
};
