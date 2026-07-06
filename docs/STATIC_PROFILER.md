# Static Profiler & Code Smell Detection Feature

The **Static Profiler Integration** in AGSA serves as the first-stage pipeline. Its objective is to scan source code repositories deterministically to detect "energy smells" before invoking LLMs. This helps control inference latency and avoids unnecessary CPU cycles.

---

## Key Capabilities
1. **SonarQube / ecoCode Integration**
   - Parses SonarQube JSON issue exports.
   - Filters findings using tags like `green-it`, `energy-efficiency`, or `ecocode`.
   - Maps standard rules to line numbers, file paths, and descriptions.

2. **Deterministic Fallback Scanner**
   - In the absence of an external ecoCode JSON file, the parser falls back to a regex-based parser built for PHP and Python source files.
   - Dynamic checks find structures that waste energy:
     - **Nested Loops** (`EXCESSIVE_NESTED_LOOP`): Scans for three or more levels of loops.
     - **Database Queries in Loops** (`N_PLUS_ONE_QUERY`): Finds database queries or ORM queries inside loop bodies, preventing database transaction bottlenecks and networking overhead.

---

## PHP Analysis Patterns
- **Nested Loops**: Parses loops block-by-block and keeps track of active curly braces.
- **N+1 queries**: Matches syntax like:
  - `DB::table(...)`
  - `$this->db->query(...)`
  - Eloquent builders like `->where()`, `->get()`, `->first()`.

## Python Analysis Patterns
- **Nested Loops**: Tracks nested indentations relative to active loop definitions.
- **N+1 queries**: Matches standard DB patterns:
  - Django ORM: `.objects.filter()`, `.objects.all()`
  - SQLAlchemy: `session.query()`, `execute()`
