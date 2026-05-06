import { useEffect, useState } from 'react';
import { useTaskStore } from '../store/taskStore';
import { Task } from '../types/task';

interface DashboardStats {
  total_tasks: number;
  pending_tasks: number;
  completed_today: number;
  overdue_tasks: number;
  quadrant_distribution: {
    q1: number;
    q2: number;
    q3: number;
    q4: number;
  };
}

const Dashboard = () => {
  const { tasks, fetchTasks } = useTaskStore();
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [todos, setTodos] = useState<Task[]>([]);

  useEffect(() => {
    fetchTasks();
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      // Fetch overview stats
      const overviewRes = await fetch('/api/v1/dashboard/overview');
      const overviewData = await overviewRes.json();
      setStats(overviewData);

      // Fetch today's todos
      const todosRes = await fetch('/api/v1/dashboard/todos');
      const todosData = await todosRes.json();
      setTodos(todosData);
    } catch (error) {
      console.error('Failed to fetch dashboard data:', error);
    }
  };

  return (
    <div className="space-y-6">
      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="总任务"
          value={stats?.total_tasks || 0}
          icon="📋"
          color="bg-blue-500"
        />
        <StatCard
          title="待完成"
          value={stats?.pending_tasks || 0}
          icon="⏳"
          color="bg-yellow-500"
        />
        <StatCard
          title="今日完成"
          value={stats?.completed_today || 0}
          icon="✓"
          color="bg-green-500"
        />
        <StatCard
          title="已逾期"
          value={stats?.overdue_tasks || 0}
          icon="⚠"
          color="bg-red-500"
        />
      </div>

      {/* Quadrant Distribution */}
      <div className="bg-white rounded-xl shadow-sm p-6">
        <h3 className="text-lg font-semibold mb-4">四象限分布</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <QuadrantCard
            label="Q1 立即执行"
            count={stats?.quadrant_distribution.q1 || 0}
            color="bg-red-100 text-red-700 border-red-300"
          />
          <QuadrantCard
            label="Q2 计划安排"
            count={stats?.quadrant_distribution.q2 || 0}
            color="bg-blue-100 text-blue-700 border-blue-300"
          />
          <QuadrantCard
            label="Q3 委派他人"
            count={stats?.quadrant_distribution.q3 || 0}
            color="bg-yellow-100 text-yellow-700 border-yellow-300"
          />
          <QuadrantCard
            label="Q4 减少消除"
            count={stats?.quadrant_distribution.q4 || 0}
            color="bg-gray-100 text-gray-700 border-gray-300"
          />
        </div>
      </div>

      {/* Today's Todos */}
      <div className="bg-white rounded-xl shadow-sm p-6">
        <h3 className="text-lg font-semibold mb-4">今日待办</h3>
        {todos.length === 0 ? (
          <p className="text-gray-500 text-center py-8">今日没有待办任务 🎉</p>
        ) : (
          <ul className="space-y-3">
            {todos.map((task) => (
              <li
                key={task.id}
                className="flex items-center justify-between p-4 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors"
              >
                <div>
                  <p className="font-medium">{task.title}</p>
                  <p className="text-sm text-gray-500">
                    {task.due_date && new Date(task.due_date).toLocaleTimeString()}
                  </p>
                </div>
                <span
                  className={`px-3 py-1 rounded-full text-xs font-medium ${
                    task.priority === 4
                      ? 'bg-red-100 text-red-700'
                      : task.priority >= 2
                      ? 'bg-blue-100 text-blue-700'
                      : 'bg-gray-100 text-gray-700'
                  }`}
                >
                  Q{task.priority}
                </span>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
};

const StatCard = ({
  title,
  value,
  icon,
  color,
}: {
  title: string;
  value: number;
  icon: string;
  color: string;
}) => (
  <div className="bg-white rounded-xl shadow-sm p-6 flex items-center gap-4">
    <div className={`w-12 h-12 ${color} rounded-lg flex items-center justify-center text-2xl`}>
      {icon}
    </div>
    <div>
      <p className="text-sm text-gray-500">{title}</p>
      <p className="text-2xl font-bold text-gray-800">{value}</p>
    </div>
  </div>
);

const QuadrantCard = ({
  label,
  count,
  color,
}: {
  label: string;
  count: number;
  color: string;
}) => (
  <div className={`${color} border-2 rounded-lg p-4 text-center`}>
    <p className="text-sm font-medium mb-1">{label}</p>
    <p className="text-3xl font-bold">{count}</p>
  </div>
);

export default Dashboard;
