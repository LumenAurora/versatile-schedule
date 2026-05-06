import { useEffect, useState } from 'react';
import { useTaskStore } from '../store/taskStore';
import { Task } from '../types/task';
import TaskForm from '../components/task/TaskForm';

type TaskView = 'active' | 'completed';

const Tasks = () => {
  const { tasks, fetchTasks, deleteTask, completeTask, uncompleteTask } = useTaskStore();
  const [showForm, setShowForm] = useState(false);
  const [view, setView] = useState<TaskView>('active');

  useEffect(() => {
    fetchTasks();
  }, []);

  // Filter tasks by view
  const activeTasks = tasks.filter((t) => t.status !== 'completed');
  const completedTasks = tasks.filter((t) => t.status === 'completed');
  const displayTasks = view === 'active' ? activeTasks : completedTasks;

  const handleComplete = async (id: number) => {
    await completeTask(id);
  };

  const handleUncomplete = async (id: number) => {
    await uncompleteTask(id);
  };

  const handleDelete = async (id: number) => {
    if (confirm('确定要删除这个任务吗？')) {
      await deleteTask(id);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold text-gray-800">任务列表</h2>
        <button
          onClick={() => setShowForm(true)}
          className="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary/90 transition-colors"
        >
          + 新建任务
        </button>
      </div>

      {/* View Tabs */}
      <div className="flex gap-2 bg-white rounded-lg p-1 shadow-sm w-fit">
        <button
          onClick={() => setView('active')}
          className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
            view === 'active'
              ? 'bg-primary text-white'
              : 'text-gray-600 hover:bg-gray-100'
          }`}
        >
          待完成 ({activeTasks.length})
        </button>
        <button
          onClick={() => setView('completed')}
          className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
            view === 'completed'
              ? 'bg-primary text-white'
              : 'text-gray-600 hover:bg-gray-100'
          }`}
        >
          已完成 ({completedTasks.length})
        </button>
      </div>

      {/* Task List */}
      <div className="bg-white rounded-xl shadow-sm">
        {displayTasks.length === 0 ? (
          <div className="p-12 text-center text-gray-500">
            <p className="text-4xl mb-4">
              {view === 'active' ? '📝' : '📭'}
            </p>
            <p>
              {view === 'active'
                ? '暂无待完成任务，点击右上方按钮创建新任务！'
                : '暂无已完成任务'}
            </p>
          </div>
        ) : (
          <ul className="divide-y divide-gray-100">
            {displayTasks.map((task) => (
              <TaskItem
                key={task.id}
                task={task}
                onComplete={handleComplete}
                onUncomplete={handleUncomplete}
                onDelete={handleDelete}
              />
            ))}
          </ul>
        )}
      </div>

      {/* Task Form Modal */}
      {showForm && (
        <TaskForm
          onClose={() => setShowForm(false)}
          onSuccess={() => {
            setShowForm(false);
            fetchTasks();
          }}
        />
      )}
    </div>
  );
};

const TaskItem = ({
  task,
  onComplete,
  onUncomplete,
  onDelete,
}: {
  task: Task;
  onComplete: (id: number) => void;
  onUncomplete: (id: number) => void;
  onDelete: (id: number) => void;
}) => {
  const isCompleted = task.status === 'completed';

  const getPriorityLabel = (priority: number) => {
    const labels: Record<number, string> = {
      4: 'Q1 紧急重要',
      3: 'Q3 紧急',
      2: 'Q2 重要',
      1: 'Q4 普通',
    };
    return labels[priority] || 'Q4';
  };

  return (
    <li
      className={`p-4 transition-colors ${
        isCompleted ? 'bg-gray-50' : 'hover:bg-gray-50'
      }`}
    >
      <div className="flex items-start justify-between gap-4">
        <div className="flex-1">
          <div className="flex items-center gap-2 mb-1">
            <h3
              className={`font-medium ${
                isCompleted ? 'line-through text-gray-400' : 'text-gray-800'
              }`}
            >
              {task.title}
            </h3>
            {isCompleted && (
              <span className="px-2 py-0.5 rounded text-xs bg-green-100 text-green-700">
                已完成
              </span>
            )}
          </div>
          {task.description && (
            <p
              className={`text-sm mb-2 ${
                isCompleted ? 'text-gray-400' : 'text-gray-600'
              }`}
            >
              {task.description}
            </p>
          )}
          <div className="flex items-center gap-4 text-sm text-gray-500">
            {task.due_date && (
              <span className={isCompleted ? 'text-gray-400' : ''}>
                📅 {new Date(task.due_date).toLocaleDateString()}
              </span>
            )}
            {!isCompleted && (
              <>
                <span className="text-xs px-2 py-0.5 bg-gray-100 rounded">
                  {getPriorityLabel(task.priority)}
                </span>
                {task.is_urgent && (
                  <span className="text-red-500">🔥 紧急</span>
                )}
                {task.is_important && (
                  <span className="text-blue-500">⭐ 重要</span>
                )}
              </>
            )}
            {isCompleted && task.completed_at && (
              <span className="text-xs text-gray-400">
                完成于 {new Date(task.completed_at).toLocaleString()}
              </span>
            )}
          </div>
        </div>
        <div className="flex gap-2">
          {isCompleted ? (
            <button
              onClick={() => onUncomplete(task.id)}
              className="px-3 py-1 text-sm bg-blue-500 text-white rounded hover:bg-blue-600 transition-colors"
              title="撤销完成，恢复到四象限"
            >
              撤销完成
            </button>
          ) : (
            <button
              onClick={() => onComplete(task.id)}
              className="px-3 py-1 text-sm bg-green-500 text-white rounded hover:bg-green-600 transition-colors"
              title="完成任务，移入已完成收集箱"
            >
              完成
            </button>
          )}
          <button
            onClick={() => onDelete(task.id)}
            className="px-3 py-1 text-sm bg-red-500 text-white rounded hover:bg-red-600 transition-colors"
          >
            删除
          </button>
        </div>
      </div>
    </li>
  );
};

export default Tasks;
