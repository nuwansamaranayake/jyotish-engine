import { lazy } from 'react';
import type { ModuleDefinition } from '@/shared/types';
import { d1ChartAPI } from './api/d1-chart';

export const d1ChartModule: ModuleDefinition = {
  id: 'd1-chart',
  name: 'D1 Chart',
  description: 'Birth Chart (Rashi Chart) with planetary positions',
  version: '1.0.0',
  enabled: true,
  navigation: {
    label: 'D1 Chart',
    icon: 'AccountCircle',
    path: '/d1-chart',
    category: 'charts',
    order: 10,
  },
  routes: [
    {
      path: '/d1-chart',
      element: lazy(() => import('./pages/D1ChartPage')),
    },
  ],
  apis: {
    calculate: d1ChartAPI.calculate,
  },
  dependencies: ['birth-data'],
};
