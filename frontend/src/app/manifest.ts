import type { MetadataRoute } from 'next';

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: 'GeoLens — Geopolitical-to-Company Impact Engine',
    short_name: 'GeoLens',
    description:
      'AI market intelligence platform that maps global events to company exposures with verified sources, FinBERT sentiment, and cited reports.',
    start_url: '/dashboard',
    display: 'standalone',
    background_color: '#070C18',
    theme_color: '#6366F1',
    icons: [
      {
        src: '/icon.svg',
        sizes: 'any',
        type: 'image/svg+xml',
      },
    ],
  };
}
