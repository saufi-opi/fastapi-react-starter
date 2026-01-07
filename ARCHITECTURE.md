# Architectural Specification: Modular Monolith (FastAPI)

This documentation outlines the **Modular Monolith** architectural style for a FastAPI project, organized by **business subdomains**.

---

## 1. Style Overview

The system follows a **domain-partitioned** approach, where the codebase is divided into **vertical slices based on business functionality**, not technical layers.

Although the application is deployed as a **single unit (monolith)**, it is internally structured to ensure:

- High **modularity**
- Clear **ownership boundaries**
- Strong **encapsulation**

This allows the system to scale in complexity without devolving into a tightly coupled codebase.

---

## 2. Standard Module Folder Structure

Each module (business subdomain) is a **self-contained unit**.  
Technical layers are considered **internal implementation details** of the module.

```text
app/
├── main.py                     # Monolithic entry point and router inclusion
├── [subdomain_name]/           # e.g., order, inventory, payment
│   ├── api.py                  # PUBLIC INTERFACE: Shield for internal logic
│   ├── deps.py                 # Module-specific dependencies
│   ├── presentation/           # Technical Layer: User interaction
│   │   ├── router.py           # FastAPI APIRouter definitions
│   │   └── schemas.py          # Pydantic DTOs (Data Transfer Objects)
│   ├── workflow/               # Technical Layer: Business Rules
│   │   ├── service.py          # Core domain logic and activities
│   │   └── [logic]_helper.py   # Descriptive domain-specific helpers
│   └── persistence/            # Technical Layer: Data Access
│       └── models.py           # ORM Entities (Owns its specific tables)
```

---

## 3. Component Responsibilities

### Public API (`api.py`)

- Acts as the **gateway** for inter-module communication
- Enforces module boundaries
- **Only file allowed to be imported by other modules**
- Other modules must **never** access workflow or persistence directly

### Presentation Layer

Responsible for handling external requests.

#### `router.py`
- Defines FastAPI routes
- Delegates work to the workflow layer

#### `schemas.py`
- Defines request/response contracts
- Handles validation and serialization

### Workflow Layer

Contains the business rules and orchestration logic.

- Implements domain-specific behavior
- Coordinates validation, persistence, and integration calls
- **Free of HTTP or database-specific concerns**

### Persistence Layer

Responsible for data storage and retrieval.

- Owns its tables or schema
- Maps ORM entities to the relational database
- **Must not query tables owned by other modules**

### Logic Helpers (Utils)

> [!WARNING]
> Avoid generic `utils.py` files.

Instead:
- Use descriptive, domain-specific helper names
- Keep helpers tightly scoped to a single responsibility

This prevents the "Entity Trap" and accidental cross-domain coupling.

---

## 4. Inter-Module Integration Rules

### Strict Boundaries

| ❌ Forbidden | Description |
|-------------|-------------|
| Direct SQL joins across modules | Modules must not join tables from other domains |
| Importing another module's internal layers | Only `api.py` may be imported |

### Allowed Integration Patterns

#### ID References

Modules may store **foreign IDs only**.

**Example:**
- `Order` stores `customer_id`
- Does **NOT** join or query the `Customer` table directly

#### Data Retrieval

To retrieve data from another domain:

1. Call the target module's **Public API** (`api.py`)

This enforces:
- Explicit dependencies
- Clear ownership
- Safe refactoring

---

## 5. Architectural Analogy

### 🍱 Bento Box Architecture

The system is like a bento box:

| Concept | Analogy |
|---------|---------|
| The box is delivered as one unit | → Monolith |
| Each compartment is isolated | → Module |
| Food does not touch unless intentionally moved | → Public API |

> [!TIP]
> The sushi never touches the ginger unless explicitly passed through the divider.

---

## 6. Key Benefits

- ✅ Clear ownership per domain
- ✅ Easier testing and SIT
- ✅ Safer refactoring
- ✅ Smooth evolution toward event-driven or microservices (if needed)

---

## 7. Summary

This **Modular Monolith** architecture combines the operational simplicity of a monolith with the discipline of modular design, making it ideal for:

- Small to mid-sized teams
- FastAPI backends
- Systems expected to grow in complexity

---
