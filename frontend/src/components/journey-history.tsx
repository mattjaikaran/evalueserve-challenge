'use client';

import { Badge } from '@/components/ui/badge';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table';
import { useJourneyStore } from '@/store';
import { ZONE_COLORS } from '@/utils/constants';
import { formatCurrency } from '@/utils/format';
import { memo } from 'react';

function JourneyHistoryComponent() {
  const { fareResults } = useJourneyStore();

  const getZoneBadgeColor = (zone: number) => {
    return (
      ZONE_COLORS[zone as keyof typeof ZONE_COLORS] ||
      'bg-gray-100 text-gray-800 border-gray-200'
    );
  };

  if (
    !fareResults ||
    !fareResults.journeys ||
    fareResults.journeys.length === 0
  ) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Current Journey</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8">
            <p className="text-gray-600 mb-2">No journeys calculated yet</p>
            <p className="text-sm text-gray-500">
              Add journeys and calculate fares to see them here
            </p>
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Current Journey Details</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          <div className="flex items-center justify-between mb-4">
            <div className="text-sm text-gray-600">
              {fareResults.journeys.length} journey
              {fareResults.journeys.length !== 1 ? 's' : ''}
            </div>
            <div className="text-lg font-semibold text-blue-600">
              Total: {formatCurrency(fareResults.total_fare)}
            </div>
          </div>

          <div className="overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Journey</TableHead>
                  <TableHead>Route</TableHead>
                  <TableHead className="text-right">Fare</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {fareResults.journeys.map((journey, index) => (
                  <TableRow key={journey.id || index}>
                    <TableCell className="font-medium">#{index + 1}</TableCell>
                    <TableCell>
                      <div className="flex items-center space-x-2">
                        <Badge
                          variant="outline"
                          className={getZoneBadgeColor(journey.from_zone)}
                        >
                          Zone {journey.from_zone}
                        </Badge>
                        <span>→</span>
                        <Badge
                          variant="outline"
                          className={getZoneBadgeColor(journey.to_zone)}
                        >
                          Zone {journey.to_zone}
                        </Badge>
                      </div>
                    </TableCell>
                    <TableCell className="text-right">
                      {formatCurrency(journey.fare_amount)}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

export const JourneyHistory = memo(JourneyHistoryComponent);
