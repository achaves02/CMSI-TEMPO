import { RouterProvider } from 'react-router';
import { router } from './routes';

export default function App() {
  return (
    <div className="w-full h-screen overflow-auto">
      <RouterProvider router={router} />
    </div>
  );
}
