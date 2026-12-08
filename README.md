# SwiftParcel — Courier Booking & Tracking System

**Course:** Advanced Web Development Frameworks (`ITUE301`) — SET A Open-Book Practical Examination  
**Institution:** CSPIT, CHARUSAT

---

## 1. Project Overview

SwiftParcel is a full-stack courier booking, hub management, and shipment tracking web application built with React (Vite), Express.js, and MongoDB (Mongoose). It enables customers to register, authenticate with JWT, book standard or express parcels from operational dispatch hubs, track shipment progress, and cancel booked orders, while allowing operations agents to toggle hub availability and advance parcel delivery statuses.

---

## 2. Problem Statement

Traditional courier workflows suffer from manual booking errors, inconsistent pricing calculations, lack of real-time parcel status visibility, unvalidated dispatch from non-operational hubs, and blocking server operations when sending customer notifications. SwiftParcel solves these challenges with role-based access control, server-enforced charge and transition rules, in-memory hub caching, lazy-loaded agent tooling, and non-blocking event-driven notification logging.

---

## 3. Objectives

- Build a modular React + Vite SPA with controlled forms, derived pricing, protected routing, and presentational components.
- Implement lazy loading (`React.lazy()` + `Suspense`) for the agent route to minimize initial client bundle size.
- Design a secure Express.js REST API with custom middleware (`requestLogger`, `authGuard`, `authorize`, `validateParcel`) and centralized error handling.
- Enforce Mongoose schemas, indexes, business rules, and database error mapping (`400`, `409`).
- Optimize hub reads with `node-cache` (`60s` TTL) and decouple SMS notifications using a custom Node.js `EventEmitter`.

---

## 4. Main Features

- **Customer Authentication:** Registration with `bcryptjs` password hashing (forced `customer` role) and 1-hour JWT login.
- **Parcel Booking:** Controlled booking form with live derived charge preview and independent server-side charge calculation.
- **My Parcels Dashboard:** Fetches customer shipments, supports client-side status filtering without extra API calls, and owner-only cancellation of `booked` parcels.
- **Agent Operations Panel:** Lazy-loaded route (`/agent`) for toggling hub operational status and advancing parcel status sequentially.
- **Caching & Async Events:** `node-cache` caching on `GET /api/v1/hubs` with automatic invalidation on `PATCH /api/v1/hubs/:id`, plus asynchronous `parcel-booked` notification handling.

---

## 5. User Roles

| Role | Capabilities |
|---|---|
| **Customer** (`customer`) | Register, login, view hubs, book parcels, view own parcels, cancel own `booked` parcels |
| **Agent** (`agent`) | Assigned directly in MongoDB; login, access `/agent`, update hub operational status, advance parcel status sequentially |

---

## 6. Technology Stack

- **Frontend:** React 18, Vite 6, React Router DOM 6, Axios
- **Backend:** Node.js, Express.js, JSON Web Token (`jsonwebtoken`), `bcryptjs`, `node-cache`, Node.js `events` (`EventEmitter`), `dotenv`, `cors`
- **Database:** MongoDB + Mongoose ODM

---

## 7. System Architecture

```text
React Frontend (Vite)
        |
        | Axios (VITE_API_URL + Bearer JWT)
        v
Express.js REST API (/api/v1)
        |
        |-- requestLogger
        |-- express.json()
        |-- authGuard (JWT verification)
        |-- authorize(...roles)
        |-- validateParcel
        |-- node-cache (hubs:all, 60s TTL)
        |-- parcelEvents (EventEmitter -> notificationListener)
        |-- 404 & globalErrorHandler
        v
MongoDB + Mongoose (Customer, Hub, Parcel)
```

---

## 8. Folder Structure

