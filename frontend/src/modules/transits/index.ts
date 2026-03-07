import { lazy } from 'react';
import type { ModuleDefinition } from '@/shared/types';
import { transitsAPI } from './api/transits';

export const transitsModule: ModuleDefinition = {
  id: 'transits',
  name: 'Transits',
  description: 'Current planetary transits and their effects',
  version: '1.0.0',
  enabled: true,
  navigation: {
    label: 'Transits',
    icon: 'Timeline',
    path: '/transits',
    category: 'analysis',
    order: 30,
  },
  routes: [
    {
      path: '/transits',
      element: lazy(() => import('./pages/TransitsPage')),
    },
  ],
  apis: {
    calculate: transitsAPI.calculate,
  },
  dependencies: ['birth-data'],
};
