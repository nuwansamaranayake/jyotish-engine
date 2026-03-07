import { lazy } from 'react';
import type { ModuleDefinition } from '@/shared/types';

export const birthDataModule: ModuleDefinition = {
  id: 'birth-data',
  name: 'Birth Data',
  description: 'Enter and manage birth details',
  version: '1.0.0',
  enabled: true,
  navigation: {
    label: 'Birth Data',
    icon: 'CalendarMonth',
    path: '/birth-data',
    category: 'input',
    order: 1,
  },
  routes: [
    {
      path: '/birth-data',
      element: lazy(() => import('./pages/BirthDataPage')),
    },
  ],
};
