export interface Task {
  id: number;
  title: string;
  description?: string;
  category_id?: number;
  category?: Category;
  is_urgent: boolean;
  is_important: boolean;
  status: 'pending' | 'in_progress' | 'completed' | 'cancelled';
  due_date?: string;
  start_date?: string;
  completed_at?: string;
  recurrence_rule?: string;
  recurrence_parent_id?: number;
  is_recurring_instance: boolean;
  priority: number;
  tags?: string;
  estimated_minutes?: number;
  actual_minutes?: number;
  version: number;
  created_at: string;
  updated_at: string;
}

export interface Category {
  id: number;
  name: string;
  color: string;
  icon?: string;
  sort_order: number;
  is_active: boolean;
  created_at: string;
}

export interface TaskListResponse {
  tasks: Task[];
  total: number;
  page: number;
  limit: number;
}

export interface CreateTaskInput {
  title: string;
  description?: string;
  category_id?: number;
  is_urgent?: boolean;
  is_important?: boolean;
  due_date?: string;
  start_date?: string;
  recurrence_rule?: string;
  tags?: string;
  estimated_minutes?: number;
}

export interface UpdateTaskInput extends Partial<CreateTaskInput> {
  status?: string;
  completed_at?: string;
  actual_minutes?: number;
}
