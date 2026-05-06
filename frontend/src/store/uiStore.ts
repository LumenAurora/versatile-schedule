import { create } from 'zustand';

type ViewType = 'dashboard' | 'tasks' | 'eisenhower' | 'calendar' | 'analytics';

interface UIState {
  sidebarOpen: boolean;
  currentView: ViewType;
  modalOpen: boolean;
  modalContent: React.ReactNode | null;
  toast: { message: string; type: 'success' | 'error' | 'info' } | null;

  toggleSidebar: () => void;
  setCurrentView: (view: ViewType) => void;
  openModal: (content: React.ReactNode) => void;
  closeModal: () => void;
  showToast: (message: string, type?: 'success' | 'error' | 'info') => void;
  hideToast: () => void;
}

export const useUIStore = create<UIState>((set) => ({
  sidebarOpen: true,
  currentView: 'dashboard',
  modalOpen: false,
  modalContent: null,
  toast: null,

  toggleSidebar: () => set((state) => ({ sidebarOpen: !state.sidebarOpen })),

  setCurrentView: (view) => set({ currentView: view }),

  openModal: (content) => set({ modalOpen: true, modalContent: content }),

  closeModal: () => set({ modalOpen: false, modalContent: null }),

  showToast: (message, type = 'info') =>
    set({ toast: { message, type } }),

  hideToast: () => set({ toast: null }),
}));
