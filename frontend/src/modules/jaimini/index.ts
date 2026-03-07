import { lazy } from 'react';
import type { ModuleDefinition } from '@/shared/types';
import { jaiminiAPI } from './api/jaimini';

export const jaiminiModule: ModuleDefinition = {
  id: 'jaimini',
  name: 'Jaimini Astrology',
  description: 'Jaimini system of Vedic astrology analysis',
  version: '1.0.0',
  enabled: true,
  navigation: {
    label: 'Jaimini',
    icon: 'AutoAwesome',
    path: '/jaimini',
    category: 'vedic',
    order: 43,
  },
  routes: [
    {
      path: '/jaimini',
      element: lazy(() => import('./pages/JaiminiPage')),
    },
    {
      path: '/jaimini/arudha-padas',
      element: lazy(() => import('./pages/ArudhaPadasPage')),
    },
  ],
  apis: {
    calculate: jaiminiAPI.calculate,
  },
  dependencies: ['birth-data'],
};
