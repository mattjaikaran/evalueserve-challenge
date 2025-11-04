import { ConnectionStatus } from '@/components/connection-status';
import { Notifications } from '@/components/notifications';
import { Providers } from '@/components/providers';
import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import './globals.css';

const inter = Inter({ subsets: ['latin'] });

export const metadata: Metadata = {
  title: 'PearlCard Fare Calculator',
  description: 'Calculate metro fares for PearlCard journeys',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className={inter.className}>
        <Providers>
          <div className="min-h-screen bg-gray-50">
            <header className="bg-white border-b border-gray-200 px-4 py-2">
              <div className="max-w-7xl mx-auto flex justify-between items-center">
                <h1 className="text-lg font-semibold text-gray-900">
                  PearlCard
                </h1>
                <ConnectionStatus />
              </div>
            </header>
            <main className="pb-8">{children}</main>
          </div>
          <Notifications />
        </Providers>
      </body>
    </html>
  );
}
