import { api } from '@/lib/api';
import {
  FareCalculationRequest,
  FareCalculationResponse,
  FareRule,
  Station,
  Zone,
} from '@/types/journey';
import { ERROR_MESSAGES, FARE_RULES } from '@/utils/constants';

// Enhanced error handling
const handleApiError = (error: any): never => {
  if (error.response) {
    // Server responded with error status
    const message =
      error.response.data?.message ||
      error.response.data?.detail ||
      ERROR_MESSAGES.serverError;
    throw new Error(message);
  } else if (error.request) {
    // Network error
    throw new Error(ERROR_MESSAGES.networkError);
  } else {
    // Other error
    throw new Error(error.message || ERROR_MESSAGES.unknownError);
  }
};

export const journeyService = {
  // Calculate fares for journeys
  calculateFares: async (
    data: FareCalculationRequest
  ): Promise<FareCalculationResponse> => {
    try {
      const response = await api.post('/api/pearlcard/fare/calculate', data);
      const backendData = response.data;

      // Transform backend response to match frontend interface
      const transformedResponse: FareCalculationResponse = {
        journeys: backendData.journeys.map((journey: any) => {
          // Get fare from backend response or calculate from FARE_RULES as fallback
          let fare = parseFloat(journey.fare_amount || 0);

          // If backend didn't provide fare, calculate it using FARE_RULES
          if (fare === 0) {
            const fareKey =
              `${journey.from_zone}-${journey.to_zone}` as keyof typeof FARE_RULES;
            fare = FARE_RULES[fareKey] || 0;
          }

          return {
            id:
              journey.id ||
              journey.journey_number?.toString() ||
              Math.random().toString(),
            from_zone: journey.from_zone,
            to_zone: journey.to_zone,
            fare_amount: fare,
            timestamp: journey.timestamp,
          };
        }),
        total_fare: parseFloat(backendData.total_fare || 0),
        date: new Date().toISOString(), // Add current date since backend doesn't provide it
      };

      return transformedResponse;
    } catch (error) {
      return handleApiError(error);
    }
  },

  // Get all zones
  getZones: async (): Promise<Zone[]> => {
    try {
      const response = await api.get('/api/pearlcard/fare/zones');
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  // Get all stations
  getStations: async (): Promise<Station[]> => {
    try {
      const response = await api.get('/api/pearlcard/journey/stations');
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  // Get fare rules
  getFareRules: async (): Promise<FareRule[]> => {
    try {
      const response = await api.get('/api/pearlcard/fare/rules');
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  // Get stations by zone
  getStationsByZone: async (zoneId: number): Promise<Station[]> => {
    try {
      const response = await api.get(
        `/api/pearlcard/journey/stations?zone_id=${zoneId}`
      );
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  // Health check endpoint
  healthCheck: async (): Promise<{ status: string; timestamp: string }> => {
    try {
      const response = await api.get('/api/health/');
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },
};
