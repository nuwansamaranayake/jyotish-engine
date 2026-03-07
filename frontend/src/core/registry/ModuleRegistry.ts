import type { ModuleDefinition } from '@/shared/types';

class ModuleRegistry {
  private modules: Map<string, ModuleDefinition> = new Map();
  
  register(module: ModuleDefinition) {
    if (!module.enabled) {
      console.log(`⏭️  Skipped module: ${module.name} (disabled)`);
      return;
    }
    
    this.modules.set(module.id, module);
    console.log(`✅ Registered module: ${module.name}`);
  }
  
  getAll(): ModuleDefinition[] {
    return Array.from(this.modules.values())
      .filter(m => m.enabled)
      .sort((a, b) => {
        const orderA = a.navigation?.order || 999;
        const orderB = b.navigation?.order || 999;
        return orderA - orderB;
      });
  }
  
  get(id: string): ModuleDefinition | undefined {
    return this.modules.get(id);
  }
  
  getByCategory(category: string): ModuleDefinition[] {
    return this.getAll().filter(m => m.navigation?.category === category);
  }
  
  getAllRoutes() {
    return this.getAll().flatMap(m => m.routes || []);
  }
  
  getNavigationItems() {
    return this.getAll()
      .filter(m => m.navigation)
      .map(m => ({
        id: m.id,
        label: m.navigation!.label,
        path: m.navigation!.path,
        icon: m.navigation!.icon,
        category: m.navigation!.category,
        order: m.navigation!.order,
        beta: m.beta,
        premium: m.premium,
      }))
      .sort((a, b) => a.order - b.order);
  }
}

export const moduleRegistry = new ModuleRegistry();
