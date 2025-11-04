export const storeUtils = {
  // Get current store state
  getState: () => {
    const { useAppStore } = require('./index');
    return useAppStore.getState();
  },

  // Subscribe to store changes
  subscribe: (listener: (state: any) => void) => {
    const { useAppStore } = require('./index');
    return useAppStore.subscribe(listener);
  },

  // Reset entire store to initial state
  resetStore: () => {
    const { useAppStore } = require('./index');
    const { resetJourneys, clearNotifications, clearData } =
      useAppStore.getState();
    resetJourneys();
    clearNotifications();
    clearData();
  },

  // Log current state to console
  logState: () => {
    const { useAppStore } = require('./index');
    console.group('🏪 PearlCard Store State');
    const state = useAppStore.getState();

    console.group('🧩 Journey Slice');
    console.log('Journeys:', state.journeys);
    console.log('Fare Results:', state.fareResults);
    console.log('Loading:', state.isLoading);
    console.log('Error:', state.error);
    console.groupEnd();

    console.group('🧩 UI Slice');
    console.log('Theme:', state.theme);
    console.log('Sidebar Open:', state.sidebarOpen);
    console.log('Notifications:', state.notifications);
    console.groupEnd();

    console.group('🧩 Data Slice');
    console.log('Zones:', state.zones);
    console.log('Stations:', state.stations);
    console.log('Fare Rules:', state.fareRules);
    console.log('Data Loading:', state.isDataLoading);
    console.log('Data Error:', state.dataError);
    console.log('Last Data Fetch:', state.lastDataFetch);
    console.groupEnd();

    console.groupEnd();
  },
};

// Development helper - expose to window in dev mode
if (typeof window !== 'undefined' && process.env.NODE_ENV === 'development') {
  (window as any).storeUtils = storeUtils;
  // Lazy load the store to avoid circular dependency
  Object.defineProperty(window, 'pearlCardStore', {
    get() {
      const { useAppStore } = require('./index');
      return useAppStore;
    },
  });
}
