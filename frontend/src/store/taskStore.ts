import { create } from 'zustand';
import { Task, Category, CreateTaskInput, UpdateTaskInput } from '../types/task';
import { taskApi } from '../services/taskApi';
import { categoryApi } from '../services/categoryApi';

interface TaskState {
  // Data
  tasks: Task[];
  categories: Category[];
  loading: boolean;
  error: string | null;

  // Filters
  filters: {
    status?: string;
    categoryId?: number;
    isUrgent?: boolean;
    isImportant?: boolean;
  };

  // Actions
  fetchTasks: () => Promise<void>;
  fetchCategories: () => Promise<void>;
  createTask: (task: CreateTaskInput) => Promise<Task>;
  updateTask: (id: number, updates: UpdateTaskInput) => Promise<Task>;
  deleteTask: (id: number) => Promise<void>;
  completeTask: (id: number) => Promise<Task>;
  uncompleteTask: (id: number) => Promise<Task>;
  setFilters: (filters: Partial<TaskState['filters']>) => void;
}

export const useTaskStore = create<TaskState>((set, get) => ({
  tasks: [],
  categories: [],
  loading: false,
  error: null,
  filters: {},

  fetchTasks: async () => {
    set({ loading: true, error: null });
    try {
      const { filters } = get();
      const response = await taskApi.getTasks({
        status: filters.status,
        category_id: filters.categoryId,
        is_urgent: filters.isUrgent,
        is_important: filters.isImportant,
      });
      set({ tasks: response.tasks, loading: false });
    } catch (error: any) {
      set({ error: error.message, loading: false });
    }
  },

  fetchCategories: async () => {
    try {
      const categories = await categoryApi.getCategories();
      set({ categories });
    } catch (error: any) {
      set({ error: error.message });
    }
  },

  createTask: async (taskData: CreateTaskInput) => {
    const task = await taskApi.createTask(taskData);
    set((state) => ({ tasks: [...state.tasks, task] }));
    return task;
  },

  updateTask: async (id: number, updates: UpdateTaskInput) => {
    const task = await taskApi.updateTask(id, updates);
    set((state) => ({
      tasks: state.tasks.map((t) => (t.id === id ? task : t)),
    }));
    return task;
  },

  deleteTask: async (id: number) => {
    await taskApi.deleteTask(id);
    set((state) => ({
      tasks: state.tasks.filter((t) => t.id !== id),
    }));
  },

  completeTask: async (id: number) => {
    const task = await taskApi.completeTask(id);
    set((state) => ({
      tasks: state.tasks.map((t) => (t.id === id ? task : t)),
    }));
    return task;
  },

  uncompleteTask: async (id: number) => {
    const task = await taskApi.uncompleteTask(id);
    set((state) => ({
      tasks: state.tasks.map((t) => (t.id === id ? task : t)),
    }));
    return task;
  },

  setFilters: (filters) => {
    set((state) => ({ filters: { ...state.filters, ...filters } }));
    get().fetchTasks();
  },
}));
