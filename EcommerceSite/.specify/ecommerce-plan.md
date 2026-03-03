# Implementation Plan: Modern E-commerce Frontend

**Related Spec**: `ecommerce-spec.md`  
**Feature Branch**: `feature-specs-ecommerce`  
**Stack**: Python, FastAPI, SQL DB (Azure SQL or Azure Database for PostgreSQL), server-rendered templates + light JS (e.g., htmx/Alpine.js)  
**Primary Deployment Target**: Containerized FastAPI app on Azure App Service (Linux) or Azure Container Apps, with Azure-managed SQL database and Azure Storage-backed static assets.  
**Goals**: Modern, responsive, mobile-ready storefront with admin tools and strict 5-products-per-category display rules, designed from the start for smooth deployment to Azure.

---

## Phase 0 – Architecture, Stack, and Project Setup

1. **Project scaffolding**
   - Initialize FastAPI app with structure:
     - `app/main.py` (entrypoint)
     - `app/api` (routers: public, auth, admin)
     - `app/models` (SQLAlchemy models)
     - `app/schemas` (Pydantic schemas)
     - `app/services` (business logic/data access helpers)
     - `app/templates` (Jinja2 templates / pages)
     - `app/static` (CSS, JS, images)
    - Configure Jinja2 templates and static files mounting for a "static site" style frontend.
    - Keep configuration (database URLs, secrets, Azure-specific settings) in environment variables so the app can run locally and in Azure without code changes.

2. **Database & ORM**
   - Choose SQL engine aligned with Azure managed offerings:
     - SQLite for local development.
     - Azure SQL Database or Azure Database for PostgreSQL for staging/production.
   - Set up SQLAlchemy (prefer async) and Alembic migrations.
   - Define models:
     - `Category`: id, name, slug, description, hero_image, sort_order.
     - `Product`: id, name, slug, description, primary_image_url, gallery, price, discount (percent or discounted_price), stock_quantity, category_id, is_discounted.
     - `User`: id, name, email (unique), hashed_password, created_at.
     - `Role` or `User.role` flag to distinguish admin vs regular users.

3. **Design system & responsiveness**
   - Choose a responsive CSS strategy (Tailwind CSS, Bootstrap, or custom mobile-first CSS in `app/static/css`), ensuring styles are bundled for efficient delivery behind Azure App Service or Azure Container Apps.
   - Establish design tokens: colors, typography, spacing, shadows, border radius.
   - Define base layout components: header, footer, nav, hero, product card, buttons, forms.
   - Target breakpoints for mobile, tablet, and desktop to satisfy responsiveness requirements.

4. **Light JS framework integration**
   - Pick a lightweight enhancement library (e.g., htmx or Alpine.js) and include it via `app/static/js` or CDN.
   - Decide where dynamic behavior is needed: form submissions, partial refreshes for admin CRUD, carousels, etc.
   - Keep core navigation and rendering server-driven so the site works without JS; use JS only for UX polish.

---

## Phase 1 – Core Shopper Experience (P1)

Focus: US-1, US-2, US-3; FR-001–FR-004, FR-010.

1. **Seed data & query services**
   - Implement repository/service functions for:
     - Fetching discounted products grouped by category (respecting max 5 per category).
     - Fetching all categories with up to 5 products each for `/products`.
     - Fetching a single category + products by `categorySlug`.
     - Fetching a single product by id or slug, including gallery.
   - Create initial Alembic migration and seed script with example categories and >5 products for at least one category to test truncation.

2. **Public API endpoints (read-only)**
   - `GET /api/categories` – list categories with basic info and optional embedded up-to-5 products.
   - `GET /api/categories/{slug}` – category details + products (with pagination or 5-per-page strategy).
   - `GET /api/products/{id-or-slug}` – product detail.
   - `GET /api/products/discounted` – discounted products grouped by category, enforcing max 5 per category server-side.

3. **Landing page `/` (US-1)**
   - Implement route and template for `/`:
     - Hero section with strong brand visual.
     - Discounted products section pulling from discounted service/API.
   - Enforce at-most-5 discounted products per category.
   - Handle edge case: no discounted products → show featured categories/products instead of empty grid.
   - Ensure click on a product card routes to product detail page.

4. **Products listing `/products` (US-2)**
   - Implement route and template for `/products`:
     - Show all categories in a structured layout.
     - Under each category, render up to 5 products (image, name, price, short description).
   - For categories with >5 products, show clear affordance (e.g., "View all" link to `/products/{categorySlug}`).
   - Gracefully handle categories with <5 products and products without images (placeholder image).

