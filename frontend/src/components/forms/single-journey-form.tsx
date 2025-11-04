'use client';

import { LoadingSpinner } from '@/components/loading-spinner';
import { Button } from '@/components/ui/button';
import { FormLabel, FormMessage } from '@/components/ui/form';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { useZones } from '@/hooks/use-journey-queries';
import { Journey } from '@/types/journey';
import { Trash2 } from 'lucide-react';

interface SingleJourneyFormProps {
  journey: Journey;
  onUpdate: (from_zone?: number, to_zone?: number) => void;
  onRemove: () => void;
  canRemove: boolean;
  index: number;
}

export function SingleJourneyForm({
  journey,
  onUpdate,
  onRemove,
  canRemove,
  index,
}: SingleJourneyFormProps) {
  const {
    data: zones,
    isLoading: zonesLoading,
    error: zonesError,
  } = useZones();

  const handleFromZoneChange = (value: string) => {
    const zoneId = parseInt(value);
    console.log('From zone changed:', zoneId, 'for journey:', journey.id);
    onUpdate(zoneId, undefined);
  };

  const handleToZoneChange = (value: string) => {
    const zoneId = parseInt(value);
    console.log('To zone changed:', zoneId, 'for journey:', journey.id);
    onUpdate(undefined, zoneId);
  };

  // Use React Query data or fallback to default zones
  const zoneOptions =
    zones && zones.length > 0
      ? zones.map((zone) => ({
          value: zone.number.toString(),
          label: `Zone ${zone.number}`,
        }))
      : [
          { value: '1', label: 'Zone 1' },
          { value: '2', label: 'Zone 2' },
          { value: '3', label: 'Zone 3' },
        ];

  if (zonesLoading) {
    return (
      <div className="flex items-center justify-center p-4 border rounded-lg bg-white">
        <LoadingSpinner size="sm" />
        <span className="ml-2 text-sm text-gray-500">Loading zones...</span>
      </div>
    );
  }

  if (zonesError) {
    return (
      <div className="flex items-center space-x-4 p-4 border rounded-lg border-red-200 bg-red-50">
        <div className="flex-shrink-0 w-8 text-sm font-medium text-gray-500">
          #{index + 1}
        </div>
        <div className="flex-1 text-sm text-red-600">
          Failed to load zones. Using default options.
        </div>
        <Button
          type="button"
          variant="outline"
          size="sm"
          onClick={onRemove}
          disabled={!canRemove}
          className="flex-shrink-0"
        >
          <Trash2 className="h-4 w-4" />
        </Button>
      </div>
    );
  }

  return (
    <div className="flex flex-col sm:flex-row items-start space-y-4 sm:space-y-0 sm:space-x-3 p-4 border rounded-lg bg-white hover:border-gray-300 transition-colors">
      <div className="flex-shrink-0 w-full sm:w-8 text-sm font-semibold text-gray-700 sm:pt-6">
        <span className="sm:hidden">Journey </span>#{index + 1}
      </div>

      <div className="flex-1 w-full grid grid-cols-1 sm:grid-cols-2 gap-4">
        {/* From Zone */}
        <div className="space-y-2">
          <FormLabel className="text-sm font-medium text-gray-700">
            From Zone
          </FormLabel>
          <Select
            value={journey.from_zone?.toString() || '1'}
            onValueChange={handleFromZoneChange}
          >
            <SelectTrigger className="w-full">
              <SelectValue placeholder="Select zone" />
            </SelectTrigger>
            <SelectContent>
              {zoneOptions.map((option) => (
                <SelectItem key={`from-${option.value}`} value={option.value}>
                  {option.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
          <FormMessage />
        </div>

        {/* To Zone */}
        <div className="space-y-2">
          <FormLabel className="text-sm font-medium text-gray-700">
            To Zone
          </FormLabel>
          <Select
            value={journey.to_zone?.toString() || '1'}
            onValueChange={handleToZoneChange}
          >
            <SelectTrigger className="w-full">
              <SelectValue placeholder="Select zone" />
            </SelectTrigger>
            <SelectContent>
              {zoneOptions.map((option) => (
                <SelectItem key={`to-${option.value}`} value={option.value}>
                  {option.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
          <FormMessage />
        </div>
      </div>

      <Button
        type="button"
        variant="outline"
        size="icon"
        onClick={onRemove}
        disabled={!canRemove}
        className="flex-shrink-0 hover:bg-red-50 hover:text-red-600 hover:border-red-200 sm:mt-8 self-start sm:self-auto"
        title={canRemove ? 'Remove journey' : 'Cannot remove the last journey'}
      >
        <Trash2 className="h-4 w-4" />
      </Button>
    </div>
  );
}
