import { lazy } from 'react';
import type { ModuleDefinition } from '@/shared/types';
import { varshaphalAPI } from './api/varshaphal';

export const varshaphalModule: ModuleDefinition = {
  id: 'varshaphal',
  name: 'Varshaphal',
  description: 'Annual horoscopy and predictions',
  version: '1.0.0',
  enabled: true,
  navigation: {
    label: 'Varshaphal',
    icon: 'CalendarMonth',
    path: '/varshaphal',
    category: 'advanced',
    order: 52,
  },
  routes: [
    {
      path: '/varshaphal',
      element: lazy(() => import('./pages/VarshaphalPage')),
    },
  ],
  apis: {
    calculate: varshaphalAPI.calculate,
  },
  dependencies: ['birth-data'],
};
