import { Providers } from './core/Providers';
import { AppRouter } from './core/Router';
import { AppLayout } from './shared/components/layout/AppLayout';

function App() {
  return (
    <Providers>
      <AppLayout>
        <AppRouter />
      </AppLayout>
    </Providers>
  );
}

export default App
