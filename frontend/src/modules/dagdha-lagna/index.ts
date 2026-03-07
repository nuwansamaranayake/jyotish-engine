import { lazy } from 'react';
import type { ModuleDefinition } from '@/shared/types';

export const dagdhaLagnaModule: ModuleDefinition = {
  id: 'dagdha-lagna',
  name: 'Dagdha Lagna',
  description: 'Burnt ascendant muhurta analysis',
  version: '1.0.0',
  enabled: true,
  navigation: {
    label: 'Dagdha Lagna',
    icon: 'Event',
    path: '/dagdha-lagna',
    category: 'muhurta',
    order: 10.1,
  },
  routes: [
    {
      path: '/dagdha-lagna',
      element: lazy(() => import('./pages/DagdhaLagnaPage')),
    },
  ],
};