```text
External_Exam_AWDF/
├── backend/
│   ├── config/
│   │   └── db.js
│   ├── controllers/
│   │   ├── authController.js
│   │   ├── hubController.js
│   │   └── parcelController.js
│   ├── events/
│   │   └── parcelEvents.js
│   ├── listeners/
│   │   └── notificationListener.js
│   ├── middleware/
│   │   ├── authGuard.js
│   │   ├── authorize.js
│   │   ├── errorHandler.js
│   │   ├── requestLogger.js
│   │   └── validateParcel.js
│   ├── models/
│   │   ├── Customer.js
│   │   ├── Hub.js
│   │   └── Parcel.js
│   ├── routes/
│   │   ├── authRoutes.js
│   │   ├── hubRoutes.js
│   │   └── parcelRoutes.js
│   ├── seed/
│   │   └── seedHubs.js
│   ├── utils/
│   │   ├── AppError.js
│   │   └── cache.js
│   ├── .env.example
│   ├── package.json
│   └── server.js
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── NavBar.jsx
│   │   │   ├── ParcelCard.jsx
│   │   │   └── ProtectedRoute.jsx
│   │   ├── context/
│   │   │   └── AuthContext.jsx
│   │   ├── pages/
│   │   │   ├── AgentPanel.jsx
│   │   │   ├── BookParcelPage.jsx
│   │   │   ├── LoginPage.jsx
│   │   │   └── MyParcelsPage.jsx
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── .env.example
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── documentation/
├── screenshots/
├── .env.example
├── .gitignore
└── README.md
```

---

## 9. Database Collections and Relationships

All schemas enable `{ timestamps: true }` and map to exact MongoDB collection names:

1. **`Customer`**: `name` (required), `email` (required, unique, lowercase), `password` (required, `select: false`), `phone`, `role` (`customer | agent | admin`, default `customer`).
2. **`Hub`**: `name` (required), `city` (required), `pincode` (required, 6-digit regex `/^\d{6}$/`), `isOperational` (Boolean, default `true`).
3. **`Parcel`**: `trackingId` (required, unique), `customerId` (ref `Customer`), `originHubId` (ref `Hub`), `destinationCity` (required), `weightKg` (required, `0.1` to `30`), `serviceType` (`standard | express`), `charge` (min `0`), `status` (`booked | in-transit | out-for-delivery | delivered | cancelled`).
   - **Compound Index:** `{ customerId: 1, createdAt: -1 }` on `Parcel` optimizes newest-first queries for `/api/v1/parcels/my`.

---

## 10. API Endpoint Table

Base URL: `/api/v1`

| Method | Endpoint | Access | Description |
|---|---|---|---|
| `POST` | `/api/v1/auth/register` | Public | Register a new customer (role forced to `customer`) |
| `POST` | `/api/v1/auth/login` | Public | Authenticate user and issue 1-hour JWT |
| `GET` | `/api/v1/hubs` | Public | Fetch all hubs (`node-cache` with `X-Cache` header) |
| `PATCH` | `/api/v1/hubs/:id` | Agent | Update hub fields and invalidate `hubs:all` cache |
| `POST` | `/api/v1/parcels` | Customer | Book parcel, compute charge, emit `parcel-booked` |
| `GET` | `/api/v1/parcels/my` | Customer | Get logged-in customer's parcels with populated hub |
| `GET` | `/api/v1/parcels` | Agent | List all parcels for agent status operations |
| `PATCH` | `/api/v1/parcels/:id/cancel` | Owner only | Cancel own parcel if status is `booked` |
| `PATCH` | `/api/v1/parcels/:id/status` | Agent | Advance parcel status sequentially |

---

## 11. Authentication and Authorization

- **Authentication (`authGuard`):** Extracts `Authorization: Bearer <token>`, verifies JWT signature and 1-hour expiry (`JWT_SECRET`), and sets `req.user = { id, role }`. Missing, malformed, invalid, or expired tokens return HTTP `401`.
- **Authorization (`authorize(...roles)`):** Checks whether `req.user.role` matches the permitted route roles and returns HTTP `403` otherwise.
- **Frontend AuthContext:** Stores `{ customer, token, role, login(), logout() }` and enforces `ProtectedRoute` redirects (`/` when unauthenticated; `/my-parcels` when a non-agent accesses `/agent`).

---

## 12. Parcel Charge Calculation

```text
Base charge = 50 + (20 * weightKg)
If serviceType === "express":
    Charge = Base charge * 1.5
Final Charge = Math.round(Charge)
```

