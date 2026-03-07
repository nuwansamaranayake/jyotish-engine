import { lazy } from 'react';
import type { ModuleDefinition } from '@/shared/types/module';

export const karakamshaModule: ModuleDefinition = {
  id: 'karakamsha',
  name: 'Karakamsha',
  description: "Soul's purpose analysis through Atmakaraka in Navamsha",
  version: '1.0.0',
  enabled: true,
  navigation: {
    label: 'Karakamsha',
    icon: 'Psychology',
    path: '/karakamsha',
    category: 'vedic',
    order: 42,
  },
  routes: [
    {
      path: '/karakamsha',
      element: lazy(() => import('./pages/KarakamshaPage')),
    },
  ],
  dependencies: ['birth-data'],
};
