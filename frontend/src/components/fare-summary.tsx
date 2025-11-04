'use client';

import { Badge } from '@/components/ui/badge';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Separator } from '@/components/ui/separator';
import { Skeleton } from '@/components/ui/skeleton';
import { useJourneyStore } from '@/store';
import { FARE_RULES } from '@/utils/constants';
import { formatCurrency } from '@/utils/format';
import { BarChart3, Clock, MapPin, TrendingUp } from 'lucide-react';
import { memo, useMemo } from 'react';

function FareSummaryComponent() {
  const { fareResults, isLoading } = useJourneyStore();

  // Memoize expensive calculations
  const statistics = useMemo(() => {
    if (
      !fareResults ||
      !fareResults.journeys ||
      fareResults.journeys.length === 0
    )
      return null;

    const totalJourneys = fareResults.journeys.length;
    const totalFare = fareResults.total_fare || 0;
    const averageFare = totalJourneys > 0 ? totalFare / totalJourneys : 0;
    const uniqueRoutes = new Set(
      fareResults.journeys.map((j) => `${j.from_zone}-${j.to_zone}`)
    ).size;

    // Find most expensive and cheapest journeys
    const validJourneys = fareResults.journeys.filter(
      (j) => j.fare_amount != null && !isNaN(j.fare_amount)
    );
    if (validJourneys.length === 0) return null;

    const sortedJourneys = [...validJourneys].sort((a, b) => b.fare_amount - a.fare_amount);
    const mostExpensive = sortedJourneys[0];
    const cheapest = sortedJourneys[sortedJourneys.length - 1];

    // Route frequency analysis
    const routeFrequency = validJourneys.reduce(
      (acc, journey) => {
        const route = `${journey.from_zone}-${journey.to_zone}`;
        acc[route] = (acc[route] || 0) + 1;
        return acc;
      },
      {} as Record<string, number>
    );

    const mostFrequentRoute =
      Object.entries(routeFrequency).length > 0
        ? Object.entries(routeFrequency).sort(([, a], [, b]) => b - a)[0]
        : null;

    return {
      totalJourneys,
      averageFare,
      uniqueRoutes,
      mostExpensive,
      cheapest,
      routeFrequency,
      mostFrequentRoute,
    };
  }, [fareResults]);

  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <BarChart3 className="h-5 w-5" />
            <span>Fare Summary</span>
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <Skeleton className="h-20 w-full" />
            <Skeleton className="h-20 w-full" />
          </div>
          <Skeleton className="h-32 w-full" />
        </CardContent>
      </Card>
    );
  }

  if (!fareResults || !statistics) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <BarChart3 className="h-5 w-5" />
            <span>Fare Summary</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8">
            <BarChart3 className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-600">
              Calculate fares to see detailed summary
            </p>
          </div>
        </CardContent>
      </Card>
    );
  }

  const {
    totalJourneys,
    averageFare,
    uniqueRoutes,
    mostExpensive,
    cheapest,
    routeFrequency,
    mostFrequentRoute,
  } = statistics;

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center space-x-2">
          <BarChart3 className="h-5 w-5" />
          <span>Fare Summary</span>
        </CardTitle>
        <p className="text-sm text-gray-600">
          Analysis for {new Date(fareResults.date).toLocaleDateString()}
        </p>
      </CardHeader>
      <CardContent className="space-y-6">
        {/* Key Metrics */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="text-center p-4 bg-blue-50 rounded-lg">
            <div className="text-xl sm:text-2xl font-bold text-blue-600">
              {formatCurrency(fareResults.total_fare)}
            </div>
            <div className="text-sm text-blue-600 font-medium">Total Fare</div>
          </div>
          <div className="text-center p-4 bg-green-50 rounded-lg">
            <div className="text-xl sm:text-2xl font-bold text-green-600">
              {formatCurrency(averageFare)}
            </div>
            <div className="text-sm text-green-600 font-medium">
              Average Fare
            </div>
          </div>
        </div>

        <Separator />

        {/* Journey Statistics */}
        <div className="space-y-3">
          <h4 className="font-medium flex items-center space-x-2">
            <TrendingUp className="h-4 w-4" />
            <span>Journey Statistics</span>
          </h4>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-sm">
            <div className="flex justify-between">
              <span className="text-gray-600">Total Journeys:</span>
              <Badge variant="outline">{totalJourneys}</Badge>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Unique Routes:</span>
              <Badge variant="outline">{uniqueRoutes}</Badge>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Most Expensive:</span>
              <span className="font-medium">
                {formatCurrency(mostExpensive.fare_amount)}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Least Expensive:</span>
              <span className="font-medium">
                {formatCurrency(cheapest.fare_amount)}
              </span>
            </div>
          </div>
        </div>

        <Separator />

        {/* Route Analysis */}
        <div className="space-y-3">
          <h4 className="font-medium flex items-center space-x-2">
            <MapPin className="h-4 w-4" />
            <span>Route Analysis</span>
          </h4>

          {mostFrequentRoute && (
            <div className="p-3 bg-gray-50 rounded-lg">
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">
                  Most Frequent Route:
                </span>
                <div className="flex items-center space-x-2">
                  <Badge variant="outline">
                    Zone {mostFrequentRoute[0].split('-')[0]} → Zone{' '}
                    {mostFrequentRoute[0].split('-')[1]}
                  </Badge>
                  <Badge variant="secondary">{mostFrequentRoute[1]}x</Badge>
                </div>
              </div>
            </div>
          )}

          <div className="space-y-2">
            <span className="text-sm font-medium">Route Breakdown:</span>
            {Object.entries(routeFrequency).map(([route, count]) => {
              const [fromZone, toZone] = route.split('-');
              const fareKey =
                `${fromZone}-${toZone}` as keyof typeof FARE_RULES;
              const unitFare = FARE_RULES[fareKey] || 0;

              return (
                <div
                  key={route}
                  className="flex items-center justify-between text-sm"
                >
                  <div className="flex items-center space-x-2">
                    <span>
                      Zone {fromZone} → Zone {toZone}
                    </span>
                    <Badge variant="outline" className="text-xs">
                      {count}x
                    </Badge>
                  </div>
                  <span className="font-medium">
                    {formatCurrency(unitFare * count)}
                  </span>
                </div>
              );
            })}
          </div>
        </div>

        <Separator />

        {/* Tips */}
        <div className="space-y-2">
          <h4 className="font-medium flex items-center space-x-2">
            <Clock className="h-4 w-4" />
            <span>Tips</span>
          </h4>
          <div className="text-sm text-gray-600 space-y-1">
            <p>
              • Zone 3-3 journeys are the most economical at{' '}
              {formatCurrency(30)}
            </p>
            <p>
              • Zone 1-3 journeys are the most expensive at {formatCurrency(65)}
            </p>
            <p>
              • Consider grouping journeys within the same zone to save costs
            </p>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

export const FareSummary = memo(FareSummaryComponent);
