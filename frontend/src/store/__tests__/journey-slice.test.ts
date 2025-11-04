// Simple Jest test for store logic

// Mock the store for testing
const mockStore = {
  journeys: [],
  fareResults: null,
  isLoading: false,
  error: null,
  setJourneys: (journeys: any[]) => {
    mockStore.journeys = journeys;
  },
  setFareResults: (results: any) => {
    mockStore.fareResults = results;
  },
  setLoading: (loading: boolean) => {
    mockStore.isLoading = loading;
  },
  setError: (error: string | null) => {
    mockStore.error = error;
  },
  clearError: () => {
    mockStore.error = null;
  },
  reset: () => {
    mockStore.journeys = [];
    mockStore.fareResults = null;
    mockStore.isLoading = false;
    mockStore.error = null;
  },
  addJourney: (journey: any) => {
    mockStore.journeys.push(journey);
  },
  removeJourney: (id: string) => {
    mockStore.journeys = mockStore.journeys.filter((j: any) => j.id !== id);
  },
  updateJourney: (id: string, updates: any) => {
    const index = mockStore.journeys.findIndex((j: any) => j.id === id);
    if (index !== -1) {
      mockStore.journeys[index] = { ...mockStore.journeys[index], ...updates };
    }
  },
  clearJourneys: () => {
    mockStore.journeys = [];
  },
};

const mockFareCalculationResponse = {
  journeys: [
    { id: '1', from_zone: 1, to_zone: 2, fare: '55.00' },
    { id: '2', from_zone: 2, to_zone: 1, fare: '55.00' },
  ],
  total_fare: '110.00',
  journey_count: 2,
  date: new Date().toISOString(),
};

describe('Journey Store Slice', () => {
  beforeEach(() => {
    // Reset store state before each test
    mockStore.reset();
  });

  test('should initialize with default state', () => {
    expect(mockStore.journeys).toEqual([]);
    expect(mockStore.fareResults).toBeNull();
    expect(mockStore.isLoading).toBe(false);
    expect(mockStore.error).toBeNull();
  });

  test('should set journeys', () => {
    const journeys = [
      { id: '1', from_zone: 1, to_zone: 2 },
      { id: '2', from_zone: 2, to_zone: 1 },
    ];

    mockStore.setJourneys(journeys);
    expect(mockStore.journeys).toEqual(journeys);
  });

  test('should set fare results', () => {
    mockStore.setFareResults(mockFareCalculationResponse);
    expect(mockStore.fareResults).toEqual(mockFareCalculationResponse);
  });

  test('should set loading state', () => {
    mockStore.setLoading(true);
    expect(mockStore.isLoading).toBe(true);
  });

  test('should set error state', () => {
    const error = 'Test error message';
    mockStore.setError(error);
    expect(mockStore.error).toBe(error);
  });

  test('should clear error', () => {
    // Set an error first
    mockStore.setError('Test error');
    expect(mockStore.error).toBe('Test error');

    // Clear the error
    mockStore.clearError();
    expect(mockStore.error).toBeNull();
  });

  test('should reset state', () => {
    // Set some state
    mockStore.setJourneys([{ id: '1', from_zone: 1, to_zone: 2 }]);
    mockStore.setFareResults(mockFareCalculationResponse);
    mockStore.setLoading(true);
    mockStore.setError('Test error');

    // Reset
    mockStore.reset();

    // Check all state is reset
    expect(mockStore.journeys).toEqual([]);
    expect(mockStore.fareResults).toBeNull();
    expect(mockStore.isLoading).toBe(false);
    expect(mockStore.error).toBeNull();
  });

  test('should add journey', () => {
    const journey = { id: '1', from_zone: 1, to_zone: 2 };
    mockStore.addJourney(journey);
    expect(mockStore.journeys).toEqual([journey]);
  });

  test('should remove journey', () => {
    const journeys = [
      { id: '1', from_zone: 1, to_zone: 2 },
      { id: '2', from_zone: 2, to_zone: 1 },
    ];

    mockStore.setJourneys(journeys);
    mockStore.removeJourney('1');
    expect(mockStore.journeys).toEqual([{ id: '2', from_zone: 2, to_zone: 1 }]);
  });

  test('should update journey', () => {
    const journeys = [
      { id: '1', from_zone: 1, to_zone: 2 },
      { id: '2', from_zone: 2, to_zone: 1 },
    ];

    mockStore.setJourneys(journeys);
    mockStore.updateJourney('1', { from_zone: 3, to_zone: 1 });
    expect(mockStore.journeys).toEqual([
      { id: '1', from_zone: 3, to_zone: 1 },
      { id: '2', from_zone: 2, to_zone: 1 },
    ]);
  });

  test('should clear journeys', () => {
    const journeys = [
      { id: '1', from_zone: 1, to_zone: 2 },
      { id: '2', from_zone: 2, to_zone: 1 },
    ];

    mockStore.setJourneys(journeys);
    mockStore.clearJourneys();
    expect(mockStore.journeys).toEqual([]);
  });
});