- The frontend derives the estimated charge during rendering for immediate preview.
- The backend independently recomputes the final charge and ignores any `charge` sent in the request body.

---

## 13. Parcel Status Workflow

Allowed forward progression:

```text
booked  --->  in-transit  --->  out-for-delivery  --->  delivered
```

- Only the immediate next index in `['booked', 'in-transit', 'out-for-delivery', 'delivered']` is permitted (`newIndex === currentIndex + 1`).
- Backward or skipped transitions return HTTP `400`.
- Cancellation (`cancelled`) is allowed only by the parcel owner while status is `booked`.

---

## 14. Installation Prerequisites

- Node.js (tested on `v24.21.0`) and npm (`11.19.0`)
- MongoDB Server & `mongosh` (running locally on `127.0.0.1:27017` or MongoDB Atlas)

---

## 15. MongoDB Configuration & Environment Variables

Copy `.env.example` in `backend/` and `frontend/` to `.env`:

**`backend/.env.example`**
```env
PORT=5050
MONGO_URI=mongodb://127.0.0.1:27017/swiftparcel
JWT_SECRET=your_jwt_secret_key_here
JWT_EXPIRES_IN=1h
CLIENT_URL=http://localhost:5175
```

**`frontend/.env.example`**
```env
VITE_API_URL=http://localhost:5050/api/v1
```

---

## 16. Setup, Seed, and Run Commands

### MongoDB Seed Instructions
```bash
cd backend
npm install
npm run seed
```
This seeds 4 hubs (Ahmedabad, Surat, Vadodara as operational, and Rajkot Maintenance Hub with `isOperational: false`).

### Backend Run Command
```bash
cd backend
npm start
# or: node server.js
```

### Frontend Setup & Run Commands
```bash
cd frontend
npm install
npm run dev
```
Production build:
```bash
cd frontend
npm run build
```

---

## 17. Test Credentials & Agent Setup

1. Register a customer via the UI or `POST /api/v1/auth/register` (no secrets hardcoded).
2. To create an agent account for testing `/agent` and agent-only endpoints, promote a registered user directly in MongoDB using `mongosh`:
```javascript
use swiftparcel
db.Customer.updateOne(
  { email: "agent@example.com" },
  { $set: { role: "agent" } }
)
```

---

## 18. Richardson Maturity Model

**Level Reached:** **Level 2 (HTTP Verbs & Status Codes over Resource URIs)**  
The SwiftParcel API structures domain resources under noun-based URIs (`/api/v1/hubs`, `/api/v1/parcels`, `/api/v1/parcels/:id/cancel`) paired with appropriate HTTP methods (`GET`, `POST`, `PATCH`) and semantic status codes (`200`, `201`, `400`, `401`, `403`, `404`, `409`). Because responses do not include HATEOAS hypermedia control links, the API satisfies Level 2 rather than Level 3.

---

## 19. Performance Evidence — Lazy Loading (`AgentPanel`)

Measured using `npm run build` (`vite build`) before and after applying `React.lazy(() => import('./pages/AgentPanel'))` with `<Suspense fallback={...}>`:

| Build State | Main JS Bundle | Main Gzip | Separate `AgentPanel` Chunk |
|---|---:|---:|---|
| Before Lazy Loading | `242.59 kB` (`index-B7ykFn9Z.js`) | `80.73 kB` | None (bundled in main chunk) |
| After Lazy Loading | `239.50 kB` (`index-Dd4HmCaA.js`) | `80.48 kB` | `4.56 kB` (`AgentPanel-DPe65NJu.js`, gzip `1.52 kB`) |

---

## 20. Performance Evidence — Hub Caching (`node-cache`)

Measured across 3 `MISS` requests (initial read + post-invalidation reads) and 3 `HIT` requests on `GET /api/v1/hubs`:

| Request | Reading 1 | Reading 2 | Reading 3 | Average |
|---|---:|---:|---:|---:|
| **MISS** (`X-Cache: MISS`) | `3.44 ms` | `2.34 ms` | `2.07 ms` | `2.62 ms` |
| **HIT** (`X-Cache: HIT`) | `0.92 ms` | `1.24 ms` | `0.71 ms` | `0.96 ms` |

