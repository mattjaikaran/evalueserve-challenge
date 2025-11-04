'use client';

import { ErrorBoundary } from '@/components/error-boundary';
import { FareResults } from '@/components/fare-results';
import { FareSummary } from '@/components/fare-summary';
import { JourneyForm } from '@/components/forms/journey-form';
import { JourneyHistory } from '@/components/journey-history';
import { Separator } from '@/components/ui/separator';
import { useDataFetching } from '@/hooks/use-data-fetching';
import { APP_CONFIG } from '@/utils/constants';

export default function Home() {
  const { isLoading, hasError, errorMessage, refetch } = useDataFetching();

  return (
    <ErrorBoundary>
      <div className="container mx-auto px-4 py-8">
        <div className="max-w-7xl mx-auto">
          <header className="text-center mb-8">
            <h1 className="text-3xl font-bold text-gray-900 mb-2">
              Metro Fare Calculator
            </h1>
            <p className="text-lg text-gray-600">{APP_CONFIG.description}</p>
            {hasError && (
              <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-lg">
                <p className="text-red-600 text-sm">
                  {errorMessage ||
                    'Failed to load initial data. Some features may not work properly.'}
                </p>
                <button
                  onClick={refetch}
                  className="mt-2 text-sm text-red-700 underline hover:text-red-800"
                >
                  Try again
                </button>
              </div>
            )}
          </header>

          {/* Main Content Grid */}
          <div className="grid gap-6 lg:gap-8 lg:grid-cols-2 xl:grid-cols-3">
            {/* Journey Form - Takes full width on mobile, left column on desktop */}
            <div className="lg:col-span-1 space-y-6">
              <JourneyForm />
            </div>

            {/* Results and Summary */}
            <div className="lg:col-span-1 xl:col-span-2 space-y-6">
              <div className="grid gap-6 md:grid-cols-1 xl:grid-cols-2">
                <FareResults />
                <FareSummary />
              </div>
            </div>
          </div>

          <Separator className="my-8" />

          {/* Journey History */}
          <div className="mt-8">
            <JourneyHistory />
          </div>
        </div>
      </div>
    </ErrorBoundary>
  );
}
