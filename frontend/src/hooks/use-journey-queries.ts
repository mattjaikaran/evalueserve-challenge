import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { journeyService } from '@/services/journey-service';
import { FareCalculationRequest, FareCalculationResponse } from '@/types/journey';
import { useUIStore } from '@/store';

export const QUERY_KEYS = {
  zones: ['zones'] as const,
  stations: ['stations'] as const,
  fareRules: ['fare-rules'] as const,
  stationsByZone: (zoneId: number) => ['stations', 'by-zone', zoneId] as const,
  fareCalculations: ['fare-calculations'] as const,
  healthCheck: ['health-check'] as const,
};

export function useZones() {
  return useQuery({
    queryKey: QUERY_KEYS.zones,
    queryFn: journeyService.getZones,
    staleTime: 10 * 60 * 1000, // 10 minutes - zones don't change often
    gcTime: 30 * 60 * 1000, // 30 minutes cache time
    retry: 3,
    retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 30000),
  });
}

export function useStations() {
  return useQuery({
    queryKey: QUERY_KEYS.stations,
    queryFn: journeyService.getStations,
    staleTime: 10 * 60 * 1000, // 10 minutes - stations don't change often
    gcTime: 30 * 60 * 1000, // 30 minutes cache time
    retry: 3,
    retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 30000),
  });
}

export function useFareRules() {
  return useQuery({
    queryKey: QUERY_KEYS.fareRules,
    queryFn: journeyService.getFareRules,
    staleTime: 15 * 60 * 1000, // 15 minutes - fare rules change less frequently
    gcTime: 60 * 60 * 1000, // 1 hour cache time
    retry: 3,
    retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 30000),
  });
}

export function useStationsByZone(zoneId: number) {
  return useQuery({
    queryKey: QUERY_KEYS.stationsByZone(zoneId),
    queryFn: () => journeyService.getStationsByZone(zoneId),
    enabled: !!zoneId && zoneId > 0,
    staleTime: 10 * 60 * 1000, // 10 minutes
    gcTime: 30 * 60 * 1000, // 30 minutes cache time
    retry: 2,
  });
}

export function useHealthCheck() {
  return useQuery({
    queryKey: QUERY_KEYS.healthCheck,
    queryFn: journeyService.healthCheck,
    staleTime: 30 * 1000, // 30 seconds
    gcTime: 2 * 60 * 1000, // 2 minutes cache time
    retry: 1,
    refetchInterval: 5 * 60 * 1000, // Check every 5 minutes
  });
}

export function useCalculateFares() {
  const queryClient = useQueryClient();
  const { addNotification } = useUIStore();

  return useMutation({
    mutationFn: (data: FareCalculationRequest) =>
      journeyService.calculateFares(data),
    onSuccess: (data: FareCalculationResponse) => {
      // Cache the successful calculation
      queryClient.setQueryData(
        [...QUERY_KEYS.fareCalculations, data.journeys],
        data
      );
      
      addNotification({
        type: 'success',
        title: 'Fares Calculated',
        message: `Total daily fare: $${(data.total_fare / 100).toFixed(2)}`,
      });
    },
    onError: (error: Error) => {
      addNotification({
        type: 'error',
        title: 'Calculation Failed',
        message: error.message || 'Failed to calculate fares',
      });
    },
    retry: 2,
    retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 5000),
  });
}
