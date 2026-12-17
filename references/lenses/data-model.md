# Lens: Data model (prefix DAT)

Question to answer: **Does the data model represent the domain faithfully, enforce its rules where they cannot be bypassed, and make invalid states hard or impossible to represent?**

"Data model" means every schema in the project: relational tables and migrations, ORM models, document schemas, domain types and classes, API request/response contracts, configuration schemas, file formats, and semantic models (RDF/OWL ontologies, SHACL shapes) if present.

## Covered by other lenses — do not investigate
- Whether access control is *enforced* (authorization checks, row-level security policies working) → security (SEC). Whether the model *carries* what enforcement needs (tenant keys, ownership) is yours.
- Module structure of the code around the model → architecture (ARC).
- Database engine and ORM choice → stack (STK).

## Method

1. **Extract the model.** Gather DDL or migrations, ORM models, type definitions, API schemas (OpenAPI, JSON Schema, Pydantic, TypeScript types) and file-format specs. List the core entities and how they relate. If there are several representations of the same entity (database table, ORM class, API schema, frontend type), note them all.
2. **List the invariants.** For each core entity, write down the rules that must always hold, from the brief, docs, validation code and domain knowledge: required fields, allowed combinations, ranges, units, uniqueness, lifecycle (which states can follow which).
3. **Find where each invariant is enforced.** Database constraint (NOT NULL, CHECK, UNIQUE, FOREIGN KEY, exclusion), type system, constructor or factory, validation layer, UI only, or nowhere. List every *write path* (API, admin interface, import scripts, migrations, background jobs, direct SQL) and check whether each one goes through the enforcement. An invariant enforced only in the web form is not enforced.
4. **Try to construct an invalid state** on paper — or in a scratch database if the brief allows running code — through a real write path. A successful construction is strong evidence (confidence 90+).

## What to look for

- **Illegal states are representable.** Several booleans or nullable columns whose combinations include nonsense (`is_active=false, is_deleted=false, status='archived'`); a status enum where some fields are only meaningful in some states; optional fields everywhere in domain types. Remedies: a sum type or tagged union, separate tables per state or subtype, CHECK constraints, state-machine transitions in one place.
- **Validation instead of parsing.** Raw input is checked and then passed on as the same loose type, so every consumer re-checks or trusts blindly. Better: parse once at the boundary into a type that can only hold valid values.
- **God tables or entities.** Very wide tables mixing unrelated concerns, many sparse nullable columns, a `type` discriminator with columns used by only one type, entity–attribute–value designs used where the schema is actually known.
- **Normalization in the wrong direction.** Redundant copies that can disagree (update anomalies) without a stated reason; or over-normalization that makes common queries painful with no integrity benefit. Deliberate, documented denormalization is fine.
- **Leaky abstractions.** Persistence models serialized straight into API responses or UI state; database-specific types or internal IDs leaking into the domain or the public API; the API contract changing whenever a column changes.
- **Identity and keys.** Natural keys that are not actually stable or unique in the domain; missing uniqueness on what the domain considers unique; IDs reused or generated client-side without collision handling.
- **Time, units and provenance.** Timezone-naive timestamps; units implied by column names or absent (critical for scientific, engineering and measurement data); measurements without quality flags, source or method when the domain needs them; no record of when or by whom something changed when the domain requires history.
- **History and deletion.** Updates that overwrite history the domain needs; soft deletion applied inconsistently (some queries forget the filter).
- **Schema evolution.** Migrations that exist, run in order, and match what the ORM or code expects; schema drift between representations; unversioned file or API formats that will need to change.
- **Multi-tenancy in the model.** Tenant or owner keys missing from tables that need them, or present but not part of the relevant uniqueness constraints.

## Do not flag
- Naming conventions, unless inconsistency causes bugs.
- Denormalization or flexible schemas that the brief or an ADR justifies.
- Theoretical normal-form violations with no realistic anomaly in this domain.

## Severity anchors
- critical: a reachable write path that corrupts or silently loses data the brief calls authoritative.
- high: an important invariant enforced nowhere or only in the UI; representations that have already drifted apart.
- medium: illegal states representable but not yet produced by any known path; timezone-naive timestamps in a single-timezone deployment that the brief expects to grow.
- low: a missing CHECK constraint duplicating a well-guarded application check.

## References to cite
Yaron Minsky, "make illegal states unrepresentable" ("Effective ML" talk, 2010; Jane Street blog, 2011); Alexis King, "Parse, don't validate" (2019); William Kent, "A Simple Guide to Five Normal Forms in Relational Database Theory" (CACM, 1983); Eric Evans, *Domain-Driven Design* (aggregates and invariants). Use database constraints, schema tests or property-based tests as `regression_guard` where possible.
