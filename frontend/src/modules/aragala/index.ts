import { lazy } from 'react';
import type { ModuleDefinition } from '@/shared/types';

export const aragalaModule: ModuleDefinition = {
  id: 'aragala',
  name: 'Aragala',
  description: 'Jaimini system interventions and obstructions',
  version: '1.0.0',
  enabled: true,
  navigation: {
    label: 'Aragala',
    icon: 'Shield',
    path: '/aragala',
    category: 'jaimini',
    order: 7.1,
  },
  routes: [
    {
      path: '/aragala',
      element: lazy(() => import('./pages/AragalaPage')),
    },
  ],
};
