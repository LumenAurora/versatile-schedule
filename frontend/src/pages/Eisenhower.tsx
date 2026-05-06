import { useEffect } from 'react';
import { useTaskStore } from '../store/taskStore';
import { Task } from '../types/task';

const Eisenhower = () => {
  const { tasks, fetchTasks } = useTaskStore();

  useEffect(() => {
    fetchTasks();
  }, []);

  // Classify tasks into quadrants - EXCLUDE completed tasks (like TickTick)
  const activeTasks = tasks.filter((t) => t.status !== 'completed');
  const q1Tasks = activeTasks.filter((t) => t.is_urgent && t.is_important);
  const q2Tasks = activeTasks.filter((t) => !t.is_urgent && t.is_important);
  const q3Tasks = activeTasks.filter((t) => t.is_urgent && !t.is_important);
  const q4Tasks = activeTasks.filter((t) => !t.is_urgent && !t.is_important);

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-800">艾森豪威尔矩阵</h2>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Q1: Urgent + Important */}
        <Quadrant
          title="Q1 立即执行"
          subtitle="紧急且重要"
          tasks={q1Tasks}
          color="red"
          icon="🔥"
        />

        {/* Q2: Not Urgent + Important */}
        <Quadrant
          title="Q2 计划安排"
          subtitle="重要不紧急"
          tasks={q2Tasks}
          color="blue"
          icon="📅"
        />

        {/* Q3: Urgent + Not Important */}
        <Quadrant
          title="Q3 委派他人"
          subtitle="紧急不重要"
          tasks={q3Tasks}
          color="yellow"
          icon="👥"
        />

        {/* Q4: Not Urgent + Not Important */}
        <Quadrant
          title="Q4 减少消除"
          subtitle="不紧急不重要"
          tasks={q4Tasks}
          color="gray"
          icon="🗑"
        />
      </div>
    </div>
  );
};

const Quadrant = ({
  title,
  subtitle,
  tasks,
  color,
  icon,
}: {
  title: string;
  subtitle: string;
  tasks: Task[];
  color: 'red' | 'blue' | 'yellow' | 'gray';
  icon: string;
}) => {
  const colorClasses = {
    red: 'border-red-300 bg-red-50',
    blue: 'border-blue-300 bg-blue-50',
    yellow: 'border-yellow-300 bg-yellow-50',
    gray: 'border-gray-300 bg-gray-50',
  };

  const headerColors = {
    red: 'bg-red-500 text-white',
    blue: 'bg-blue-500 text-white',
    yellow: 'bg-yellow-500 text-white',
    gray: 'bg-gray-500 text-white',
  };

  return (
    <div className={`rounded-xl border-2 ${colorClasses[color]} overflow-hidden`}>
      <div className={`${headerColors[color]} px-4 py-3 flex items-center justify-between`}>
        <div>
          <h3 className="font-bold text-lg">{title}</h3>
          <p className="text-xs opacity-90">{subtitle}</p>
        </div>
        <span className="text-2xl">{icon}</span>
      </div>

      <div className="p-4 min-h-[200px] max-h-[400px] overflow-y-auto">
        {tasks.length === 0 ? (
          <p className="text-center text-gray-500 py-8">暂无任务</p>
        ) : (
          <ul className="space-y-2">
            {tasks.map((task) => (
              <li
                key={task.id}
                className="bg-white rounded-lg p-3 shadow-sm hover:shadow-md transition-shadow"
              >
                <p className="font-medium text-sm">{task.title}</p>
                {task.due_date && (
                  <p className="text-xs text-gray-500 mt-1">
                    📅 {new Date(task.due_date).toLocaleDateString()}
                  </p>
                )}
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
};

export default Eisenhower;
