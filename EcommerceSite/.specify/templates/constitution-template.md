# EcommerceSite Backend API Constitution

## Core Principles

### I. FastAPI-Centric, Modular Architecture
All backend services MUST be implemented in Python using FastAPI and follow a clean, modular structure. Code MUST be organized into routers, services, schemas, models, and dependencies. Pydantic models are REQUIRED for all request and response bodies to guarantee validation and serialization. The design MUST favor readability, testability, and scalability over ad-hoc optimizations.

### II. RESTful, Resource-Oriented Design
The API MUST strictly follow REST principles and model the core business resources explicitly: Products, Categories, Users, Cart, Orders, and Authentication. Endpoints MUST use predictable, plural, resource-based paths such as `/products`, `/products/{product_id}`, `/categories`, `/cart`, `/orders`, and `/auth/login`. HTTP methods MUST express intent (GET = read, POST = create, PUT/PATCH = update, DELETE = remove) and use appropriate status codes.

### III. Strong Validation and Data Integrity
All incoming data MUST be validated using Pydantic schemas before reaching business logic. Validation rules MUST enforce required fields, correct data types, string length limits, and domain rules (prices > 0, quantities ≥ 0, valid email formats). Validation errors MUST return clear, consistent JSON responses that do not leak implementation details. No endpoint may trust raw client input or bypass schema validation.

### IV. Defense-in-Depth Security and Access Control
Authentication MUST use OAuth2 password bearer flow with JWT access tokens. Passwords MUST be hashed with bcrypt and never logged, returned, or exposed. Protected operations such as managing carts, placing orders, and viewing user orders MUST require a valid JWT and enforce user ownership checks. Role-based access control is REQUIRED: admin users can create, update, and delete products and categories; regular users can browse products, manage their own cart, and place orders only for themselves. All code MUST defend against SQL injection and unauthorized access using parameterized queries/ORM and dependency-injected auth checks.

### V. Robust Errors, Logging, and Observability
The API MUST return accurate HTTP status codes (200, 201, 400, 401, 403, 404, 500) with a consistent JSON error envelope. Logging MUST capture authentication attempts, failed validations, order creation, and product updates without exposing sensitive data (passwords, raw tokens, full JWT payloads). The service MUST be observable via FastAPI's automatic OpenAPI documentation and structured logs sufficient for monitoring and debugging in production.

## Detailed Architectural & Security Requirements

1. **Framework and Structure**
	- Use Python with FastAPI as the only web framework.
	- Organize code into routers, services, schemas (Pydantic models), database models, and shared dependencies.
	- Separate HTTP layer (routers) from business logic (services) and persistence (models/repositories) to enable testing and future scaling.
	- Ensure all endpoints declare request and response models, descriptions, and expected status codes for OpenAPI.

