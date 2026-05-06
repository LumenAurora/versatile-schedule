import { useUIStore } from '../../store/uiStore';

const Header = () => {
  const { toggleSidebar, showToast } = useUIStore();

  return (
    <header className="bg-white shadow-sm px-6 py-4 flex items-center justify-between">
      <div className="flex items-center gap-4">
        <button
          onClick={toggleSidebar}
          className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
        >
          ☰
        </button>
        <h2 className="text-lg font-semibold text-gray-800">
          个人能效管理系统
        </h2>
      </div>

      <div className="flex items-center gap-4">
        <button
          onClick={() => showToast('通知功能开发中...', 'info')}
          className="p-2 hover:bg-gray-100 rounded-lg transition-colors relative"
        >
          🔔
          <span className="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full"></span>
        </button>
        <div className="w-10 h-10 bg-gradient-to-br from-primary to-secondary rounded-full flex items-center justify-center text-white font-bold">
          U
        </div>
      </div>
    </header>
  );
};

export default Header;
