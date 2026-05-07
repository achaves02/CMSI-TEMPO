import { Outlet } from 'react-router';
import { RoutineProvider } from '../context/RoutineContext';

export function RootLayout() {
  return (
    <RoutineProvider>
      <Outlet />
    </RoutineProvider>
  );
}