2. **Core API Resources and Endpoints**
	- Products: `GET /products`, `GET /products/{product_id}`, `POST /products`, `PUT/PATCH /products/{product_id}`, `DELETE /products/{product_id}`.
	- Categories: `GET /categories`, `GET /categories/{category_id}`, `POST /categories`, `PUT/PATCH /categories/{category_id}`, `DELETE /categories/{category_id}`.
	- Users: `POST /users` (registration), `GET /users/me` (current user profile), admin-only listing and management endpoints where required.
	- Cart: `GET /cart`, `POST /cart` (add items), `PUT/PATCH /cart/{item_id}` (update quantity), `DELETE /cart/{item_id}` (remove item).
	- Orders: `POST /orders`, `GET /orders/{order_id}`, `GET /user/orders` (current user's orders), with optional admin endpoints for managing all orders.
	- Authentication: `POST /auth/login` (issue JWT), with OAuth2 password bearer dependency used on all protected routes.

3. **Input Validation Rules**
	- All request payloads MUST have corresponding Pydantic models with type hints and field constraints (e.g., `constr(min_length=1, max_length=255)`, `condecimal(gt=0)`, `conint(ge=0)`).
	- Email fields MUST use Pydantic's email types or custom validators to enforce valid formats.
	- Product prices MUST be strictly positive; stock quantities MUST be non-negative.
	- Validation errors MUST return `400 Bad Request` with a structured JSON body describing the issue, without leaking stack traces or internal details.

4. **Authentication and Authorization Requirements**
	- Implement JWT-based authentication using OAuth2 password bearer flow.
	- Store passwords using bcrypt hashing; never store or transmit clear-text passwords.
	- Expose a login endpoint that validates credentials, logs the attempt (success/failure), and returns a time-limited access token on success.
	- Use dependency-injected functions to resolve the current user from the token and check roles and permissions.
	- Enforce role-based access:
	  - Admins: can create, update, and delete products and categories, and can view/administrate all orders if required by the business.
	  - Regular users: can browse products and categories, manage their own cart, and create and view only their own orders.

5. **API Security Rules**
	- All database access MUST use safe patterns (ORM or parameterized queries) to prevent SQL injection.
	- Sensitive values (password hashes, raw JWTs, secrets) MUST never appear in responses or logs.
	- Authorization checks MUST be performed in shared dependencies or service functions to avoid duplication and omissions.
	- Any access to resources scoped to a user (cart, orders, profile) MUST verify ownership against the authenticated user ID.

6. **Error Handling**
	- Use FastAPI exception handlers to centralize error formatting where appropriate.
	- Return appropriate status codes: `200 OK` for successful reads/updates, `201 Created` for resource creation, `400 Bad Request` for validation/domain errors, `401 Unauthorized` for missing/invalid credentials, `403 Forbidden` for insufficient permissions, `404 Not Found` for missing resources, and `500 Internal Server Error` for unexpected failures.
	- Error responses MUST use a consistent JSON structure, e.g., `{ "detail": "message" }` or `{ "error": { "code": "...", "message": "..." } }`.

7. **Logging and Monitoring**
	- Log authentication attempts (without including passwords or full tokens), including success/failure and user identifiers where available.
	- Log failed validations with high-level reasons (e.g., "price must be positive") but not full raw payloads when they contain sensitive data.
	- Log key business events such as order creation and product updates with minimal, non-sensitive context (IDs, timestamps, user IDs).
	- Ensure logs are structured and compatible with production log aggregation/monitoring tools.

8. **API Documentation**
	- Rely on FastAPI's automatic OpenAPI generation.
	- Ensure each endpoint defines request models, response models, descriptions, and documented status codes.
	- Keep schema and router docstrings up to date with security behavior, especially which endpoints require authentication and which roles can access them.

9. **Example Code and Runtime Requirements**
	- Example snippets and reference implementations MUST include imports, Pydantic schema definitions, router setup, authentication dependencies, and full endpoint logic.
	- Example code MUST be runnable without modification in a minimal FastAPI application when combined with appropriate dependency wiring and configuration.
	- All code MUST include type hints and avoid using untyped `Any` except where strictly necessary and documented.

## Development Workflow and Coding Standards

1. **Coding Standards**
	- Follow Python best practices (PEP 8, clear naming, explicit imports).
	- Use type hints everywhere, including function arguments, return types, and Pydantic models.
	- Prefer small, focused functions in services and dependencies over large, monolithic handlers.
	- Document security-sensitive code paths with brief comments explaining the reasoning (e.g., password hashing, token verification, authorization checks).

2. **Modularity and Separation of Concerns**
	- Routers MUST contain only HTTP concerns (routing, status codes, dependency injection) and delegate business logic to services.
	- Services MUST encapsulate domain rules, validation beyond simple field checks, and interactions with repositories/models.
	- Schemas MUST be tailored for their purpose (input vs. output) to avoid exposing internal fields like password hashes or roles unnecessarily.

3. **Quality Gates and Reviews**
	- All changes that introduce or modify endpoints MUST be reviewed for adherence to this constitution, especially security, validation, and role-based access rules.
	- New features MUST include tests at the schema/service level where possible (e.g., validation, authorization logic, order calculations).
	- Any change that affects authentication, authorization, or error handling MUST be accompanied by a review specifically focused on security impact.

4. **Documentation and Examples**
	- Keep README or developer documentation updated with the current list of endpoints, authentication flows, and example requests/responses.
	- Maintain minimal, working code examples that demonstrate secure patterns for login, cart management, and order creation using FastAPI and Pydantic.

## Governance

- This constitution governs all backend development for the EcommerceSite FastAPI REST API and supersedes informal practices and historical patterns.
- All pull requests MUST be reviewed for compliance with framework choice, RESTful design, validation rules, authentication and authorization, security practices, error handling, logging, and documentation as specified here.
- Sensitive data exposure, missing validation, or broken role-based access control is considered a critical violation and MUST be fixed before release.
- Amendments to this constitution MUST be documented, reviewed, and approved. Changes MUST include a migration and rollout plan when they affect public API contracts, authentication flows, or security posture.
- When in doubt, favor secure, explicit, and maintainable implementations over shortcuts or premature optimizations.

**Version**: 1.0.0 | **Ratified**: 2026-03-02 | **Last Amended**: 2026-03-02
