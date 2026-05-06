const Settings = () => {
  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-800">设置</h2>

      <div className="bg-white rounded-xl shadow-sm divide-y">
        {/* Profile Section */}
        <div className="p-6">
          <h3 className="text-lg font-semibold mb-4">个人资料</h3>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                用户名
              </label>
              <input
                type="text"
                defaultValue="用户"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg"
              />
            </div>
          </div>
        </div>

        {/* Notification Settings */}
        <div className="p-6">
          <h3 className="text-lg font-semibold mb-4">通知设置</h3>
          <div className="space-y-3">
            <label className="flex items-center gap-3 cursor-pointer">
              <input type="checkbox" defaultChecked className="w-4 h-4" />
              <span>浏览器桌面通知</span>
            </label>
            <label className="flex items-center gap-3 cursor-pointer">
              <input type="checkbox" defaultChecked className="w-4 h-4" />
              <span>首页待办提醒</span>
            </label>
            <label className="flex items-center gap-3 cursor-pointer">
              <input type="checkbox" className="w-4 h-4" />
              <span>邮件提醒（需配置SMTP）</span>
            </label>
          </div>
        </div>

        {/* Sync Settings */}
        <div className="p-6">
          <h3 className="text-lg font-semibold mb-4">同步设置</h3>
          <p className="text-gray-500 text-sm mb-4">
            多设备同步功能开发中...
          </p>
          <div className="space-y-3">
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <span>P2P 同步</span>
              <span className="text-xs text-gray-500">即将推出</span>
            </div>
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <span>局域网同步</span>
              <span className="text-xs text-gray-500">即将推出</span>
            </div>
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <span>文件导出导入</span>
              <span className="text-xs text-gray-500">即将推出</span>
            </div>
          </div>
        </div>

        {/* About */}
        <div className="p-6">
          <h3 className="text-lg font-semibold mb-4">关于</h3>
          <div className="text-sm text-gray-600 space-y-2">
            <p>版本: 1.0.0</p>
            <p>个人能效管理系统</p>
            <p>基于 React + FastAPI + SQLite 构建</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Settings;
