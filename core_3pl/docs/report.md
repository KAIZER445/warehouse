# 3PL Core System: Audit & Bug Report

## 1. Overview
The codebase implements Hexagonal Architecture (Domain Entities, Ports, Services, Repositories, Adapters). The foundation for `users`, `capacity`, and the `lease` quote/activation flow is established.

---

## 2. Fixed Issues
- **App Registry (`config/settings.py`)**: Registered `lease` and `inventory` in `INSTALLED_APPS`. Django system check passes cleanly.
- **Allowed Hosts (`config/settings.py`)**: Updated `ALLOWED_HOSTS = ['*']` to enable API client and test execution.
- **Quote Creation Typo (`lease/core/domain/entity.py`)**: Fixed `toal_volume` typo to `total_volume` in `calculate_total_volume`.
- **Capacity Save Bug (`capacity/adapters/driven/mappers.py`)**: Fixed `id = id` (built-in function) to `id = row.id`, ensuring updates persist to the database.
- **Capacity Operation Case Mismatch (`capacity/core/domain/entities.py`)**: Normalized `operation` (`.upper()`), supporting both lowercase `"addition"` and uppercase `"ADDITION"`.
- **Port Shadowing (`lease/core/domain/ports.py`)**: Renamed port to `LeasePort` (aliasing `Lease`) to prevent shadowing the `Lease` domain entity.
- **Lease Activation 404 Handler (`lease/adapters/driving/views.py`)**: Added `LookupError` catch returning HTTP 404 instead of unhandled 500 when lease is not found.
- **Decimal Unit Consistency (`capacity/models.py`, `entities.py`, `serializers.py`, `enum.py`)**: Replaced integers with `DecimalField(max_digits=14, decimal_places=5)` across `Capacity` model, entity methods, and DRF serializer. Ensured `Dimensions.volume` returns `Decimal`.
- **Capacity Migration Reset & Schema Sync**: Cleaned up the divergent `capacity_warehouse` table and migrated to `capacity_capacity` matching model `Capacity`.
- **Tenant Deactivation Active Lease Guard (`users/adapters/driven/repositories/tenant.py`)**: Wired `count_active_leases` to query `LeaseModel` for `ACTIVE` status leases. Tenants with active leases now correctly raise `ValueError` and cannot be deactivated (returns HTTP 409).
- **Documentation Aligned (`docs/tenantFlow.md`)**: Updated docs to reflect the 3x space upper bound (`selected_space <= 3 * minimum_required_space`) and flexible term selection (1 to 36 months).
- **Migrations Applied**: Generated and applied initial migrations for `capacity`, `lease`, `inventory`, and `logs`.
- **Capacity Seeder Command (`capacity/management/commands/seed_capacity.py`)**: Implemented management command to initialize default warehouse capacity.
- **Automated Test Coverage**: Added test suites in `users/tests.py`, `capacity/tests.py`, and `lease/tests.py` verifying all 13 endpoint scenarios.
- **Tenant HMAC Model Migration (`users/migrations/0002_tenant_base_url_tenant_encrypted_secret.py`)**: Generated and applied migration to add `base_url` and `encrypted_secret` fields to `Tenant` model in PostgreSQL.
- **Tenant Entity & Ports Synchronization (`users/core/domain/entities/tenant.py`, `ports/tenant.py`)**: Updated `Tenant` entity constructor and `TenantPort.create` signature to accept `base_url` and `encrypted_secret`, matching `TenantRepository.create` and `mappers/tenant.py`.
- **User Service Registration Flow (`users/core/application/services/user.py`)**: Updated `UserService.register` to propagate `base_url` and `encrypted_secret` from profile data into `TenantRepository.create`.
- **Tenant Serializer Updates (`users/adapters/driving/serializers/tenant.py`)**: Updated `TenantGetSerializer` to include `base_url` (while keeping sensitive `encrypted_secret` hidden).
- **Test Suite Updates (`users/tests.py`, `lease/tests.py`)**: Updated tenant registration test payloads to supply required `base_url` and `encrypted_secret` fields, and added tenant listing test asserting `base_url` output without secret leakage.
- **Mock Storefront App Registry & Migration (`mock_storefront/config/settings.py`)**: Registered `inventory` in `INSTALLED_APPS` and updated `ALLOWED_HOSTS = ['*']`, then generated and applied initial migrations for `mock_storefront/inventory`.
- **Storefront Webhook & HMAC Signal (`lease/signals.py`)**: Fixed tenant lookup from `.get()` (raises `DoesNotExist`) to `.filter(id=lease.tenant_id).first()` with a `None` guard so a missing tenant logs a message instead of crashing the signal handler. Added `ready()` import in `lease/apps.py` to register the `@receiver` via the standard Django pattern. Verified: `lease_activated.send()` fires via `transaction.on_commit` in `services.py`; secret decryption, `sort_keys=True, separators=(",",":")` JSON serialization, HMAC tag, POST to `https://{base_url}/inventory/posts`, and `response.status_code` attribute usage are all correct. Storefront view in `mock_storefront/inventory/views.py` rebuilds the HMAC tag identically and the payload shape matches `InventoryPayloadSerializer`. Offline HMAC round-trip test confirms tags match and tampered payloads are rejected. *Note:* Full end-to-end smoke test requires PostgreSQL and a running storefront; the `https://` scheme in the webhook URL will block connection to a local `http://` dev server — this is expected and should not be changed in production code.
- **Capacity Verification & Allocation in Lease Activation (`lease/core/application/services.py`)**: Connected `CapacityService` into `LeaseService.activate_lease`. Activation now invokes `capacity_service.update_allocated_space(selected_space, Operators.ADDITION)`, which validates availability against total capacity (raising `ValueError` if capacity is exceeded) and updates `current_allocated_space` atomically within the same database transaction.

---

## 3. Remaining Tasks & Notes

### In-Progress (User Owned)
*(No items currently in progress.)*

### Critical / Functional
*(No items currently in critical state.)*

### Deferred Business Rules
1. **Box Weight Limits**:
   - *Note:* Weight limits per box (`BoxSize`) and book total weight restrictions will be implemented in a future update.

### Missing Features & Hardening
1. **Concurrency Control**: No `select_for_update()` lock when checking and updating warehouse capacity during activation.
2. **Public Ops Registration**: Anyone can register with `role: "ops"` at `/user/register/` without admin permissions.
3. **Lease Lifecycle Endpoints**: Expiry background task (releasing space) and cancellation endpoint are unwritten.
