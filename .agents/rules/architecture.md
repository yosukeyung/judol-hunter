# Project Architecture

This project follows a **layered architecture** with strict unidirectional data flow and separation of concerns:

```text
entrypoint (controller) -> service -> repository (persistence data store) / gateway (external services)
```

Follow these guidelines whenever designing, adding, or refactoring modules in this workspace:

## Layer Responsibilities

- **Entrypoint / Controller (`entrypoint/`)**:
  - Handles external triggers such as CLI scripts, queue workers, and pipeline runners.
  - Parses inputs/configuration, invokes the appropriate service, and handles top-level error reporting or output formatting.
  - Must **not** contain business logic or directly access persistence stores or external service clients.

- **Service (`core/service/`)**:
  - Owns business logic, domain rules, use-case orchestration, and transaction boundaries.
  - Coordinates data flow between repositories and gateways using domain entities and models (`core/entity/`, `core/model/`, `core/enum/`).
  - Must **not** depend on `entrypoint/` or transport/CLI concerns.

- **Repository (`core/repository/`)**:
  - Abstracts persistence data stores (databases, caches, message queues) using implementations from `infrastructure/` (e.g., `infrastructure/db/`, `infrastructure/queue/`).
  - Responsible solely for data access, querying, persistence, and mapping between storage records and domain entities/models.
  - Must **not** contain business logic or call services or entrypoints.

- **Gateway (`core/gateway/`)**:
  - Abstracts communication with external services, APIs, and third-party systems (LLMs, HTTP clients, web crawlers/scrapers) using implementations from `infrastructure/` (e.g., `infrastructure/ai/`, `infrastructure/http/`, `infrastructure/scraper/`).
  - Translates external protocols and payloads to and from internal domain models.
  - Must **not** contain business logic or call services or entrypoints.

- **Infrastructure (`infrastructure/`)**:
  - Provides low-level technical clients, drivers, and adapters (database engines, Redis/queue clients, HTTP clients, AI orchestrators, scrapers).
  - Called by `core/repository/` or `core/gateway/`—never directly by `entrypoint/` or `core/service/`.

## Dependency & Data Flow Rules

- **Strict Top-Down Flow**: Calls must flow strictly from `entrypoint -> service -> repository / gateway -> infrastructure`.
- **No Layer Skipping**: Entrypoints must not bypass services to call repositories, gateways, or infrastructure directly; services must not bypass repositories or gateways to call `infrastructure/` directly.
- **No Reverse Dependencies**: Lower layers (`repository`, `gateway`, `infrastructure`) must never import or call higher layers (`service`, `entrypoint`).
- **No Cross-Sibling Coupling**: Repositories and gateways should not depend on each other; coordinate multi-step workflows across them in the `service` layer.
- **Dependency Inversion**: Keep `core/` decoupled from concrete `infrastructure/` implementations via abstract base classes or protocols, wiring concrete implementations at the composition root (`core/config/` or `entrypoint/`).

## Naming Conventions

- **Service Classes**: Always suffix service layer classes with `Service` (e.g., `WebsiteAnalysisService`).
- **Repository Classes**: Always suffix repository layer classes with `Repository` (e.g., `WebsiteRepository`).

