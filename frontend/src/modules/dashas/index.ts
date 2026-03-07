import { lazy } from 'react';
import type { ModuleDefinition } from '@/shared/types';
import { dashasAPI } from './api/dashas';

export const dashasModule: ModuleDefinition = {
  id: 'dashas',
  name: 'Dashas',
  description: 'Vimshottari Dasha - Planetary time periods',
  version: '1.0.0',
  enabled: true,
  navigation: {
    label: 'Dashas',
    icon: 'Schedule',
    path: '/dashas',
    category: 'dashas',
    order: 20,
  },
  routes: [
    {
      path: '/dashas',
      element: lazy(() => import('./pages/DashasPage')),
    },
  ],
  apis: {
    calculate: dashasAPI.calculate,
  },
  dependencies: ['birth-data'],
};
