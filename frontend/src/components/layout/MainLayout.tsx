import { Outlet, useNavigate, useLocation } from 'react-router-dom';
import { useUIStore } from '../../store/uiStore';
import Sidebar from './Sidebar';
import Header from './Header';

const MainLayout = () => {
  const { sidebarOpen, currentView, setCurrentView } = useUIStore();
  const navigate = useNavigate();
  const location = useLocation();

  // Sync current view with URL
  const pathToView: Record<string, typeof currentView> = {
    '/dashboard': 'dashboard',
    '/tasks': 'tasks',
    '/eisenhower': 'eisenhower',
    '/calendar': 'calendar',
    '/analytics': 'analytics',
    '/settings': 'settings',
  };

  const viewFromPath = pathToView[location.pathname];
  if (viewFromPath && viewFromPath !== currentView) {
    setCurrentView(viewFromPath);
  }

  return (
    <div className="flex h-screen bg-gray-50">
      <Sidebar />
      <div className="flex-1 flex flex-col overflow-hidden">
        <Header />
        <main className="flex-1 overflow-y-auto p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
};

export default MainLayout;
