import React from 'react';
import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import '@/styles/globals.css';
import { Sidebar } from '@/components/layout/Sidebar';
import { Topbar } from '@/components/layout/Topbar';
import { QueryProvider } from '@/lib/queryClient';
import { DisclaimerBanner } from '@/components/shared/DisclaimerBanner';

const inter = Inter({ subsets: ['latin'], variable: '--font-inter' });

export const metadata: Metadata = {
  title: 'GeoLens — Geopolitical-to-Company Impact Engine',
  description: 'AI Market Intelligence Platform analyzing world events and company fundamentals.',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark h-full">
      <body className={`${inter.variable} font-sans bg-[#070C18] text-slate-100 h-full flex flex-col antialiased selection:bg-indigo-500/30 selection:text-indigo-200`}>
        <QueryProvider>
          <div className="flex h-screen overflow-hidden">
            <Sidebar />
            <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
              <Topbar />
              <main className="flex-1 flex flex-col min-h-0 overflow-y-auto">
                {children}
              </main>
              <DisclaimerBanner />
            </div>
          </div>
        </QueryProvider>
      </body>
    </html>
  );
}
