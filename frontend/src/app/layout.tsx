import React from 'react';
import type { Metadata, Viewport } from 'next';
import { Inter } from 'next/font/google';
import '@/styles/globals.css';
import { Sidebar } from '@/components/layout/Sidebar';
import { Topbar } from '@/components/layout/Topbar';
import { QueryProvider } from '@/lib/queryClient';
import { DisclaimerBanner } from '@/components/shared/DisclaimerBanner';

const inter = Inter({ subsets: ['latin'], variable: '--font-inter' });
const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL ?? 'https://geolens-liart.vercel.app';

export const viewport: Viewport = {
  themeColor: '#070C18',
  width: 'device-width',
  initialScale: 1,
};

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: {
    default: 'GeoLens — Geopolitical-to-Company Impact Engine',
    template: '%s | GeoLens',
  },
  description:
    'Track global news and geopolitical events, map which companies are exposed, and generate cited research reports with FinBERT sentiment and deterministic ratios.',
  keywords: [
    'GeoLens',
    'geopolitical risk',
    'market intelligence',
    'stock exposure analysis',
    'SEC EDGAR filings',
    'FinBERT sentiment',
    'AI research reports',
    'supply chain risk',
  ],
  authors: [{ name: 'GeoLens' }],
  creator: 'GeoLens',
  alternates: {
    canonical: '/dashboard',
  },
  openGraph: {
    type: 'website',
    locale: 'en_US',
    url: SITE_URL,
    siteName: 'GeoLens',
    title: 'GeoLens — Geopolitical-to-Company Impact Engine',
    description:
      'See which world events touch your watchlist companies — with verified citations, FinBERT sentiment, and exportable PDF reports.',
  },
  twitter: {
    card: 'summary_large_image',
    title: 'GeoLens — Geopolitical-to-Company Impact Engine',
    description:
      'AI market intelligence mapping global events to company exposures with verified sources.',
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      'max-snippet': -1,
      'max-image-preview': 'large',
    },
  },
};

const jsonLd = {
  '@context': 'https://schema.org',
  '@type': 'WebApplication',
  name: 'GeoLens',
  url: SITE_URL,
  applicationCategory: 'FinanceApplication',
  operatingSystem: 'Web',
  description:
    'AI market intelligence platform that maps global geopolitical events to company exposures with verified citations and FinBERT sentiment.',
  offers: {
    '@type': 'Offer',
    price: '0',
    priceCurrency: 'USD',
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark h-full">
      <body className={`${inter.variable} font-sans bg-[#070C18] text-slate-100 h-full flex flex-col antialiased selection:bg-indigo-500/30 selection:text-indigo-200`}>
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
        />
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
