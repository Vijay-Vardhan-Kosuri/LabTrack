# Security Documentation

- **Authentication**: Email-based login with PBKDF2/Argon2 password hashing, JWT access tokens (30m) + rotating/blacklisted refresh tokens (7d), and account lockout after consecutive failures.
- **Authorization**: Independent backend enforcement on every endpoint via DRF permission classes (`IsSuperAdmin`, `IsLabAdmin`, `IsReceptionist`, `IsPhlebotomist`, `IsLabTechnician`, `IsPathologist`, `IsAccountant`, `IsInventoryManager`, `IsPatient`, `IsLabStaff`).
- **Data Isolation**: Multi-laboratory isolation via `LaboratoryMembership`; patients restricted to their own records and released reports.
- **Auditability**: Append-only `AuditLog` and `SampleTrackingEvent` models prevent `save()` updates and `delete()` calls.
- **Input & Transport Security**: Zod + DRF serializer validation, parameterized ORM queries (SQLi prevention), CORS origin allowlists, and Nginx security headers (`X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy`).
