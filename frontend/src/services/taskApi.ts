import api from './api';
import { Task, TaskListResponse, CreateTaskInput, UpdateTaskInput } from '../types/task';

export const taskApi = {
  // Get all tasks with filters
  getTasks: async (params?: {
    status?: string;
    category_id?: number;
    is_urgent?: boolean;
    is_important?: boolean;
    page?: number;
    limit?: number;
  }): Promise<TaskListResponse> => {
    const response = await api.get('/tasks', { params });
    return response.data;
  },

  // Get single task
  getTask: async (id: number): Promise<Task> => {
    const response = await api.get(`/tasks/${id}`);
    return response.data;
  },

  // Create task
  createTask: async (data: CreateTaskInput): Promise<Task> => {
    const response = await api.post('/tasks', data);
    return response.data;
  },

  // Update task
  updateTask: async (id: number, data: UpdateTaskInput): Promise<Task> => {
    const response = await api.put(`/tasks/${id}`, data);
    return response.data;
  },

  // Delete task
  deleteTask: async (id: number): Promise<void> => {
    await api.delete(`/tasks/${id}`);
  },

  // Complete task
  completeTask: async (id: number): Promise<Task> => {
    const response = await api.post(`/tasks/${id}/complete`);
    return response.data;
  },

  // Uncomplete task (undo completion)
  uncompleteTask: async (id: number): Promise<Task> => {
    const response = await api.post(`/tasks/${id}/uncomplete`);
    return response.data;
  },
};
