import { NavLink } from 'react-router-dom';
import { useUIStore } from '../../store/uiStore';
import clsx from 'clsx';

const navItems = [
  { path: '/dashboard', label: '概览', icon: '📊' },
  { path: '/tasks', label: '任务', icon: '✓' },
  { path: '/eisenhower', label: '四象限', icon: '⊞' },
  { path: '/calendar', label: '日历', icon: '📅' },
  { path: '/analytics', label: '统计', icon: '📈' },
  { path: '/settings', label: '设置', icon: '⚙' },
];

const Sidebar = () => {
  const { sidebarOpen } = useUIStore();

  return (
    <aside
      className={clsx(
        'bg-white shadow-lg transition-all duration-300 flex flex-col',
        sidebarOpen ? 'w-64' : 'w-20'
      )}
    >
      {/* Logo */}
      <div className="p-6 border-b border-gray-100">
        <h1
          className={clsx(
            'text-xl font-bold text-primary transition-opacity',
            sidebarOpen ? 'opacity-100' : 'opacity-0 hidden'
          )}
        >
          能效系统
        </h1>
        {!sidebarOpen && <div className="text-2xl text-center">⚡</div>}
      </div>

      {/* Navigation */}
      <nav className="flex-1 p-4 space-y-2">
        {navItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            className={({ isActive }) =>
              clsx(
                'flex items-center gap-3 px-4 py-3 rounded-lg transition-colors',
                isActive
                  ? 'bg-primary text-white'
                  : 'text-gray-700 hover:bg-gray-100'
              )
            }
          >
            <span className="text-xl">{item.icon}</span>
            {sidebarOpen && <span className="font-medium">{item.label}</span>}
          </NavLink>
        ))}
      </nav>

      {/* Footer */}
      <div className="p-4 border-t border-gray-100">
        <div
          className={clsx(
            'text-xs text-gray-500 text-center',
            sidebarOpen ? 'block' : 'hidden'
          )}
        >
          v1.0.0
        </div>
      </div>
    </aside>
  );
};

export default Sidebar;
