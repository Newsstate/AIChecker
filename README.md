# ContentGuard AI (MVP)

## What it does
- Paste up to 50 URLs
- Serverless scan extracts content and scores quality/risk
- Shows issues + suggestions
- Exports CSV

## Deploy on Vercel
1. Create a new Vercel project from this folder
2. Ensure Python Serverless Functions are enabled (@vercel/python)
3. Deploy

## Local run (optional)
- Serve `public/index.html` using any static server
- Use Vercel CLI for serverless functions

## Endpoints
- POST /api/scan
  - body: {"urls":["https://...","https://..."]}
- POST /api/export_csv
  - body: {"results":[...]}
- GET /api/health
