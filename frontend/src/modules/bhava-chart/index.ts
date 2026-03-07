import { lazy } from 'react';
import type { ModuleDefinition } from '@/shared/types';

export const bhavaChartModule: ModuleDefinition = {
  id: 'bhava-chart',
  name: 'Bhava Chart',
  description: 'House chart with bhava madhya strengths',
  version: '1.0.0',
  enabled: true,
  navigation: {
    label: 'Bhava Chart',
    icon: 'House',
    path: '/bhava-chart',
    category: 'charts',
    order: 3.5,
  },
  routes: [
    {
      path: '/bhava-chart',
      element: lazy(() => import('./pages/BhavaChartPage')),
    },
  ],
};
