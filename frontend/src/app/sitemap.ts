import type { MetadataRoute } from 'next';

const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL ?? 'https://geolens-liart.vercel.app';

const STATIC_ROUTES = [
  '/dashboard',
  '/events',
  '/chat',
  '/reports',
  '/studio',
];

const FEATURED_TICKERS = ['NVDA', 'AAPL', 'MSFT', 'XOM', 'TSLA', 'JPM', 'AMD', 'CVX', 'BA', 'AVGO'];

export default function sitemap(): MetadataRoute.Sitemap {
  const now = new Date();

  const mainPages: MetadataRoute.Sitemap = STATIC_ROUTES.map((route) => ({
    url: `${SITE_URL}${route}`,
    lastModified: now,
    changeFrequency: route === '/dashboard' || route === '/events' ? 'daily' : 'weekly',
    priority: route === '/dashboard' ? 1.0 : 0.8,
  }));

  const companyPages: MetadataRoute.Sitemap = FEATURED_TICKERS.map((ticker) => ({
    url: `${SITE_URL}/company/${ticker}`,
    lastModified: now,
    changeFrequency: 'daily',
    priority: 0.7,
  }));

  return [...mainPages, ...companyPages];
}
