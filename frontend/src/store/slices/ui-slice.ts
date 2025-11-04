import { StateCreator } from 'zustand';

export interface UISlice {
  theme: 'light' | 'dark';
  sidebarOpen: boolean;
  notifications: Notification[];
  
  // Actions
  setTheme: (theme: 'light' | 'dark') => void;
  toggleSidebar: () => void;
  setSidebarOpen: (open: boolean) => void;
  addNotification: (notification: Omit<Notification, 'id'>) => void;
  removeNotification: (id: string) => void;
  clearNotifications: () => void;
}

export interface Notification {
  id: string;
  type: 'success' | 'error' | 'warning' | 'info';
  title: string;
  message?: string;
  duration?: number;
}

export const createUISlice: StateCreator<
  UISlice,
  [['zustand/devtools', never]],
  [],
  UISlice
> = (set, get) => ({
  theme: 'light',
  sidebarOpen: false,
  notifications: [],

  setTheme: (theme) =>
    set({ theme }, false, 'ui/setTheme'),

  toggleSidebar: () =>
    set((state) => ({ sidebarOpen: !state.sidebarOpen }), false, 'ui/toggleSidebar'),

  setSidebarOpen: (open) =>
    set({ sidebarOpen: open }, false, 'ui/setSidebarOpen'),

  addNotification: (notification) => {
    const id = Date.now().toString();
    const newNotification: Notification = {
      ...notification,
      id,
      duration: notification.duration || 5000,
    };

    set(
      (state) => ({
        notifications: [...state.notifications, newNotification],
      }),
      false,
      'ui/addNotification'
    );

    // Auto remove notification after duration
    if (newNotification.duration && newNotification.duration > 0) {
      setTimeout(() => {
        get().removeNotification(id);
      }, newNotification.duration);
    }
  },

  removeNotification: (id) =>
    set(
      (state) => ({
        notifications: state.notifications.filter((n) => n.id !== id),
      }),
      false,
      'ui/removeNotification'
    ),

  clearNotifications: () =>
    set({ notifications: [] }, false, 'ui/clearNotifications'),
});
