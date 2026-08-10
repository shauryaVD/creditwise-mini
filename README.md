# CreditWise Mini

CreditWise Mini is a full-stack web MVP branded as **CreditPath**: a Canadian credit card recommendation and spending insights platform. It helps demo users create a profile, track spending, understand credit card readiness, compare card fit, estimate annual value, and jump to official issuer application pages without collecting a SIN.

## Why This Project Was Built

This project is designed as a focused portfolio build for banking and card-product engineering roles. It highlights front-end product quality, API design, demo auth, a clean local database layer, testing, and customer-facing credit card recommendation logic without turning into a generic finance dashboard.

## Tech Stack

- Frontend: React, TypeScript, Vite, Tailwind CSS, Recharts, Papa Parse
- Backend: Node.js, Express, TypeScript
- Database: SQLite for the local MVP
- Testing: Jest and Supertest
- Structure: npm workspaces monorepo with `client/` and `server/`

## Features

- Login and signup with demo local auth
- Profile form for income, student status, balance behavior, credit range, and card goal
- Rules-based credit card recommendation engine with explanations
- Credit Karma-style card marketplace with ranked Canadian card matches, card visuals, estimated annual value, annual fees, purchase-rate labels, and official issuer apply links
- Manual transaction entry
- CSV upload with `date`, `merchant`, `category`, `amount`
- Spending by category chart
- Monthly spending trend chart
- Credit readiness tips
- Admin dashboard with demo user, transaction, recommendation, and category metrics
- Synthetic process-intelligence case study for the application journey after card selection, including DMAIC docs, Python/SQL analysis, and Tableau-ready artifacts

## How To Run Locally

```bash
npm install
npm run seed
npm run dev
```

Client: `http://localhost:5173`

Server: `http://localhost:4000`

Seeded demo login:

```text
demo@creditpath.local
password123
```

Shareable walkthrough sign-in link that clears any existing demo session: `https://creditpath.onrender.com/login?reset=1`

## API Routes

- `POST /api/auth/signup`
- `POST /api/auth/login`
- `GET /api/profile`
- `PUT /api/profile`
- `GET /api/transactions`
- `POST /api/transactions`
- `POST /api/transactions/bulk`
- `GET /api/recommendations`
- `GET /api/admin/metrics`

All routes except auth require the demo bearer token returned by signup/login.

## Testing

```bash
npm test
```

Coverage currently includes:

- Unit tests for recommendation rules
- API tests for auth, profile, transactions, and recommendations

## Deploy on Render

The included `render.yaml` deploys the client and API as one free Render web service. The service rebuilds and seeds the demo account on startup, so local SQLite data is intentionally reset whenever Render restarts or spins down. It is suitable for this portfolio demo, not for persistent user data.

```bash
npm ci
npm run build
npm start
```

After the service is live, use the seeded demo account shown above. The health check is available at `/api/health`.

## Future AWS Deployment Plan

The MVP is local-only by design. A later AWS deployment can use:

- Frontend hosted on S3 + CloudFront, or Vercel/Netlify for fastest portfolio deploy
- Backend deployed to AWS Lambda behind API Gateway, or EC2 for a simpler Node process deployment
- S3 for CSV uploads if file persistence is needed beyond parsed transaction rows
- CloudWatch for backend logs and operational alarms
- PostgreSQL on RDS after replacing the SQLite repository adapter
- IAM least-privilege roles for API, storage, and logging access

## Resume Bullets

- Built CreditPath, a full-stack credit card recommendation and spending insights web app using React, TypeScript, Node.js, Express, and SQLite.
- Developed REST APIs for demo auth, user profiles, transactions, recommendations, and admin metrics using a clean service and repository structure.
- Implemented a transparent rules-based recommendation engine that maps income, student status, balance behavior, card goals, and spending categories to card types with user-facing explanations.
- Added a no-SIN card marketplace with ranked Canadian card products, estimated annual rewards/savings, branded card visuals, and official issuer application links.
- Added CSV transaction upload, spending category analysis, monthly trend charts, unusual spending alerts, and credit readiness tips.
- Wrote Jest and Supertest coverage for recommendation logic and core API flows including auth, profile, transactions, and recommendations.
- Built a synthetic Lean Six Sigma process-intelligence case study with Python, SQL, Tableau-ready CSVs, and controls documentation for simulated CreditPath application operations.
