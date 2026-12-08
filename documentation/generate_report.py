#!/usr/bin/env python3
"""
Generate the SwiftParcel SET A Practical Examination Report (HTML + PDF).
Usage:
    python3 documentation/generate_report.py \
        --name "Student Name" \
        --roll "24IT045" \
        --batch "A" \
        --date "2026-12-08" \
        --repo "https://github.com/<user>/itue301-exam-24it045-A" \
        --sha "<commit_sha>"
"""

import argparse
import html
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCREENSHOTS_DIR = ROOT / "screenshots"
DOC_DIR = ROOT / "documentation"

SCREENSHOT_SPECS = [
    ("01", "01-project-structure.png", "Project Folder Structure (Frontend, Backend, Docs, Screenshots)", "Demonstrates modular separation of frontend, backend, documentation, and evidence folders."),
    ("02", "02-mongodb-hubs.png", "Seeded Hubs in MongoDB (Hub Collection)", "Proves Task 4 seed requirement: at least 3 hubs including 1 non-operational hub."),
    ("03", "03-frontend-pages.png", "Running React Frontend Pages (Login / Book Parcel)", "Proves Task 1 React routing, NavBar links, and controlled booking form with live charge preview."),
    ("04", "04-parcel-created-201.png", "Successful Parcel Booking Response (HTTP 201)", "Proves Task 3 & 4: POST /api/v1/parcels returns 201, server-calculated charge, and trackingId."),
    ("05", "05-my-parcels-filter.png", "MyParcelsPage with Color-Coded Status Pills and Local Filter", "Proves Task 1 & 2: ParcelCard badges, EXPRESS tag, Cancel button for booked parcels, and client-side status filter."),
    ("06", "06-saved-parcel.png", "Saved Parcel Document in MongoDB (Parcel Collection)", "Proves Task 4: Mongoose schema persistence with references, charge, and timestamps."),
    ("07", "07-validation-error.png", "Validation / Duplicate Key Error Response (HTTP 400 / 409)", "Proves Task 3 & 4: Middleware validation and centralized MongoDB error mapping without stack traces."),
    ("08", "08-agentpanel-chunk.png", "Vite Production Build Output Showing Separate AgentPanel Chunk", "Proves Task 2: React.lazy() + Suspense code splitting generates AgentPanel-DPe65NJu.js (4.56 kB)."),
    ("09", "09-lazy-network.png", "Chrome DevTools Network Tab (Slow 3G) Lazy Chunk Download", "Proves Task 2: AgentPanel chunk downloads only upon navigating to /agent."),
    ("10", "10-cache-miss-hit.png", "Postman / HTTP Headers Showing X-Cache: MISS and X-Cache: HIT", "Proves Task 5A & 5B: node-cache caching on GET /api/v1/hubs with 60s TTL."),
    ("11", "11-async-notification.png", "Backend Console Showing HTTP 201 Logged Before [NOTIFY] done", "Proves Task 5C: Non-blocking EventEmitter notification completing 2s after HTTP response."),
    ("12", "12-github-commits.png", "Public GitHub Repository Showing At Least Two Meaningful Commits", "Proves GitHub submission requirement with clean repository structure and commit history."),
]


def build_screenshots_html() -> str:
    blocks = []
    for num, filename, caption, proves in SCREENSHOT_SPECS:
        img_path = SCREENSHOTS_DIR / filename
        if img_path.exists() and img_path.stat().st_size > 0:
            rel_src = f"../screenshots/{filename}"
            media_html = f'<img src="{html.escape(rel_src)}" alt="{html.escape(caption)}" class="screenshot-img" />'
        else:
            media_html = (
                f'<div class="pending-box">'
                f'<strong>[PENDING SCREENSHOT: {html.escape(filename)}]</strong><br/>'
                f'Capture and save to <code>screenshots/{html.escape(filename)}</code>, then re-run report generation.'
                f'</div>'
            )
        blocks.append(
            f"""
            <div class="figure-block">
              <div class="figure-header">Figure {num}: {html.escape(caption)}</div>
              {media_html}
              <p class="figure-caption"><strong>Requirement Proven:</strong> {html.escape(proves)}</p>
            </div>
            """
        )
    return "\n".join(blocks)


