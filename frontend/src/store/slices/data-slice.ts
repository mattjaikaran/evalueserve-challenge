import { FareRule, Station, Zone } from '@/types/journey';
import { StateCreator } from 'zustand';

export interface DataSlice {
  zones: Zone[];
  stations: Station[];
  fareRules: FareRule[];
  isDataLoading: boolean;
  dataError: string | null;
  lastDataFetch: Date | null;

  // Actions
  setZones: (zones: Zone[]) => void;
  setStations: (stations: Station[]) => void;
  setFareRules: (fareRules: FareRule[]) => void;
  setDataLoading: (loading: boolean) => void;
  setDataError: (error: string | null) => void;
  updateLastDataFetch: () => void;
  clearData: () => void;

  // Computed/Helper methods
  getZoneById: (id: number) => Zone | undefined;
  getStationsByZone: (zoneId: number) => Station[];
  getFareRule: (fromZone: number, toZone: number) => FareRule | undefined;
}

export const createDataSlice: StateCreator<
  DataSlice,
  [['zustand/devtools', never]],
  [],
  DataSlice
> = (set, get) => ({
  zones: [],
  stations: [],
  fareRules: [],
  isDataLoading: false,
  dataError: null,
  lastDataFetch: null,

  setZones: (zones) => set({ zones }, false, 'data/setZones'),

  setStations: (stations) => set({ stations }, false, 'data/setStations'),

  setFareRules: (fareRules) => set({ fareRules }, false, 'data/setFareRules'),

  setDataLoading: (loading) =>
    set({ isDataLoading: loading }, false, 'data/setDataLoading'),

  setDataError: (error) =>
    set({ dataError: error, isDataLoading: false }, false, 'data/setDataError'),

  updateLastDataFetch: () =>
    set({ lastDataFetch: new Date() }, false, 'data/updateLastDataFetch'),

  clearData: () =>
    set(
      {
        zones: [],
        stations: [],
        fareRules: [],
        isDataLoading: false,
        dataError: null,
        lastDataFetch: null,
      },
      false,
      'data/clearData'
    ),

  // Helper methods
  getZoneById: (id) => {
    const { zones } = get();
    return zones.find((zone) => zone.id === id);
  },

  getStationsByZone: (zoneId) => {
    const { stations } = get();
    return stations.filter((station) => station.zone_id === zoneId);
  },

  getFareRule: (fromZone, toZone) => {
    const { fareRules } = get();
    return fareRules.find(
      (rule) =>
        (rule.from_zone_id === fromZone && rule.to_zone_id === toZone) ||
        (rule.from_zone_id === toZone && rule.to_zone_id === fromZone)
    );
  },
});
