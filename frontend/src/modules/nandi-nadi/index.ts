import { lazy } from 'react';
import type { ModuleDefinition } from '@/shared/types';
import { nandiNadiAPI } from './api/nandi-nadi';

export const nandiNadiModule: ModuleDefinition = {
  id: 'nandi-nadi',
  name: 'Nandi Nadi',
  description: 'Nandi Nadi astrology analysis and predictions',
  version: '1.0.0',
  enabled: true,
  navigation: {
    label: 'Nandi Nadi',
    icon: 'Psychology',
    path: '/nandi-nadi',
    category: 'vedic',
    order: 44,
  },
  routes: [
    {
      path: '/nandi-nadi',
      element: lazy(() => import('./pages/NandiNadiPage')),
    },
  ],
  apis: {
    calculate: nandiNadiAPI.calculate,
  },
  dependencies: ['birth-data'],
};
