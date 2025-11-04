import { StateCreator } from 'zustand';
import { Journey, FareCalculationResponse } from '@/types/journey';

export interface JourneySlice {
  journeys: Journey[];
  fareResults: FareCalculationResponse | null;
  isLoading: boolean;
  error: string | null;
  
  // Actions
  setJourneys: (journeys: Journey[]) => void;
  addJourney: (journey: Journey) => void;
  removeJourney: (id: string) => void;
  updateJourney: (id: string, updates: Partial<Journey>) => void;
  setFareResults: (results: FareCalculationResponse) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  clearResults: () => void;
  resetJourneys: () => void;
}

export const createJourneySlice: StateCreator<
  JourneySlice,
  [['zustand/devtools', never]],
  [],
  JourneySlice
> = (set, get) => ({
  journeys: [],
  fareResults: null,
  isLoading: false,
  error: null,

  setJourneys: (journeys) =>
    set({ journeys }, false, 'journey/setJourneys'),

  addJourney: (journey) =>
    set(
      (state) => ({
        journeys: [...state.journeys, journey],
      }),
      false,
      'journey/addJourney'
    ),

  removeJourney: (id) =>
    set(
      (state) => ({
        journeys: state.journeys.filter((journey) => journey.id !== id),
      }),
      false,
      'journey/removeJourney'
    ),

  updateJourney: (id, updates) =>
    set(
      (state) => ({
        journeys: state.journeys.map((journey) =>
          journey.id === id ? { ...journey, ...updates } : journey
        ),
      }),
      false,
      'journey/updateJourney'
    ),

  setFareResults: (results) =>
    set({ fareResults: results, error: null }, false, 'journey/setFareResults'),

  setLoading: (loading) =>
    set({ isLoading: loading }, false, 'journey/setLoading'),

  setError: (error) =>
    set({ error, isLoading: false }, false, 'journey/setError'),

  clearResults: () =>
    set({ fareResults: null, error: null }, false, 'journey/clearResults'),

  resetJourneys: () =>
    set(
      {
        journeys: [],
        fareResults: null,
        isLoading: false,
        error: null,
      },
      false,
      'journey/resetJourneys'
    ),
});
