# Frontend

This Next.js app is part of the Job Application Agent. For complete local setup, API connection, and test instructions, see the repository [README](../README.md).

Run `npm ci` and `npm run dev` from this folder after starting the Django backend. Set `BACKEND_API_URL=http://127.0.0.1:8000/api` in `frontend/.env.local`; restart Next.js after changing it.

The public Django API is also available through the Next.js rewrite at `/django-api/:path*` (for example, `/django-api/health/`). Authenticated app requests should use the `/api/backend/:path*` proxy, which forwards JWTs from HTTP-only cookies and refreshes access tokens.
