import { lazy } from 'react';
import type { ModuleDefinition } from '@/shared/types';

export const mrityuBhagaModule: ModuleDefinition = {
  id: 'mrityu-bhaga',
  name: 'Mrityu Bhaga',
  description: 'Degree of death analysis for planets',
  version: '1.0.0',
  enabled: true,
  navigation: {
    label: 'Mrityu Bhaga',
    icon: 'Warning',
    path: '/mrityu-bhaga',
    category: 'utilities',
    order: 9.1,
  },
  routes: [
    {
      path: '/mrityu-bhaga',
      element: lazy(() => import('./pages/MrityuBhagaPage')),
    },
  ],
};
