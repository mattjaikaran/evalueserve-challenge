import { useQuery } from '@tanstack/react-query';
import { journeyService } from '@/services/journey-service';
import { QUERY_KEYS } from './use-journey-queries';

/**
 * Hook for checking API health status
 * This is now imported from use-journey-queries to avoid duplication
 */
export function useHealthCheck() {
  return useQuery({
    queryKey: QUERY_KEYS.healthCheck,
    queryFn: journeyService.healthCheck,
    refetchInterval: 5 * 60 * 1000, // Check every 5 minutes
    retry: 1,
    retryDelay: 1000,
    staleTime: 30 * 1000, // 30 seconds
    gcTime: 2 * 60 * 1000, // 2 minutes
  });
}

/**
 * Hook for getting connection status
 */
export function useConnectionStatus() {
  const healthQuery = useHealthCheck();

  return {
    isOnline: !healthQuery.isError,
    isChecking: healthQuery.isLoading,
    lastCheck: healthQuery.dataUpdatedAt,
    error: healthQuery.error,
    refetch: healthQuery.refetch,
  };
}