5. **Category & product detail pages (US-2, US-3)**
   - Category route `/products/{categorySlug}`:
     - Show category hero/banner and grid of products, with up to 5 per page or pagination.
   - Product detail route (`/products/{productId}` or `/products/{categorySlug}/{productSlug}`):
     - Show large primary image, optional gallery, title, price, discount (if any), full description.
     - Add navigation back to category or products list.
   - Optimize for mobile: card stacking, image scaling, tap-friendly buttons.

6. **Responsiveness & baseline performance**
   - Test `/`, `/products`, `/products/{categorySlug}`, and product detail pages on mobile, tablet, and desktop.
   - Minimize CSS/JS payloads, compress images, and leverage caching headers for static assets.

---

## Phase 2 – Authentication and Admin (P2)

Focus: US-4, US-5; FR-006–FR-009; security checklist.

1. **Auth & security plumbing**
   - Extend `User` model with `hashed_password` and `role` (e.g., `user` / `admin`).
   - Implement password hashing with `passlib` and token-based auth using JWT (FastAPI OAuth2/JWT patterns).
   - Define Pydantic schemas for auth requests/responses.
   - Implement security dependencies in FastAPI to extract and validate the current user and enforce roles.

2. **User registration & login (US-4)**
   - Backend endpoints:
     - `POST /api/auth/register` – validate input, create user, hash password, handle duplicate emails.
     - `POST /api/auth/login` – verify credentials, issue JWT.
   - Templates:
     - `/register` and `/login` pages with forms, inline validation and friendly error messages.
   - Store tokens securely (e.g., httpOnly cookies) and expose minimal user info to templates for conditional UI.
   - Implement logout route that clears client auth state.

3. **Admin login & dashboard (US-5)**
   - Backend endpoints (admin-only):
     - `POST /api/admin/login` (or reuse `/api/auth/login` with role check).
     - CRUD: `GET/POST/PUT/DELETE /api/admin/products` and `/api/admin/categories`.
   - Protect endpoints with role-based dependencies (admin only).
   - Templates:
     - `/admin/login` – admin login page.
     - `/admin/dashboard` – overview with cards/tables for products and categories.
     - Partial templates for product/category forms and lists.
   - Use light JS (htmx/Alpine) to:
     - Submit admin forms asynchronously.
     - Update tables/rows in-place after create/edit/delete without full page reload.
   - Confirm that admin changes propagate to public pages and continue to respect the 5-products-per-category rule.

4. **Client-side access control UX**
   - Conditionally render nav items (e.g., "My Account", "Admin Dashboard") based on user role data in template context.
   - If an unauthenticated or non-admin user hits `/admin/dashboard`, redirect to `/admin/login` with a clear message while backend still enforces hard 401/403.

---

## Phase 3 – About Page & Visual Polish (P3)

Focus: US-6; FR-005; SC-003.

1. **About page `/about`**
   - Implement route and template for `/about` with brand story, mission, and value propositions.
   - Include supporting visuals (images/illustrations) and ensure layout is modern and fully responsive.
   - Wire About into header/footer navigation.

2. **Visual refinement & micro-interactions**
   - Add hover states, focus states, and small transitions to buttons, product cards, hero CTAs, and nav links.
   - Use light JS where needed for carousels or accordions, keeping accessibility in mind.
   - Conduct a design review against "modern/sleek" criteria and adjust typography, spacing, and color usage.

---

## Phase 4 – Testing, Hardening, and Deployment

1. **Testing against user stories & requirements**
   - Implement pytest + httpx/FastAPI test client coverage for:
     - Discounted products listing, category/product retrieval.
     - Auth flows (register/login/logout), token validation, and role checks.
     - Admin CRUD endpoints, including access control.
   - Manually validate US-1 to US-6 acceptance scenarios.
   - Map and verify all FR-001–FR-010 implementations.

2. **Edge cases & resilience**
   - Verify behavior for:
     - No discounted products.
     - Categories with fewer than 5 products.
     - Products without images.
     - Unauthorized and unauthenticated access to admin routes.
     - Temporary backend/DB errors (graceful error messages, no blank screens).

3. **Responsiveness & performance validation**
   - Test core pages on at least one mobile, tablet, and desktop viewport.
   - Measure load times for landing and products pages; optimize static assets and DB queries where needed.

4. **Deployment readiness (static + API)**
   - Finalize production config for FastAPI (Uvicorn/Gunicorn, env vars for DB URL, secrets).
   - Ensure static files (CSS/JS/images) are correctly served and cacheable.
   - Document deployment steps for the chosen host (e.g., Dockerized FastAPI app behind a reverse proxy over HTTPS).

---

## Traceability

- Each phase and task is linked back to:
  - User Stories US-1 to US-6.
  - Functional Requirements FR-001 to FR-010.
  - Success Criteria SC-001 to SC-005.
- Use this plan alongside `ecommerce-spec.md` to track implementation progress and acceptance.
