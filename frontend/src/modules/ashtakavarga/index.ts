import { lazy } from 'react';
import type { ModuleDefinition } from '@/shared/types';
import { ashtakavargaAPI } from './api/ashtakavarga';

export const ashtakavargaModule: ModuleDefinition = {
  id: 'ashtakavarga',
  name: 'Ashtakavarga',
  description: 'Eight-fold divisional strength system',
  version: '1.0.0',
  enabled: true,
  navigation: {
    label: 'Ashtakavarga',
    icon: 'GridOn',
    path: '/ashtakavarga',
    category: 'advanced',
    order: 53,
  },
  routes: [
    {
      path: '/ashtakavarga',
      element: lazy(() => import('./pages/AshtakavargaPage')),
    },
  ],
  apis: {
    calculate: ashtakavargaAPI.calculate,
  },
  dependencies: ['birth-data'],
};
