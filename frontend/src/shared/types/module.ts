import { LazyExoticComponent, ComponentType } from 'react';

export interface ModuleNavigation {
  label: string;
  icon: string;
  path: string;
  category: 'input' | 'charts' | 'dashas' | 'analysis' | 'vedic' | 'advanced';
  order: number;
}

export interface ModuleDefinition {
  id: string;
  name: string;
  description?: string;
  version: string;
  enabled: boolean;
  beta?: boolean;
  premium?: boolean;
  navigation?: ModuleNavigation;
  routes: Array<{
    path: string;
    element: LazyExoticComponent<ComponentType<any>>;
  }>;
  apis?: Record<string, (birthData: any) => Promise<any>>;
  dependencies?: string[];
}
