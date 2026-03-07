import { lazy } from 'react';
import type { ModuleDefinition } from '@/shared/types';
import { kpAstrologyAPI } from './api/kp-astrology';

export const kpAstrologyModule: ModuleDefinition = {
  id: 'kp-astrology',
  name: 'KP Astrology',
  description: 'Krishnamurti Paddhati system analysis',
  version: '1.0.0',
  enabled: true,
  navigation: {
    label: 'KP Astrology',
    icon: 'ScatterPlot',
    path: '/kp-astrology',
    category: 'advanced',
    order: 50,
  },
  routes: [
    {
      path: '/kp-astrology',
      element: lazy(() => import('./pages/KPAstrologyPage')),
    },
  ],
  apis: {
    calculate: kpAstrologyAPI.calculate,
  },
  dependencies: ['birth-data'],
};
