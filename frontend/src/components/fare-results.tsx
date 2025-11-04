'use client';

import { LoadingSpinner } from '@/components/loading-spinner';
import { Badge } from '@/components/ui/badge';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table';
import { useJourneyStore } from '@/store';
import { formatCurrency } from '@/utils/format';
import { memo } from 'react';

function FareResultsComponent() {
  const { fareResults, isLoading, error } = useJourneyStore();

  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Fare Calculation</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div className="space-y-2">
              <Skeleton className="h-4 w-full" />
              <Skeleton className="h-4 w-full" />
              <Skeleton className="h-4 w-3/4" />
            </div>
            <div className="flex items-center justify-center py-4">
              <LoadingSpinner />
              <span className="ml-2 text-gray-600">Calculating fares...</span>
            </div>
          </div>
        </CardContent>
      </Card>
    );
  }

  if (error) {
    return (
      <Card className="border-red-200">
        <CardHeader>
          <CardTitle className="text-red-600">Fare Calculation Error</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8">
            <div className="text-red-500 mb-2 font-medium">
              Calculation Failed
            </div>
            <p className="text-gray-600 mb-4">{error}</p>
            <Badge variant="destructive" className="text-xs">
              Please try again or check your journey details
            </Badge>
          </div>
        </CardContent>
      </Card>
    );
  }

  if (!fareResults) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Fare Calculation</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8">
            <p className="text-gray-600">
              Add journeys and click "Calculate Fares" to see results
            </p>
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center justify-between">
          <span>Fare Calculation Results</span>
          <Badge variant="secondary" className="text-xs">
            {fareResults.journeys.length} journeys
          </Badge>
        </CardTitle>
        <p className="text-sm text-gray-600">
          Date: {new Date(fareResults.date).toLocaleDateString()}
        </p>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          <div className="rounded-lg border overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead className="min-w-[100px]">Journey</TableHead>
                  <TableHead className="min-w-[100px]">From Zone</TableHead>
                  <TableHead className="min-w-[100px]">To Zone</TableHead>
                  <TableHead className="text-right min-w-[80px]">
                    Fare
                  </TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {fareResults.journeys.map((journey, index) => (
                  <TableRow key={journey.id} className="hover:bg-gray-50">
                    <TableCell className="font-medium">
                      Journey {index + 1}
                    </TableCell>
                    <TableCell>
                      <Badge variant="outline">Zone {journey.from_zone}</Badge>
                    </TableCell>
                    <TableCell>
                      <Badge variant="outline">Zone {journey.to_zone}</Badge>
                    </TableCell>
                    <TableCell className="text-right font-medium">
                      {formatCurrency(journey.fare_amount)}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>

          <div className="border-t pt-4 bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg p-4 border border-blue-200">
            <div className="flex justify-between items-center text-lg font-semibold">
              <span className="text-gray-700">Total Daily Fare:</span>
              <span className="text-blue-600 text-2xl font-bold">
                {formatCurrency(fareResults.total_fare)}
              </span>
            </div>
            <div className="text-xs text-blue-600 mt-1 text-right">
              {fareResults.journeys.length} journey
              {fareResults.journeys.length !== 1 ? 's' : ''}
            </div>
          </div>

          <div className="text-sm text-gray-600 space-y-1 bg-gray-50 p-3 rounded-lg">
            <p>• Fares are calculated based on zone-to-zone pricing</p>
            <p>• Maximum 20 journeys per day</p>
            <p>• All amounts are displayed in dollars</p>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

export const FareResults = memo(FareResultsComponent);
