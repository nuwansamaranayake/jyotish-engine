import { lazy } from 'react';
import type { ModuleDefinition } from '@/shared/types';
import { nadiAstrologyAPI } from './api/nadi-astrology';

export const nadiAstrologyModule: ModuleDefinition = {
  id: 'nadi-astrology',
  name: 'Nadi Astrology',
  description: 'Ancient palm leaf astrology system',
  version: '1.0.0',
  enabled: true,
  navigation: {
    label: 'Nadi Astrology',
    icon: 'MenuBook',
    path: '/nadi-astrology',
    category: 'advanced',
    order: 51,
  },
  routes: [
    {
      path: '/nadi-astrology',
      element: lazy(() => import('./pages/NadiAstrologyPage')),
    },
  ],
  apis: {
    calculate: nadiAstrologyAPI.calculate,
  },
  dependencies: ['birth-data'],
};
