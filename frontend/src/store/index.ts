import { useMemo } from 'react';
import { create } from 'zustand';
import { devtools, subscribeWithSelector } from 'zustand/middleware';
import { DataSlice, createDataSlice } from './slices/data-slice';
import { JourneySlice, createJourneySlice } from './slices/journey-slice';
import { UISlice, createUISlice } from './slices/ui-slice';

export type AppStore = JourneySlice & UISlice & DataSlice;

export const useAppStore = create<AppStore>()(
  subscribeWithSelector(
    devtools(
      (...a) => ({
        ...createJourneySlice(...a),
        ...createUISlice(...a),
        ...createDataSlice(...a),
      }),
      {
        name: 'PearlCard-Store',
        enabled:
          typeof window !== 'undefined' &&
          process.env.NODE_ENV === 'development',
      }
    )
  )
);

// Cached selector hooks to prevent infinite loops
export const useJourneyStore = () => {
  const journeys = useAppStore((state) => state.journeys);
  const fareResults = useAppStore((state) => state.fareResults);
  const isLoading = useAppStore((state) => state.isLoading);
  const error = useAppStore((state) => state.error);
  const setJourneys = useAppStore((state) => state.setJourneys);
  const addJourney = useAppStore((state) => state.addJourney);
  const removeJourney = useAppStore((state) => state.removeJourney);
  const updateJourney = useAppStore((state) => state.updateJourney);
  const setFareResults = useAppStore((state) => state.setFareResults);
  const setLoading = useAppStore((state) => state.setLoading);
  const setError = useAppStore((state) => state.setError);
  const clearResults = useAppStore((state) => state.clearResults);
  const resetJourneys = useAppStore((state) => state.resetJourneys);

  return useMemo(
    () => ({
      journeys,
      fareResults,
      isLoading,
      error,
      setJourneys,
      addJourney,
      removeJourney,
      updateJourney,
      setFareResults,
      setLoading,
      setError,
      clearResults,
      resetJourneys,
    }),
    [
      journeys,
      fareResults,
      isLoading,
      error,
      setJourneys,
      addJourney,
      removeJourney,
      updateJourney,
      setFareResults,
      setLoading,
      setError,
      clearResults,
      resetJourneys,
    ]
  );
};

export const useUIStore = () => {
  const theme = useAppStore((state) => state.theme);
  const sidebarOpen = useAppStore((state) => state.sidebarOpen);
  const notifications = useAppStore((state) => state.notifications);
  const setTheme = useAppStore((state) => state.setTheme);
  const toggleSidebar = useAppStore((state) => state.toggleSidebar);
  const setSidebarOpen = useAppStore((state) => state.setSidebarOpen);
  const addNotification = useAppStore((state) => state.addNotification);
  const removeNotification = useAppStore((state) => state.removeNotification);
  const clearNotifications = useAppStore((state) => state.clearNotifications);

  return useMemo(
    () => ({
      theme,
      sidebarOpen,
      notifications,
      setTheme,
      toggleSidebar,
      setSidebarOpen,
      addNotification,
      removeNotification,
      clearNotifications,
    }),
    [
      theme,
      sidebarOpen,
      notifications,
      setTheme,
      toggleSidebar,
      setSidebarOpen,
      addNotification,
      removeNotification,
      clearNotifications,
    ]
  );
};

export const useDataStore = () => {
  const zones = useAppStore((state) => state.zones);
  const stations = useAppStore((state) => state.stations);
  const fareRules = useAppStore((state) => state.fareRules);
  const isDataLoading = useAppStore((state) => state.isDataLoading);
  const dataError = useAppStore((state) => state.dataError);
  const lastDataFetch = useAppStore((state) => state.lastDataFetch);
  const setZones = useAppStore((state) => state.setZones);
  const setStations = useAppStore((state) => state.setStations);
  const setFareRules = useAppStore((state) => state.setFareRules);
  const setDataLoading = useAppStore((state) => state.setDataLoading);
  const setDataError = useAppStore((state) => state.setDataError);
  const updateLastDataFetch = useAppStore((state) => state.updateLastDataFetch);
  const clearData = useAppStore((state) => state.clearData);
  const getZoneById = useAppStore((state) => state.getZoneById);
  const getStationsByZone = useAppStore((state) => state.getStationsByZone);
  const getFareRule = useAppStore((state) => state.getFareRule);

  return useMemo(
    () => ({
      zones,
      stations,
      fareRules,
      isDataLoading,
      dataError,
      lastDataFetch,
      setZones,
      setStations,
      setFareRules,
      setDataLoading,
      setDataError,
      updateLastDataFetch,
      clearData,
      getZoneById,
      getStationsByZone,
      getFareRule,
    }),
    [
      zones,
      stations,
      fareRules,
      isDataLoading,
      dataError,
      lastDataFetch,
      setZones,
      setStations,
      setFareRules,
      setDataLoading,
      setDataError,
      updateLastDataFetch,
      clearData,
      getZoneById,
      getStationsByZone,
      getFareRule,
    ]
  );
};
