'use client';

import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Form, FormField, FormItem, FormMessage } from '@/components/ui/form';
import { useCalculateFares } from '@/hooks/use-journey-queries';
import { JourneyFormData, journeyFormSchema } from '@/lib/validations/journey';
import { useJourneyStore } from '@/store';
import { zodResolver } from '@hookform/resolvers/zod';
import { Plus, Trash2 } from 'lucide-react';
import { useCallback, useRef } from 'react';
import { useFieldArray, useForm } from 'react-hook-form';
import { SingleJourneyForm } from './single-journey-form';

export function JourneyForm() {
  const calculateFares = useCalculateFares();
  const { setJourneys, setFareResults } = useJourneyStore();

  // Use a ref to generate stable IDs that don't change between server and client renders
  const nextIdRef = useRef(2); // Start from 2 since we have id '1' by default

  const form = useForm<JourneyFormData>({
    resolver: zodResolver(journeyFormSchema),
    defaultValues: {
      journeys: [{ id: '1', from_zone: 1, to_zone: 1 }],
    },
  });

  // Use react-hook-form's useFieldArray for better form state management
  const { fields, append, remove, replace } = useFieldArray({
    control: form.control,
    name: 'journeys',
  });

  const addJourney = useCallback(() => {
    if (fields.length < 20) {
      append({
        id: nextIdRef.current.toString(),
        from_zone: 1,
        to_zone: 1,
      });
      nextIdRef.current += 1;
    }
  }, [fields.length, append]);

  const removeJourney = useCallback(
    (index: number) => {
      if (fields.length > 1) {
        remove(index);
      }
    },
    [fields.length, remove]
  );


  const clearAllJourneys = useCallback(() => {
    // Replace all journeys with a single fresh journey
    nextIdRef.current += 1;
    replace([{ id: nextIdRef.current.toString(), from_zone: 1, to_zone: 1 }]);
  }, [replace]);

  const onSubmit = async (data: JourneyFormData) => {
    try {
      // Validate that we have at least one journey
      if (!data.journeys || data.journeys.length === 0) {
        throw new Error('Please add at least one journey');
      }

      const result = await calculateFares.mutateAsync({
        journeys: data.journeys,
      });

      // Validate the result
      if (!result || !result.journeys) {
        throw new Error('Invalid response from server');
      }

      // Update store with results
      setJourneys(data.journeys);
      setFareResults(result);
    } catch (error) {
      // Error handling is now done in the React Query hook
      console.error('Failed to calculate fares:', error);
    }
  };

  return (
    <Card>
      <CardHeader className="space-y-1">
        <CardTitle>Journey Details</CardTitle>
        <p className="text-sm text-gray-600">
          Add up to 20 journeys for your daily commute
        </p>
      </CardHeader>
      <CardContent>
        <Form {...form}>
          <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-6">
            <div className="space-y-3">
              {fields.map((field, index) => (
                <FormField
                  key={field.id}
                  control={form.control}
                  name={`journeys.${index}`}
                  render={({ field: formField }) => (
                    <FormItem>
                      <SingleJourneyForm
                        journey={formField.value}
                        onUpdate={(from_zone, to_zone) => {
                          const updatedJourney = {
                            ...formField.value,
                            from_zone: from_zone !== undefined ? from_zone : formField.value.from_zone,
                            to_zone: to_zone !== undefined ? to_zone : formField.value.to_zone,
                          };
                          formField.onChange(updatedJourney);
                        }}
                        onRemove={() => removeJourney(index)}
                        canRemove={fields.length > 1}
                        index={index}
                      />
                      <FormMessage />
                    </FormItem>
                  )}
                />
              ))}
            </div>

            <div className="space-y-4 pt-2">
              <div className="flex gap-2 flex-wrap">
                <Button
                  type="button"
                  variant="outline"
                  onClick={addJourney}
                  disabled={fields.length >= 20}
                  className="gap-2"
                >
                  <Plus className="h-4 w-4" />
                  Add Journey ({fields.length}/20)
                </Button>

                {fields.length > 1 && (
                  <Button
                    type="button"
                    variant="outline"
                    onClick={clearAllJourneys}
                    className="text-red-600 hover:text-red-700 hover:bg-red-50 gap-2"
                  >
                    <Trash2 className="h-4 w-4" />
                    Clear All
                  </Button>
                )}
              </div>

              <Button
                type="submit"
                disabled={calculateFares.isPending || fields.length === 0}
                className="w-full"
              >
                {calculateFares.isPending ? (
                  <>
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                    Calculating...
                  </>
                ) : (
                  'Calculate Fares'
                )}
              </Button>

              {calculateFares.error && (
                <div className="text-sm text-red-600 bg-red-50 p-3 rounded-lg border border-red-200">
                  <strong>Error:</strong>{' '}
                  {calculateFares.error.message ||
                    'Failed to calculate fares. Please try again.'}
                </div>
              )}
            </div>
          </form>
        </Form>
      </CardContent>
    </Card>
  );
}