def render_html(args) -> str:
    roll_display = args.roll or "[Roll Number]"
    name_display = args.name or "[Student Name]"
    batch_display = args.batch or "[Batch]"
    date_display = args.date or "[Date]"
    repo_display = args.repo or f"https://github.com/[USERNAME]/itue301-exam-{roll_display}-{batch_display}"
    sha_display = args.sha or "[Final Commit SHA]"

    screenshots_html = build_screenshots_html()

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>SwiftParcel Practical Report - {html.escape(roll_display)}</title>
<style>
  @page {{
    size: A4;
    margin: 18mm 16mm 18mm 16mm;
    @bottom-right {{
      content: "Page " counter(page) " of " counter(pages);
      font-size: 9pt;
      color: #64748b;
    }}
    @bottom-left {{
      content: "ITUE301 | Set A | SwiftParcel Practical Report";
      font-size: 9pt;
      color: #64748b;
    }}
  }}
  @page :first {{
    @bottom-right {{ content: none; }}
    @bottom-left {{ content: none; }}
  }}
  body {{
    font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
    font-size: 10.5pt;
    line-height: 1.5;
    color: #1e293b;
    margin: 0;
  }}
  .cover-page {{
    page-break-after: always;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    min-height: 250mm;
    text-align: center;
    border: 2px solid #1e3a8a;
    padding: 24mm 16mm;
    box-sizing: border-box;
  }}
  .uni-title {{ font-size: 16pt; font-weight: 700; color: #1e3a8a; margin-bottom: 4px; }}
  .faculty-title {{ font-size: 13pt; font-weight: 600; color: #334155; margin-bottom: 18px; }}
  .course-badge {{
    display: inline-block;
    background: #eff6ff;
    border: 1px solid #93c5fd;
    color: #1d4ed8;
    padding: 6px 14px;
    border-radius: 6px;
    font-weight: 700;
    margin-bottom: 22px;
  }}
  .project-title {{ font-size: 22pt; font-weight: 800; color: #0f172a; margin: 12px 0; }}
  .exam-subtitle {{ font-size: 12.5pt; color: #475569; margin-bottom: 24px; }}
  .meta-table {{
    width: 82%;
    margin: 0 auto;
    border-collapse: collapse;
    text-align: left;
  }}
  .meta-table td {{
    padding: 8px 12px;
    border: 1px solid #cbd5e1;
    font-size: 10.5pt;
  }}
  .meta-table td:first-child {{
    font-weight: 700;
    background: #f8fafc;
    width: 38%;
  }}
  .toc-page {{ page-break-after: always; }}
  h1 {{
    font-size: 14.5pt;
    color: #1e3a8a;
    border-bottom: 2px solid #dbeafe;
    padding-bottom: 4px;
    margin-top: 18px;
    margin-bottom: 8px;
    page-break-after: avoid;
  }}
  h2 {{
    font-size: 11.5pt;
    color: #0f172a;
    margin-top: 12px;
    margin-bottom: 6px;
    page-break-after: avoid;
  }}
  p {{ margin: 0 0 8px; text-align: justify; }}
  ul, ol {{ margin: 4px 0 10px 18px; padding: 0; }}
  li {{ margin-bottom: 3px; }}
  table.data {{
    width: 100%;
    border-collapse: collapse;
    margin: 8px 0 12px;
    font-size: 9.5pt;
  }}
  table.data th, table.data td {{
    border: 1px solid #cbd5e1;
    padding: 6px 8px;
    text-align: left;
    vertical-align: top;
  }}
  table.data th {{
    background: #f1f5f9;
    font-weight: 700;
    color: #0f172a;
  }}
  pre {{
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 8px 10px;
    font-family: "DejaVu Sans Mono", monospace;
    font-size: 8.8pt;
    white-space: pre-wrap;
    word-break: break-word;
  }}
  code {{
    font-family: "DejaVu Sans Mono", monospace;
    font-size: 9pt;
    background: #f1f5f9;
    padding: 1px 4px;
    border-radius: 3px;
  }}
  .arch-box {{
    border: 1px solid #cbd5e1;
    background: #f8fafc;
    padding: 12px;
    border-radius: 8px;
    margin: 10px 0;
    text-align: center;
  }}
  .arch-layer {{
    background: #ffffff;
    border: 1.5px solid #2563eb;
    border-radius: 6px;
    padding: 8px 12px;
    margin: 6px auto;
    width: 85%;
    font-weight: 600;
  }}
  .arch-arrow {{ font-weight: 700; color: #2563eb; font-size: 11pt; }}
  .figure-block {{
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 10px;
    margin-bottom: 12px;
    page-break-inside: avoid;
  }}
  .figure-header {{ font-weight: 700; color: #1e3a8a; margin-bottom: 6px; }}
  .screenshot-img {{
    max-width: 100%;
    height: auto;
    display: block;
    margin: 6px auto;
    border: 1px solid #e2e8f0;
  }}
  .pending-box {{
    background: #fffbeb;
    border: 1px dashed #d97706;
    color: #92400e;
    padding: 14px;
    text-align: center;
    font-size: 9.5pt;
    margin: 6px 0;
  }}
  .figure-caption {{ font-size: 9.5pt; color: #334155; margin: 6px 0 0; }}
  .toc-list {{ list-style: none; margin: 0; padding: 0; }}
  .toc-list li {{ padding: 4px 0; border-bottom: 1px dotted #cbd5e1; }}
  .viva-item {{ margin-bottom: 8px; page-break-inside: avoid; }}
  .viva-q {{ font-weight: 700; color: #0f172a; }}
</style>
</head>
<body>

<div class="cover-page">
  <div>
    <div class="uni-title">CHAROTAR UNIVERSITY OF SCIENCE AND TECHNOLOGY</div>
    <div class="faculty-title">Chandubhai S. Patel Institute of Technology (CSPIT)</div>
    <div class="course-badge">ITUE301 — Advanced Web Development Frameworks</div>
    <div class="exam-subtitle">Open-Book Practical Examination — SET A</div>
    <div class="project-title">SwiftParcel Courier Booking &amp; Tracking System</div>
  </div>

  <table class="meta-table">
    <tr><td>Student Name</td><td>{html.escape(name_display)}</td></tr>
    <tr><td>Roll Number</td><td>{html.escape(roll_display)}</td></tr>
    <tr><td>Batch</td><td>{html.escape(batch_display)}</td></tr>
    <tr><td>Submission Date</td><td>{html.escape(date_display)}</td></tr>
    <tr><td>GitHub Repository</td><td>{html.escape(repo_display)}</td></tr>
    <tr><td>Final Commit SHA</td><td>{html.escape(sha_display)}</td></tr>
  </table>

  <div style="font-size: 9.5pt; color: #64748b;">
    Full-Stack Implementation using React (Vite), Express.js, and MongoDB (Mongoose)
  </div>
</div>

<div class="toc-page">
  <h1>Table of Contents</h1>
  <ul class="toc-list">
    <li>1. Introduction</li>
    <li>2. Problem Statement</li>
    <li>3. Objectives</li>
    <li>4. Software and Hardware Requirements</li>
    <li>5. Technology Stack</li>
    <li>6. System Architecture</li>
    <li>7. Database Design</li>
    <li>8. Backend API Implementation</li>
    <li>9. Frontend Implementation</li>
    <li>10. Business Logic</li>
    <li>11. Performance Optimization</li>
    <li>12. Asynchronous Processing</li>
    <li>13. Testing and Results</li>
    <li>14. Screenshots and Evidence</li>
    <li>15. GitHub Repository and Commit Evidence</li>
    <li>16. Learning Outcomes</li>
    <li>17. Conclusion</li>
    <li>18. Viva Preparation</li>
  </ul>
</div>

<h1>1. Introduction</h1>
<p>
  Courier companies frequently encounter operational bottlenecks when booking parcels manually, computing shipping charges inconsistently across service tiers, allowing bookings from temporarily inactive dispatch hubs, and blocking API request threads while dispatching customer notifications. SwiftParcel addresses these issues through a modular MERN-stack Courier Booking &amp; Tracking System. Customers can register, log in via JSON Web Tokens (JWT), book standard or express parcels with instant charge estimation, filter bookings locally, and cancel eligible shipments, while operations agents manage hub availability and sequential shipment status progression.
</p>

<h1>2. Problem Statement</h1>
<p>
  Design and implement the <strong>SwiftParcel Courier Booking &amp; Tracking System</strong> (SET A) across five integrated full-stack tasks using React (Vite), Express.js, and MongoDB with Mongoose: (1) React component architecture, routing, AuthContext, controlled forms, and ParcelCard UI; (2) live API consumption, client-side filtering, state updates on cancellation, and route-level lazy loading for AgentPanel; (3) Express REST API with 8+ endpoints, global request logging, JWT authGuard, role authorization, request validation, and centralized JSON error handling; (4) MongoDB schemas (<code>Customer</code>, <code>Hub</code>, <code>Parcel</code>), seed data, business rules, and database error mapping; and (5) in-memory hub caching via <code>node-cache</code> plus non-blocking SMS notification simulation using Node.js <code>EventEmitter</code>.
</p>

<h1>3. Objectives</h1>
<ul>
  <li>Create a clean separation of concerns between React SPA views, reusable components, and Express REST endpoints.</li>
  <li>Enforce authentication (JWT with 1-hour expiry) and role-based access control (<code>customer</code> vs. <code>agent</code>).</li>
  <li>Validate inputs early and guarantee server-authoritative pricing, hub checks, and parcel status transitions.</li>
  <li>Reduce initial frontend bundle payload via <code>React.lazy()</code> and <code>Suspense</code> code splitting.</li>
  <li>Accelerate repeated hub reads with <code>node-cache</code> (60s TTL) and decouple post-booking notifications via <code>EventEmitter</code>.</li>
</ul>

<h1>4. Software and Hardware Requirements</h1>
<table class="data">
  <tr><th>Category</th><th>Specification / Tool Used</th></tr>
  <tr><td>Runtime &amp; Package Manager</td><td>Node.js v24.21.0, npm 11.19.0</td></tr>
  <tr><td>Frontend Frameworks</td><td>React 18.3.1, Vite 6.4.6, React Router DOM 6.28.0, Axios 1.7.9</td></tr>
  <tr><td>Backend Frameworks</td><td>Express.js 4.21.2, Mongoose 8.9.5, jsonwebtoken 9.0.2, bcryptjs 2.4.3, node-cache 5.1.2</td></tr>
  <tr><td>Database &amp; Tools</td><td>MongoDB Server (local 127.0.0.1:27017), mongosh, Postman / Thunder Client, Git 2.53.0</td></tr>
  <tr><td>Operating System</td><td>Linux Workstation (64-bit)</td></tr>
</table>

<h1>5. Technology Stack</h1>
<ul>
  <li><strong>React &amp; Vite:</strong> Fast ES-module development server and Rollup-powered production chunk splitting.</li>
  <li><strong>Express.js:</strong> Minimalist HTTP framework orchestrating logging, auth, validation, and centralized error middleware.</li>
  <li><strong>MongoDB &amp; Mongoose:</strong> Document database with schema constraints, references, <code>populate()</code>, and compound indexing.</li>
  <li><strong>JWT &amp; bcryptjs:</strong> Stateless bearer token authentication (1-hour expiry) paired with salted bcrypt password hashing.</li>
  <li><strong>node-cache &amp; EventEmitter:</strong> In-memory TTL caching (<code>hubs:all</code>) and asynchronous domain event dispatch (<code>parcel-booked</code>).</li>
</ul>

<h1>6. System Architecture</h1>
<div class="arch-box">
  <div class="arch-layer">React Frontend (Vite SPA: LoginPage, BookParcelPage, MyParcelsPage, Lazy AgentPanel)</div>
  <div class="arch-arrow">&#8595; HTTP / JSON + Bearer JWT via Axios (VITE_API_URL) &#8595;</div>
  <div class="arch-layer">Express.js Middleware Pipeline (requestLogger &#8594; cors &#8594; express.json &#8594; authGuard / authorize / validateParcel)</div>
  <div class="arch-arrow">&#8595; Controllers + node-cache (60s TTL) + EventEmitter (parcel-booked) &#8595;</div>
  <div class="arch-layer">MongoDB + Mongoose ODM (Collections: Customer, Hub, Parcel)</div>
</div>

<h1>7. Database Design</h1>
<p>All three collections use <code>{{ timestamps: true }}</code> and explicit collection names matching the specification:</p>
<table class="data">
  <tr><th>Collection</th><th>Key Fields &amp; Constraints</th><th>Indexes / Notes</th></tr>
  <tr>
    <td><code>Customer</code></td>
    <td><code>name</code> (req), <code>email</code> (req, unique, lowercase), <code>password</code> (req, <code>select: false</code>), <code>phone</code>, <code>role</code> (<code>customer | agent | admin</code>, default <code>customer</code>)</td>
    <td>Unique index on <code>email</code>; prevents duplicate registrations (HTTP 409).</td>
  </tr>
  <tr>
    <td><code>Hub</code></td>
    <td><code>name</code> (req), <code>city</code> (req), <code>pincode</code> (req, regex <code>/^\\d{{6}}$/</code>), <code>isOperational</code> (Boolean, default <code>true</code>)</td>
    <td>Seeded with 4 hubs (Ahmedabad, Surat, Vadodara operational; Rajkot non-operational).</td>
  </tr>
  <tr>
    <td><code>Parcel</code></td>
    <td><code>trackingId</code> (req, unique), <code>customerId</code> (ref <code>Customer</code>), <code>originHubId</code> (ref <code>Hub</code>), <code>destinationCity</code> (req), <code>weightKg</code> (0.1–30), <code>serviceType</code> (<code>standard | express</code>), <code>charge</code> (min 0), <code>status</code></td>
    <td>Compound index <code>{{ customerId: 1, createdAt: -1 }}</code> for fast newest-first customer history.</td>
  </tr>
</table>

<h1>8. Backend API Implementation</h1>
<p>Middleware execution order in <code>backend/server.js</code>: <code>requestLogger</code> &#8594; <code>cors</code> &#8594; <code>express.json</code> &#8594; routers &#8594; <code>notFoundHandler (404)</code> &#8594; <code>globalErrorHandler</code>.</p>
<table class="data">
  <tr><th>Method</th><th>Endpoint</th><th>Access</th><th>Responsibility</th></tr>
  <tr><td>POST</td><td><code>/api/v1/auth/register</code></td><td>Public</td><td>Hashes password with bcrypt, forces role <code>customer</code>, returns 201 without hash.</td></tr>
  <tr><td>POST</td><td><code>/api/v1/auth/login</code></td><td>Public</td><td>Verifies password, returns 1h JWT <code>{{ id, role }}</code>.</td></tr>
  <tr><td>GET</td><td><code>/api/v1/hubs</code></td><td>Public</td><td>Returns hubs with <code>node-cache</code> (<code>X-Cache: HIT/MISS</code>).</td></tr>
  <tr><td>PATCH</td><td><code>/api/v1/hubs/:id</code></td><td>Agent</td><td>Updates hub and invalidates <code>hubs:all</code> cache key.</td></tr>
  <tr><td>POST</td><td><code>/api/v1/parcels</code></td><td>Customer</td><td>Validates body, verifies operational hub, calculates charge, emits <code>parcel-booked</code>.</td></tr>
  <tr><td>GET</td><td><code>/api/v1/parcels/my</code></td><td>Customer</td><td>Filters by <code>req.user.id</code>, sorts newest first, populates <code>originHubId</code>.</td></tr>
  <tr><td>GET</td><td><code>/api/v1/parcels</code></td><td>Agent</td><td>Lists all parcels for AgentPanel management.</td></tr>
  <tr><td>PATCH</td><td><code>/api/v1/parcels/:id/cancel</code></td><td>Owner only</td><td>Verifies owner (403 otherwise) and <code>booked</code> status (400 otherwise).</td></tr>
  <tr><td>PATCH</td><td><code>/api/v1/parcels/:id/status</code></td><td>Agent</td><td>Enforces sequential progression along <code>STATUS_FLOW</code>.</td></tr>
</table>

<h1>9. Frontend Implementation</h1>
<ul>
  <li><strong>Pages (<code>src/pages/</code>):</strong> <code>LoginPage</code> (<code>/</code>), <code>BookParcelPage</code> (<code>/book</code>), <code>MyParcelsPage</code> (<code>/my-parcels</code>), and lazy-loaded <code>AgentPanel</code> (<code>/agent</code>).</li>
  <li><strong>Components (<code>src/components/</code>):</strong> <code>NavBar</code> (React Router <code>Link</code> navigation), <code>ProtectedRoute</code> (token and role enforcement), and presentational <code>ParcelCard</code> (color-mapped status pills, conditional <code>EXPRESS</code> badge, and conditional <code>Cancel</code> button).</li>
  <li><strong>AuthContext (<code>src/context/AuthContext.jsx</code>):</strong> Exposes <code>{{ customer, token, role, login, logout }}</code> synchronized with <code>localStorage</code>.</li>
  <li><strong>Local Filtering &amp; State Updates:</strong> <code>MyParcelsPage</code> filters the fetched <code>parcels</code> array during rendering and updates cancelled parcels in place without re-fetching.</li>
</ul>

<h1>10. Business Logic</h1>
<ul>
  <li><strong>Charge Formula:</strong> <code>Math.round((50 + 20 * weightKg) * (serviceType === 'express' ? 1.5 : 1))</code>. Derived during rendering on frontend; recomputed independently on backend (client-submitted charge ignored).</li>
  <li><strong>Hub Validation:</strong> Booking checks that <code>originHubId</code> exists and has <code>isOperational === true</code>, returning HTTP 400 otherwise.</li>
  <li><strong>Cancellation:</strong> Only parcel owner can cancel (403 for others), and only when status is <code>booked</code> (400 otherwise).</li>
  <li><strong>Status Progression:</strong> Array <code>['booked', 'in-transit', 'out-for-delivery', 'delivered']</code> requires <code>newIndex === currentIndex + 1</code>, rejecting backward or skipped steps with HTTP 400.</li>
</ul>

<h1>11. Performance Optimization</h1>
<h2>A. Route-Level Lazy Loading (<code>AgentPanel</code>)</h2>
<table class="data">
  <tr><th>Build State</th><th>Main JS Bundle</th><th>Gzip Size</th><th>AgentPanel Chunk</th></tr>
  <tr><td>Before Lazy Loading</td><td><code>242.59 kB</code> (<code>index-B7ykFn9Z.js</code>)</td><td><code>80.73 kB</code></td><td>None (bundled in main JS)</td></tr>
  <tr><td>After Lazy Loading</td><td><code>239.50 kB</code> (<code>index-Dd4HmCaA.js</code>)</td><td><code>80.48 kB</code></td><td><code>4.56 kB</code> (<code>AgentPanel-DPe65NJu.js</code>, gzip <code>1.52 kB</code>)</td></tr>
</table>

<h2>B. In-Memory Hub Caching (<code>node-cache</code>, 60s TTL)</h2>
<table class="data">
  <tr><th>Request Type</th><th>Reading 1</th><th>Reading 2</th><th>Reading 3</th><th>Average</th></tr>
  <tr><td>MISS (<code>X-Cache: MISS</code>)</td><td>3.44 ms</td><td>2.34 ms</td><td>2.07 ms</td><td>2.62 ms</td></tr>
  <tr><td>HIT (<code>X-Cache: HIT</code>)</td><td>0.92 ms</td><td>1.24 ms</td><td>0.71 ms</td><td>0.96 ms</td></tr>
</table>
<p>Cache HIT requests served from memory averaged 0.96 ms compared to 2.62 ms for MongoDB MISS queries (~63% faster).</p>

<h1>12. Asynchronous Processing</h1>
<p>
  <code>backend/events/parcelEvents.js</code> exports a singleton <code>ParcelEventEmitter</code> instance. At server startup, <code>registerNotificationListeners()</code> attaches a listener for <code>parcel-booked</code>. Because <code>emit()</code> invokes listeners synchronously by default, the listener logs <code>[NOTIFY] start</code> and schedules a 2-second <code>setTimeout()</code> for the simulated SMS dispatch inside a defensive <code>try/catch</code> block, allowing HTTP <code>201</code> to complete immediately:
</p>
<pre>[SERVER] [NOTIFY] start [2026-12-08T09:01:49.713Z] Tracking: SP17967205097102254 | Destination: Mumbai | Email: customera_1796720508631@example.com
[SERVER] [POST] /api/v1/parcels 201 4.74 ms
[SERVER] [NOTIFY] done [2026-12-08T09:01:51.714Z] SMS notification sent for SP17967205097102254 to customera_1796720508631@example.com</pre>

<h1>13. Testing and Results</h1>
<p>An automated end-to-end API verification suite tested 35 scenarios against the running Express + MongoDB backend (<strong>35/35 passed</strong>):</p>
<table class="data">
  <tr><th>Test Case</th><th>Expected / Observed Result</th><th>Status</th></tr>
  <tr><td>Registration with injected <code>role: "agent"</code></td><td>201 Created; stored role forced to <code>customer</code>; no password returned</td><td>PASS</td></tr>
  <tr><td>Duplicate email registration</td><td>409 Conflict via MongoDB 11000 error mapping</td><td>PASS</td></tr>
  <tr><td>Invalid / missing / expired JWT</td><td>401 Unauthorized via <code>authGuard</code></td><td>PASS</td></tr>
  <tr><td><code>weightKg: 50</code> / invalid ObjectId</td><td>400 Bad Request via Mongoose <code>ValidationError</code> / <code>CastError</code></td><td>PASS</td></tr>
  <tr><td>Non-operational hub booking</td><td>400 Bad Request</td><td>PASS</td></tr>
  <tr><td>Standard (2.5 kg) &amp; Express (3 kg) booking</td><td>201 Created; server charges ₹100 and ₹165 (tampered charge ignored)</td><td>PASS</td></tr>
  <tr><td>Non-owner cancel &amp; post-booked cancel</td><td>403 Forbidden (non-owner); 400 Bad Request (non-booked)</td><td>PASS</td></tr>
  <tr><td>Skipped / backward status update</td><td>400 Bad Request; sequential progression <code>booked &#8594; delivered</code> returns 200</td><td>PASS</td></tr>
  <tr><td>Hub cache HIT/MISS &amp; PATCH invalidation</td><td>MISS &#8594; HIT &#8594; PATCH &#8594; MISS observed via <code>X-Cache</code></td><td>PASS</td></tr>
</table>

<h1>14. Screenshots and Evidence</h1>
{screenshots_html}

<h1>15. GitHub Repository and Commit Evidence</h1>
<ul>
  <li><strong>Repository Name:</strong> <code>itue301-exam-{html.escape(roll_display)}-{html.escape(batch_display)}</code></li>
  <li><strong>Repository URL:</strong> <code>{html.escape(repo_display)}</code></li>
  <li><strong>Final Commit SHA:</strong> <code>{html.escape(sha_display)}</code></li>
</ul>

<h1>16. Learning Outcomes</h1>
<ul>
  <li><strong>Task 1:</strong> Structured modular React SPAs using controlled components, derived render values, Context API, and role-based routes.</li>
  <li><strong>Task 2:</strong> Integrated Axios with environment-based URLs, local array filtering, immutable state updates, and Vite code splitting.</li>
  <li><strong>Task 3:</strong> Built layered Express middleware pipelines, stateless JWT verification, RBAC guards, and clean error handlers.</li>
  <li><strong>Task 4:</strong> Modeled relational references in MongoDB with Mongoose validation, compound indexing, and server-side business rules.</li>
  <li><strong>Task 5:</strong> Improved read latency with <code>node-cache</code> invalidation and decoupled background tasks via Node.js <code>EventEmitter</code>.</li>
</ul>

<h1>17. Conclusion</h1>
<p>
  All five examination tasks for the SwiftParcel Courier Booking &amp; Tracking System were implemented, integrated, and verified against live MongoDB and Express services. The application enforces strict security, data integrity, route code splitting, in-memory hub caching, and non-blocking notification dispatch.
</p>

<h1>18. Viva Preparation</h1>
<div class="viva-item"><div class="viva-q">1. What is React component architecture?</div>Organizing the UI into focused, reusable modules (pages in <code>/pages</code> and presentational/utility components in <code>/components</code>) with unidirectional data flow.</div>
<div class="viva-item"><div class="viva-q">2. What are props?</div>Read-only inputs passed from parent to child components, such as <code>trackingId</code>, <code>status</code>, and <code>onCancel</code> passed to <code>ParcelCard</code>.</div>
<div class="viva-item"><div class="viva-q">3. What is useState?</div>A React Hook for managing component-local state (e.g., controlled form fields and <code>parcels</code>/<code>loading</code>/<code>error</code> states).</div>
<div class="viva-item"><div class="viva-q">4. What is useContext?</div>A Hook that subscribes to shared context values like <code>AuthContext</code> (<code>customer</code>, <code>token</code>, <code>role</code>, <code>login</code>, <code>logout</code>) without prop drilling.</div>
<div class="viva-item"><div class="viva-q">5. What is a controlled component?</div>An input element whose value is driven by React state and updated via <code>onChange</code>, as used in <code>BookParcelPage</code>.</div>
<div class="viva-item"><div class="viva-q">6. What is a protected route?</div>A wrapper component (<code>ProtectedRoute</code>) that redirects unauthenticated users to <code>/</code> and non-agent users away from <code>/agent</code> to <code>/my-parcels</code>.</div>
<div class="viva-item"><div class="viva-q">7. What is lazy loading?</div>Deferring JavaScript bundle download for a route until it is actually navigated to, using <code>React.lazy(() =&gt; import('./pages/AgentPanel'))</code>.</div>
<div class="viva-item"><div class="viva-q">8. What is Suspense?</div>A React boundary component that displays fallback UI (<code>"Loading agent tools…"</code>) while a lazy component chunk is downloading.</div>
<div class="viva-item"><div class="viva-q">9. Why is AgentPanel a separate chunk?</div>Vite/Rollup detects the dynamic <code>import()</code> inside <code>React.lazy()</code> and splits <code>AgentPanel</code> into <code>AgentPanel-DPe65NJu.js</code> (4.56 kB).</div>
<div class="viva-item"><div class="viva-q">10. What is a REST API?</div>An HTTP API exposing resource-oriented URIs (<code>/api/v1/parcels</code>, <code>/api/v1/hubs</code>) operated via standard methods and status codes.</div>
<div class="viva-item"><div class="viva-q">11. What is middleware?</div>Express functions receiving <code>(req, res, next)</code> executed sequentially before/after route handlers (<code>requestLogger</code>, <code>authGuard</code>, <code>authorize</code>, <code>validateParcel</code>, <code>globalErrorHandler</code>).</div>
<div class="viva-item"><div class="viva-q">12. Authentication vs authorization?</div>Authentication verifies identity (<code>authGuard</code> validating JWT); authorization checks permissions for that identity's role (<code>authorize('agent')</code>).</div>
<div class="viva-item"><div class="viva-q">13. Why JWT?</div>JWT provides compact, signed, stateless tokens carrying <code>{{ id, role }}</code> with built-in expiration (<code>1h</code>) without server session storage.</div>
<div class="viva-item"><div class="viva-q">14. Why bcrypt?</div><code>bcryptjs</code> uses salted adaptive hashing that resists brute-force and rainbow-table attacks.</div>
<div class="viva-item"><div class="viva-q">15. Why hash passwords?</div>To ensure plaintext passwords are never stored in MongoDB or exposed if database records are compromised.</div>
<div class="viva-item"><div class="viva-q">16. What is Mongoose?</div>An ODM library providing structured schemas, type casting, validation, middleware hooks, and query builders for MongoDB.</div>
<div class="viva-item"><div class="viva-q">17. What is schema validation?</div>Rules defined in Mongoose schemas (e.g., <code>weightKg</code> 0.1–30, 6-digit pincode regex, enum values) enforced before document persistence.</div>
<div class="viva-item"><div class="viva-q">18. What is populate?</div><code>populate('originHubId', 'name city')</code> resolves an ObjectId reference into the referenced <code>Hub</code> document's selected fields.</div>
<div class="viva-item"><div class="viva-q">19. What is a compound index?</div>An index across multiple fields—<code>{{ customerId: 1, createdAt: -1 }}</code>—accelerating customer-filtered newest-first parcel queries.</div>
<div class="viva-item"><div class="viva-q">20. What is cache HIT and MISS?</div><code>MISS</code> means data was absent from <code>node-cache</code> and fetched from MongoDB; <code>HIT</code> means it was served directly from RAM.</div>
<div class="viva-item"><div class="viva-q">21. Why invalidate cache?</div>Deleting <code>hubs:all</code> on <code>PATCH /api/v1/hubs/:id</code> prevents stale hub operational status from being served during the remaining 60s TTL.</div>
<div class="viva-item"><div class="viva-q">22. What is EventEmitter?</div>Node.js's built-in publish/subscribe class allowing modules to emit named events (<code>parcel-booked</code>) handled by registered listeners.</div>
<div class="viva-item"><div class="viva-q">23. Does EventEmitter automatically make listeners asynchronous?</div>No. <code>emit()</code> calls listeners synchronously; asynchronous execution requires scheduling non-blocking work such as <code>setTimeout()</code> or async I/O inside the listener.</div>
<div class="viva-item"><div class="viva-q">24. Why does the API respond before notification completion?</div>The <code>parcel-booked</code> listener starts immediately and schedules the 2-second SMS simulation via <code>setTimeout()</code>, returning control to <code>createParcel</code> to send HTTP 201 right away.</div>
<div class="viva-item"><div class="viva-q">25. Why is in-process caching unsuitable for multiple instances?</div>Each Node.js process has isolated memory, causing inconsistent cache invalidations and missed events across load-balanced instances; Redis/message brokers solve this.</div>
<div class="viva-item"><div class="viva-q">26. What does stateless backend mean?</div>Any backend instance can handle any request independently without relying on in-process memory (sessions, local cache, or local event queues).</div>
<div class="viva-item"><div class="viva-q">27. What is the Richardson Maturity Model?</div>A 0–3 scale measuring REST compliance; SwiftParcel reaches Level 2 by combining resource URIs, HTTP verbs, and semantic status codes without HATEOAS links.</div>
<div class="viva-item"><div class="viva-q">28. Why must secrets remain in backend <code>.env</code>?</div>Frontend bundles are publicly downloaded by browsers, whereas <code>.env</code> secrets (<code>JWT_SECRET</code>, <code>MONGO_URI</code>) stay server-side and excluded from Git via <code>.gitignore</code>.</div>

</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", default="")
    parser.add_argument("--roll", default="")
    parser.add_argument("--batch", default="")
    parser.add_argument("--date", default="2026-12-08")
    parser.add_argument("--repo", default="")
    parser.add_argument("--sha", default="")
    args = parser.parse_args()

    DOC_DIR.mkdir(parents=True, exist_ok=True)
    html_path = DOC_DIR / "report.html"
    html_content = render_html(args)
    html_path.write_text(html_content, encoding="utf-8")

    roll_prefix = args.roll.strip() if args.roll.strip() else "RollNo"
    pdf_path = ROOT / f"{roll_prefix}_SetA_Report.pdf"

    cmd = [
        "google-chrome",
        "--headless",
        "--disable-gpu",
        "--no-sandbox",
        f"--print-to-pdf={pdf_path}",
        "--print-to-pdf-no-header",
        html_path.as_uri(),
    ]
    subprocess.run(cmd, check=True)
    print(f"Generated HTML: {html_path}")
    print(f"Generated PDF:  {pdf_path}")


if __name__ == "__main__":
    main()
