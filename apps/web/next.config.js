const DEV_VERCEL_PROJECT_URL = 'kamilya-lms-dev.vercel.app';
const DEV_API_URL = 'https://kamilya-lms-api.onrender.com/api';
const { buildSecurityHeaders } = require('./security-headers');

const isLegacyDevCabinet = process.env.VERCEL_PROJECT_PRODUCTION_URL === DEV_VERCEL_PROJECT_URL;
const isVpsDevCabinet = process.env.KAMILYA_WEB_TARGET === 'vps-dev';
const configuredApiUrl = process.env.NEXT_PUBLIC_API_URL;
const vpsDevApiUrls = ['https://dev.kml.kz/api', 'http://127.0.0.1:13159/api'];
if (isVpsDevCabinet && (isLegacyDevCabinet || !vpsDevApiUrls.includes(configuredApiUrl))) {
  throw new Error('VPS DEV requires a configured DEV API origin');
}
const apiUrl = isLegacyDevCabinet ? DEV_API_URL : configuredApiUrl;

/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  typescript: {
    ignoreBuildErrors: false,
  },
  eslint: {
    ignoreDuringBuilds: false,
  },
  // The isolated dev Vercel project must never call the production API,
  // even if its dashboard environment variable drifts to api.kml.kz.
  env: {
    NEXT_PUBLIC_API_URL: apiUrl,
    NEXT_PUBLIC_VPS_DEV: isVpsDevCabinet ? 'true' : 'false',
  },
  async headers() {
    return [
      {
        source: '/:path*',
        headers: buildSecurityHeaders({ apiUrl }),
      },
        {
          source: '/login/corporate',
          headers: [{ key: 'Referrer-Policy', value: 'no-referrer' }],
        },
      ...(isVpsDevCabinet || isLegacyDevCabinet ? [
        ...['/courses/quiz/:quizId', '/m/:ticket'].map((source) => ({
          source,
          headers: buildSecurityHeaders({ apiUrl, proctoringMedia: true, allowCamera: true }),
        })),
        {
          source: '/proctoring/review',
          headers: buildSecurityHeaders({ apiUrl, proctoringMedia: true }),
        },
        {
          source: '/m/:ticket',
          headers: [{ key: 'Referrer-Policy', value: 'no-referrer' }],
        },
      ] : []),
    ];
  },
  // API calls now go cross-origin directly to the FastAPI backend.
// Earlier we had a `rewrites()` block that proxied /api/v1/* through
// Next.js — same-origin meant no CORS preflight, but Vercel's edge
// strips Set-Cookie on proxied responses, which broke the httpOnly
// refresh-cookie round-trip (every page reload kicked the user back
// to /login).
//
// Going cross-origin instead: CORS is already configured in
// apps/api/app/main.py (ALLOWED_ORIGINS includes https://app.kml.kz),
// and the browser stores the httpOnly refresh cookie normally.
//
// axios uses NEXT_PUBLIC_API_URL directly (lib/api.ts).
// lib/auth.ts uses NEXT_PUBLIC_API_URL + '/api/v1/auth/...' for
// the in-memory refresh round-trip outside the axios instance.
};

module.exports = nextConfig;
