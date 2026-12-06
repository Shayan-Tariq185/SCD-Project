# Record B - Shared contracts, separate data ownership

Submission summary of the detailed ADRs; human acceptance is not fabricated.

**Status:** Shared contracts and separate migration histories implemented; full runtime isolation needs acceptance evidence.

**Context:** Two members build many independently deployable modules; copied schemas and competing migrations drift.

**Options:** Duplicate JSON structures; one monolithic shared database writer; packaged typed contracts with separate app/knowledge owners.

**Decision:** Keep Pydantic records and generated JSON Schema in contracts/. Separate application and KB migration histories, credentials and APIs.

**Why:** Contract validation catches incompatible payloads while clear ownership prevents two modules from changing the same tables.

**Cost:** Interface coordination, schema versioning and explicit integration tests. File presence alone does not prove least-privilege runtime isolation.

**AI use:** AI drafted contracts and integration checks; partner acceptance is not inferred from a merge or a generated schema.

**References:** docs/decisions/002-contracts.md; contracts/; services/profile/migrations/; services/kb/migrations/.
