import { moduleRegistry } from '@/core/registry/ModuleRegistry';

// Phase 2
import { birthDataModule } from './birth-data';

// Phase 3
import { d1ChartModule } from './d1-chart';
import { divisionalChartsModule } from './divisional-charts';
import { dashasModule } from './dashas';
import { panchangModule } from './panchang';

// Phase 4
import { transitsModule } from './transits';
import { jaiminiModule } from './jaimini';
import { nandiNadiModule } from './nandi-nadi';
import { bhavaChartModule } from './bhava-chart';
import { karakamshaModule } from './karakamsha';
import { aragalaModule } from './aragala';
import { mrityuBhagaModule } from './mrityu-bhaga';
import { dagdhaLagnaModule } from './dagdha-lagna';

// Phase 5
import { kpAstrologyModule } from './kp-astrology';
import { nadiAstrologyModule } from './nadi-astrology';
import { varshaphalModule } from './varshaphal';
import { ashtakavargaModule } from './ashtakavarga';

// Register all modules
const modules = [
  birthDataModule,
  d1ChartModule,
  divisionalChartsModule,
  dashasModule,
  panchangModule,
  transitsModule,
  jaiminiModule,
  nandiNadiModule,
  bhavaChartModule,
  karakamshaModule,
  aragalaModule,
  mrityuBhagaModule,
  dagdhaLagnaModule,
  kpAstrologyModule,
  nadiAstrologyModule,
  varshaphalModule,
  ashtakavargaModule,
];

modules.forEach(module => moduleRegistry.register(module));

console.log(`✅ Registered ${modules.length} modules`);