**Interpretation:** Cache `HIT` responses averaged `0.96 ms` compared to `2.62 ms` for `MISS` responses (~63% faster) because `node-cache` serves the serialized hub list directly from memory without querying MongoDB.

---

## 21. EventEmitter & Asynchronous Notification Evidence

- `backend/events/parcelEvents.js` exports a singleton instance of `ParcelEventEmitter extends EventEmitter`.
- `backend/listeners/notificationListener.js` registers the `parcel-booked` listener once at server startup.
- Because `EventEmitter.emit()` executes listeners synchronously by default, the listener logs `[NOTIFY] start` and schedules a 2-second `setTimeout()` for the simulated SMS dispatch. This allows `POST /api/v1/parcels` to send HTTP `201` immediately without waiting for the 2-second notification to finish.
- Observed terminal output:

```text
[SERVER] [NOTIFY] start [2026-12-08T09:01:49.713Z] Tracking: SP17967205097102254 | Destination: Mumbai | Email: customera_1796720508631@example.com
[SERVER] [POST] /api/v1/parcels 201 4.74 ms
...
[SERVER] [NOTIFY] done [2026-12-08T09:01:51.714Z] SMS notification sent for SP17967205097102254 to customera_1796720508631@example.com
```

---

## 22. Three-Instance Scaling Analysis

When SwiftParcel runs three backend instances behind a load balancer, each Node.js process maintains its own isolated in-memory `node-cache` and `EventEmitter` instance. As a result, invalidating `hubs:all` on one instance leaves stale cache data on the other two instances, and a `parcel-booked` event emitted on one instance is never received by listeners on other instances. To keep backend instances stateless and consistent under horizontal scaling, in-memory `node-cache` should be replaced with a shared distributed cache such as Redis, and the in-process `EventEmitter` should be replaced with an external message broker or job queue such as Redis Pub/Sub, BullMQ, or RabbitMQ.

---

## 23. Screenshots & Evidence Checklist

Screenshots are stored in `screenshots/`:

| No. | Filename | Status | Description |
|---|---|---|---|
| 01 | `01-project-structure.png` | Captured | Workspace folder structure |
| 02 | `02-mongodb-hubs.png` | Captured | Seeded hubs in MongoDB (`Hub` collection) |
| 03 | `03-frontend-pages.png` | Captured | Running React pages |
| 04 | `04-parcel-created-201.png` | Captured | Successful `POST /api/v1/parcels` 201 response |
| 05 | `05-my-parcels-filter.png` | Captured | `MyParcelsPage` status pills & local filter |
| 06 | `06-saved-parcel.png` | Captured | Saved `Parcel` document in MongoDB |
| 07 | `07-validation-error.png` | Captured | Actual 400 or 409 error response |
| 08 | `08-agentpanel-chunk.png` | Captured | `npm run build` showing separate `AgentPanel` chunk |
| 09 | `09-lazy-network.png` | Captured | Slow 3G Network tab showing lazy chunk load on `/agent` |
| 10 | `10-cache-miss-hit.png` | Captured | `X-Cache: MISS` and `X-Cache: HIT` headers |
| 11 | `11-async-notification.png` | Captured | Console log showing 201 before `[NOTIFY] done` |
| 12 | `12-github-commits.png` | Captured | Public GitHub repository with at least two commits |

---

## 24. GitHub Repository Information

- **Repository Name:** `itue301-exam-D25AIML086-D_Batch`
- **Repository URL:** `https://github.com/Sagarvara909/itue301-exam-D25AIML086-D_Batch`
- **Student:** Sagar (`D25AIML086`, `D-Batch`)

---

## 25. Conclusion

SwiftParcel demonstrates a complete, production-structured MERN stack architecture satisfying all five examination tasks: React routing and state architecture, lazy-loaded code splitting, Express REST API with JWT/RBAC middleware, Mongoose schema validation and business rules, and performance/asynchronous processing with `node-cache` and `EventEmitter`.
# itue301-exam-D25AIML086-D_Batch
