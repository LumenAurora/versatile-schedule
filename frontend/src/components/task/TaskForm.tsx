import { useState } from 'react';
import { useTaskStore } from '../../store/taskStore';
import { CreateTaskInput } from '../../types/task';

interface TaskFormProps {
  onClose: () => void;
  onSuccess: () => void;
  initialData?: CreateTaskInput;
}

const TaskForm = ({ onClose, onSuccess, initialData }: TaskFormProps) => {
  const { createTask } = useTaskStore();
  const [formData, setFormData] = useState<CreateTaskInput>(
    initialData || {
      title: '',
      description: '',
      is_urgent: false,
      is_important: false,
    }
  );

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!formData.title.trim()) return;

    try {
      await createTask(formData);
      onSuccess();
    } catch (error) {
      console.error('Failed to create task:', error);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div className="bg-white rounded-xl shadow-xl w-full max-w-lg p-6">
        <h2 className="text-xl font-bold mb-4">
          {initialData ? '编辑任务' : '新建任务'}
        </h2>

        <form onSubmit={handleSubmit} className="space-y-4">
          {/* Title */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              标题 *
            </label>
            <input
              type="text"
              value={formData.title}
              onChange={(e) =>
                setFormData({ ...formData, title: e.target.value })
              }
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
              placeholder="输入任务标题"
              required
            />
          </div>

          {/* Description */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              描述
            </label>
            <textarea
              value={formData.description}
              onChange={(e) =>
                setFormData({ ...formData, description: e.target.value })
              }
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
              rows={3}
              placeholder="输入任务描述"
            />
          </div>

          {/* Eisenhower Matrix flags */}
          <div className="flex gap-4">
            <label className="flex items-center gap-2 cursor-pointer">
              <input
                type="checkbox"
                checked={formData.is_urgent}
                onChange={(e) =>
                  setFormData({ ...formData, is_urgent: e.target.checked })
                }
                className="w-4 h-4 text-primary rounded"
              />
              <span className="text-sm">🔥 紧急</span>
            </label>
            <label className="flex items-center gap-2 cursor-pointer">
              <input
                type="checkbox"
                checked={formData.is_important}
                onChange={(e) =>
                  setFormData({ ...formData, is_important: e.target.checked })
                }
                className="w-4 h-4 text-primary rounded"
              />
              <span className="text-sm">⭐ 重要</span>
            </label>
          </div>

          {/* Due Date */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              截止时间
            </label>
            <input
              type="datetime-local"
              value={
                formData.due_date
                  ? new Date(formData.due_date).toISOString().slice(0, 16)
                  : ''
              }
              onChange={(e) =>
                setFormData({ ...formData, due_date: e.target.value })
              }
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
            />
          </div>

          {/* Actions */}
          <div className="flex justify-end gap-3 pt-4">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
            >
              取消
            </button>
            <button
              type="submit"
              className="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary/90 transition-colors"
            >
              保存
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default TaskForm;
