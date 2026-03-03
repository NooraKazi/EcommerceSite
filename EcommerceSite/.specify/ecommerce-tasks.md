# Task Checklist: Modern E-commerce Frontend (Azure-Ready)

**Related Plan**: `ecommerce-plan.md`  
**Target Platform**: Azure (App Service or Container Apps + Azure SQL/Postgres + Azure Storage)

---

## Phase 0 – Architecture & Setup

- [x] Create FastAPI project structure (`app/main.py`, `app/api`, `app/models`, `app/schemas`, `app/services`, `app/templates`, `app/static`).
- [x] Add settings/config module for environment-based config (DB URL, secrets, Azure-specific settings).
- [x] Configure Jinja2 templates and static file mounting for a "static site" style frontend.
- [x] Choose SQL engines (SQLite for dev, Azure SQL or Azure Database for PostgreSQL for staging/prod).
- [x] Set up SQLAlchemy (prefer async) and Alembic; create initial migration.
- [x] Implement SQLAlchemy models: `Category`, `Product`, `User` (+ `role` or separate `Role`).
- [x] Choose responsive CSS strategy (Tailwind/Bootstrap/custom) and set up base styles in `app/static/css`.
- [x] Build base layout templates (header, footer, nav, base.html with responsive container).
- [x] Add light JS framework (htmx or Alpine.js) via `app/static/js` or CDN and verify it loads correctly.

---

## Phase 1 – Core Shopper Experience (P1)

- [x] Implement repository/service functions for:
  - [x] Fetching discounted products grouped by category with max 5 per category.
  - [x] Fetching all categories with up to 5 products each for `/products`.
  - [x] Fetching a single category + products by `categorySlug`.
  - [x] Fetching a single product by id/slug including gallery.
- [x] Create seed script to populate categories/products (including >5 products in at least one category and some discounted items).
- [x] Add Alembic migration for initial schema and run it in dev.
- [x] Implement read-only API endpoints:
  - [x] `GET /api/categories`.
  - [x] `GET /api/categories/{slug}`.
  - [x] `GET /api/products/{id-or-slug}`.
  - [x] `GET /api/products/discounted`.
- [x] Build landing page `/` route + template:
  - [x] Hero section with brand visual.
  - [x] Discounted products section pulling from service/API.
  - [x] Enforce 5-products-per-category rule.
  - [x] Fallback UI when no discounted products exist.
- [x] Build `/products` route + template:
  - [x] Show all categories.
  - [x] Under each category, render up to 5 products.
  - [x] Show "View all" link to `/products/{categorySlug}` when more products exist.
  - [x] Use placeholder image when product image missing.
- [x] Build `/products/{categorySlug}` route + template:
  - [x] Display category banner/hero.
  - [x] Show grid of products (up to 5 per page or pagination).
- [x] Build product detail route + template (`/products/{productId-or-slug}`):
  - [x] Show primary image and optional gallery.
  - [x] Show title, price, discount, full description.
  - [x] Provide navigation back to category/products.
- [x] Test `/`, `/products`, `/products/{categorySlug}`, and product detail pages on mobile/tablet/desktop.
- [x] Optimize baseline performance (CSS/JS size, image optimization, caching headers for static files).

---

## Phase 2 – Authentication & Admin (P2)

- [x] Extend `User` model with `hashed_password` and `role` (e.g., `user` / `admin`).
- [x] Add password hashing using `passlib`.
- [x] Implement JWT-based auth utilities (token creation, verification, auth dependencies in FastAPI).
- [x] Define Pydantic schemas for auth requests/responses.
- [x] Implement auth API endpoints:
  - [x] `POST /api/auth/register` (validation, create user, hash password, handle duplicates).
  - [x] `POST /api/auth/login` (verify credentials, issue JWT).
  - [x] Logout endpoint that invalidates/clears client auth state.
- [x] Build `/register` template + route with form and inline error display.
- [x] Build `/login` template + route with form and inline error display.
- [x] Store tokens securely (e.g., httpOnly cookies); expose minimal user/role info to templates for conditional UI.
- [x] Implement admin-only CRUD API endpoints:
  - [x] `/api/admin/products` (GET/POST/PUT/DELETE).
  - [x] `/api/admin/categories` (GET/POST/PUT/DELETE).
- [x] Add FastAPI dependencies to enforce admin role on admin endpoints.
- [x] Build `/admin/login` template + route for admin authentication.
- [x] Build `/admin/dashboard` template:
  - [x] Overview cards for counts/summary.
  - [x] Tables for products and categories.
  - [x] Forms/partials for creating and editing products and categories.
- [x] Enhance admin UX with htmx/Alpine:
  - [x] Async form submissions.
  - [x] Inline table row updates for create/edit/delete.
- [x] Implement client-side access control UX:
  - [x] Conditionally show "My Account" / "Admin Dashboard" links.
  - [x] Redirect unauthorized users from `/admin/dashboard` to `/admin/login` with message.
- [x] Verify admin updates appear on public pages and 5-products-per-category rule remains enforced.

---

## Phase 3 – About & Visual Polish (P3)

- [x] Implement `/about` route + template with brand story, mission, values.
- [x] Add supporting visuals (images/illustrations) and ensure responsive layout.
- [x] Wire About page into header and footer navigation.
- [x] Add hover/focus states and transitions to buttons, product cards, nav links, and hero CTAs.
- [x] Implement any needed carousels/accordions with light JS while keeping accessibility in mind.
- [x] Conduct design review and refine colors, typography, and spacing to meet "modern/sleek" goal.

---

## Phase 4 – Testing, Hardening & Azure Deployment

- [ ] Add pytest test suite using FastAPI test client (httpx or TestClient) for:
  - [ ] Discounted products listing and category/product retrieval.
  - [ ] Auth flows (register/login/logout) and role checks.
  - [ ] Admin CRUD endpoints and access control.
- [ ] Manually validate user stories US-1 to US-6 against UI and APIs.
- [ ] Verify all functional requirements FR-001–FR-010 are satisfied.
- [ ] Test edge cases:
  - [ ] No discounted products.
  - [ ] Categories with fewer than 5 products.
  - [ ] Products without images.
  - [ ] Unauthorized/unauthenticated access to admin routes.
  - [ ] Backend/DB errors show friendly messages.
- [ ] Verify responsiveness across at least one mobile, tablet, and desktop viewport.
- [ ] Measure and tune performance for landing and products pages.
- [ ] Add production settings for Azure (DB URL, SECRET_KEY, logging, allowed hosts) via environment variables.
- [ ] Create Dockerfile for FastAPI app suitable for Azure App Service or Azure Container Apps.
- [ ] Configure static asset hosting (served by app or via Azure Storage + correct URLs).
- [ ] Document Azure deployment steps (build/push image, create Azure resources, configure env vars and connection strings).

---

Use this checklist with `ecommerce-plan.md` and `ecommerce-spec.md` to track progress from local development through Azure deployment.
