import { lazy } from 'react';
import type { ModuleDefinition } from '@/shared/types';
import { panchangAPI } from './api/panchang';

export const panchangModule: ModuleDefinition = {
  id: 'panchang',
  name: 'Panchang',
  description: 'Vedic calendar - Tithi, Nakshatra, Yoga, Karana, Vara',
  version: '1.0.0',
  enabled: true,
  navigation: {
    label: 'Panchang',
    icon: 'CalendarToday',
    path: '/panchang',
    category: 'vedic',
    order: 40,
  },
  routes: [
    {
      path: '/panchang',
      element: lazy(() => import('./pages/PanchangPage')),
    },
  ],
  apis: {
    calculate: panchangAPI.calculate,
  },
  dependencies: ['birth-data'],
};
