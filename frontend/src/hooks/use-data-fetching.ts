import { useZones, useStations, useFareRules } from './use-journey-queries';

/**
 * Hook to fetch initial data using React Query
 * Simplified to rely on React Query's built-in state management
 */
export function useDataFetching() {
  const zonesQuery = useZones();
  const stationsQuery = useStations();
  const fareRulesQuery = useFareRules();

  const isLoading = zonesQuery.isLoading || stationsQuery.isLoading || fareRulesQuery.isLoading;
  const hasError = zonesQuery.error || stationsQuery.error || fareRulesQuery.error;
  
  const errorMessage = hasError ? (
    zonesQuery.error?.message || 
    stationsQuery.error?.message || 
    fareRulesQuery.error?.message || 
    'Failed to fetch data'
  ) : null;

  return {
    isLoading,
    hasError: !!hasError,
    errorMessage,
    data: {
      zones: zonesQuery.data || [],
      stations: stationsQuery.data || [],
      fareRules: fareRulesQuery.data || [],
    },
    refetch: () => {
      zonesQuery.refetch();
      stationsQuery.refetch();
      fareRulesQuery.refetch();
    },
  };
}
