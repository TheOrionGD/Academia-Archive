# API Documentation — Worldekov Ecosphere

This reference inventories routes found in the current source tree. It is not a guarantee that every route is deployed, reachable, or production-ready. Request/response details are strongest where DTO/Pydantic models are explicit; several Spring and Next.js handlers use generic or untyped payloads.

## API surfaces and base URLs

| Surface | Local development base | Path convention |
|---|---|---|
| Next.js route handlers | `http://localhost:3000` | `/api/...` |
| Spring Boot gateway | `http://localhost:8080` (service example) | `/api/v1/...` |
| FastAPI ML gateway | `http://localhost:8000` (service example) | `/api/v1/...`; root health is `/health` |

Use the configured service URL for a deployment. Hosted URL defaults in code are not verified availability.

## Common request headers

| Header | Used by | Notes |
|---|---|---|
| `Content-Type: application/json` | JSON request bodies | Multipart OCR/evidence requests use `multipart/form-data`. |
| `Authorization: Bearer <token>` | Spring gateway and client API helper | Spring parses JWT-related claims; current login does not verify passwords. |
| `X-Internal-Service-Key: <local-secret>` | Protected FastAPI routes and Spring proxy | Must match service configuration. Never put a real key in this file. |

## Authentication and authorization

### Spring gateway

Spring Security permits these routes without authentication:

- `POST /api/v1/auth/send-otp`
- `POST /api/v1/auth/verify-otp`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/sync-user`
- `/api/v1/region/states/*/households` (both GET and POST match the configured path rule)
- `/actuator/**`, `/v3/api-docs/**`, and Swagger UI paths

Other routes require an authenticated request under `SecurityConfig`. Method-level role checks are applied selectively; they are not uniform across every controller. Check the controller annotation before relying on a role restriction.

### FastAPI ML gateway

- `GET /health` and `GET /api/v1/health` are not protected by the internal-key dependency.
- `/api/v1/dept/substation/*` is mounted outside the protected router.
- Other routes under `/api/v1` use `X-Internal-Service-Key`.

### Next.js route handlers

The Next.js middleware explicitly skips `/api` routes. Each handler must enforce its own authentication/authorization. The route inventory below does not imply a shared access-control layer.

**Security warning:** Current client and Spring login paths do not verify submitted passwords. Do not use the current system for real accounts or sensitive data. See [SECURITY.md](SECURITY.md).

## Spring Boot gateway endpoints

All paths below are under `/api/v1`. Unless noted, request bodies are absent for GET/DELETE; response types are described at the controller level. Error bodies are not normalized across all controllers.

### Authentication — `/auth`

| Method | Path | Request | Response / notes |
|---|---|---|---|
| POST | `/auth/send-otp` | `SendOtpRequest`: `email`, optional `name`, `purpose` | Service response; implementation logs generated OTP instead of proving production delivery |
| POST | `/auth/verify-otp` | `VerifyOtpRequest`: `email`, `code` | Verification response with token on accepted OTP |
| POST | `/auth/login` | `LoginRequest`: `email`, `pass`, `role` | Login response; `pass` is not checked by current service |
| POST | `/auth/sync-user` | `SyncUserRequest` | Sync response; model fields are in `auth/SyncUserRequest.java` |
| GET | `/auth/me` | Bearer token | User DTO from authenticated principal |

### Common activity and notifications — root `/api/v1`

| Method | Path | Request | Response |
|---|---|---|---|
| GET | `/activity` | None | `List<ActivityHistoryItem>` for principal tenant |
| POST | `/activity` | `ActivityHistoryItem` JSON | Created/returned activity-history item |
| GET | `/notifications` | None | `List<Notification>` for principal tenant |
| PATCH | `/notifications/{id}/read` | Path `id` | `{ "success": boolean }` |
| POST | `/notifications/mark-all-read` | None | `{ "success": boolean }` |
| POST | `/notifications` | `Notification` JSON | Returned notification |
| GET | `/notifications/stream` | Authenticated request | Server-sent event stream |

### User — `/user`

| Method | Path | Request | Response |
|---|---|---|---|
| GET | `/user/dashboard` | None | Dashboard object |
| GET / PUT | `/user/digital-twin` | PUT: `DigitalTwinHouse` | Household model/object |
| GET | `/user/devices` | None | Device response |
| GET | `/user/reports` | None | `List<UserReport>` |
| GET | `/user/rewards` | None | `List<RewardItem>` |
| GET | `/user/history` | None | `List<ActivityLog>` |
| GET / PUT | `/user/goals` | PUT: `List<UserGoal>` | `List<UserGoal>` |
| GET | `/user/forecast` | Servlet request forwarded to ML proxy | Proxied response |
| GET | `/user/optimization-actions` | Servlet request forwarded to ML proxy | Proxied response |
| GET | `/user/anomaly-trends` | Servlet request forwarded to ML proxy | Proxied response |

### Student — `/student`

| Method | Path | Request | Response |
|---|---|---|---|
| POST | `/student/register` | `StudentRegistrationRequest` | `RegistrationResponse` |
| GET | `/student/dashboard` | None | Student dashboard object |
| GET / PUT | `/student/digital-twin` | PUT: `DigitalTwinDorm` | Digital twin model |
| GET | `/student/academic-projects` | None | `List<AcademicProject>` |
| GET | `/student/challenges` | None | `List<GeofencedChallenge>` |
| GET | `/student/community` | None | Community model |
| GET | `/student/rewards` | None | `List<RewardItem>` |
| GET | `/student/history` | None | `List<ActivityLog>` |
| GET | `/student/forecast` | Servlet request forwarded to ML proxy | Proxied response |
| GET | `/student/optimization-actions` | Servlet request forwarded to ML proxy | Proxied response |
| GET | `/student/anomaly-trends` | Servlet request forwarded to ML proxy | Proxied response |

### Department — `/dept`

| Method | Path | Request | Response |
|---|---|---|---|
| GET | `/dept/dashboard` | None | Department dashboard object |
| GET | `/dept/verification-queue` | None | `List<VerificationItem>` |
| POST | `/dept/verification-queue/{id}/process` | `ActionRequest` (`action`, `reason`, `notes`) | Operation-specific response |
| GET | `/dept/escalations` | None | `List<EscalationCase>` |
| POST | `/dept/escalations/{id}/resolve` | `ActionRequest` | `EscalationCase` |
| GET / POST | `/dept/members` | POST: `DeptMember` | `List<DeptMember>` / returned member |
| DELETE | `/dept/members/{id}` | Path `id` | Operation-specific response |
| GET | `/dept/students` | None | `List<StudentRegistryRecord>` |
| GET | `/dept/onboarding-requests` | None | `List<OnboardingRequest>` |
| POST | `/dept/onboarding-requests/{id}/process` | `ActionRequest` | Operation-specific response |
| GET | `/dept/challenge-templates` | None | `List<DeptChallengeTemplate>` |
| GET | `/dept/audit-logs` | None | `List<DeptAuditLog>` |
| GET | `/dept/sub-cohorts` | None | `List<SubCohort>` |
| GET / PUT | `/dept/trigger-settings` | PUT: `DeptTriggerSettings` | Trigger settings |
| POST | `/dept/evidence/upload` | Multipart field `file` | Upload response; object storage configuration required |

### Institution — `/institution`

| Method | Path | Request | Response |
|---|---|---|---|
| GET | `/institution/dashboard` | None | Dashboard metrics |
| GET / POST | `/institution/departments` | POST: `InstitutionDepartmentRecord` | List / created record |
| GET | `/institution/challenges` | None | `List<InstitutionChallenge>` |
| GET / POST | `/institution/geofence` | POST: `GeofencePolygon` | List / returned polygon |
| GET | `/institution/reports` | None | `List<InstitutionReport>` |
| GET | `/institution/reports/download` | None | PDF bytes |
| GET | `/institution/analytics` | None | Analytics object |
| GET | `/institution/settings` | None | `InstitutionSettings` |
| GET | `/institution/escalation-resolutions` | None | List of resolutions |
| GET | `/institution/challenge-approvals` | None | List of approval items |
| GET | `/institution/executive-report-schedules` | None | List of schedules |
| GET | `/institution/onboarding-funnel` | None | List of funnel steps |
| GET | `/institution/accepted-domains` | None | `List<String>` |
| GET | `/institution/milp-scenarios` | Request forwarded to ML proxy | Proxied response |
| GET | `/institution/xgboost-kpi-suggestions` | Request forwarded to ML proxy | Proxied response |
| GET | `/institution/anomaly-trends` | Request forwarded to ML proxy | Proxied response |

### Region — `/region`

| Method | Path | Request | Response |
|---|---|---|---|
| GET / POST | `/region/institutions` | POST: `InstitutionRecord` | List / saved record |
| GET | `/region/states/{stateId}/institutions` | Path `stateId` | Institution list |
| PUT | `/region/institutions/{id}/status` | JSON map containing `status` | `InstitutionRecord` |
| PATCH | `/region/institutions/{id}/support-flag` | `SupportFlagRequest` | `InstitutionRecord` |
| GET / POST | `/region/states/{stateId}/households` | POST: `HouseholdRecord`; `stateId` set by server | GET aggregate list; POST redacted `HouseholdAggregateRecord` |
| GET | `/region/states/{stateId}/aggregate` | Path `stateId` | `StateAggregateResult` |
| GET | `/region/tenant-requests` | None | `List<TenantRequest>` |
| POST | `/region/tenant-requests/{requestId}/approve` | Path `requestId` | `TenantRequest` |
| POST | `/region/tenant-requests/{requestId}/reject` | Path `requestId` | `TenantRequest` |
| GET / POST | `/region/challenge-templates` | POST: `SharedChallengeTemplate` | List / saved template |
| GET | `/region/domains` | None | `List<DomainOversightRecord>` |
| GET | `/region/support-tickets` | None | `List<SupportTicket>` |
| POST | `/region/support-tickets/{ticketId}/recommendations` | JSON map containing `recommendation` | `SupportTicket` |
| GET / PUT | `/region/policy-config` | PUT: `RegionalPolicyConfig` | Policy config |
| GET | `/region/growth-trend` | None | `List<GrowthTrendDataPoint>` |
| GET | `/region/benchmarks` | None | `List<RegionalBenchmark>` |

The controller applies `ROLE_REGION_ADMIN` checks to selected methods, not uniformly to all routes.

### Audit, administration, MLOps, and tenant privacy

| Prefix | Methods and paths |
|---|---|
| `/audit` | `GET /overview`, `/logs`, `/requests`, `/domains`, `/data-flow`, `/tenant-history`, `/export-config`, `/settings`, `/model-cards`, `/fairness-reports` |
| `/admin` | `GET /tenant-requests`, `/rbac-schema`, `/database-status`, `/audit-logs`, `/access-grants`, `/feature-flags`, `/rate-limits`, `/broadcasts`, `/telemetry`, `/domains` |
| `/mlops` | `GET /models`, `/llm-gateway/routing-rules`, `/milp-weights`, `/alert-rules`, `/fastapi-config`, `/retrain-schedule`, `/labeled-batches`, `/canary-deployments`, `/pipeline-nodes`, `/experiments`, `/registry-diff`, `/llm-gateway/config`; `PUT /milp-weights`, `/fastapi-config`, `/retrain-schedule` |
| `/tenant-privacy` | `GET /check?tenantId=...`; `POST /verify-access` with `VerifyAccessRequest` |

All paths in this table are under `/api/v1`. The admin controller has a class-level `PLATFORM_ADMIN` check. Audit/MLOps/tenant privacy access depends on Spring's global authentication and route-specific annotations/proxy behavior; inspect the controller before relying on role restrictions. Many MLOps controller responses are proxied as strings.

## FastAPI ML gateway endpoints

All routes below are under `/api/v1` except the root `/health`. The health route is public. The `/dept/substation/*` routes are mounted outside the internal-key-protected router; the remaining listed API routers require `X-Internal-Service-Key`.

| Method | Full path | Request | Response / implementation note |
|---|---|---|---|
| GET | `/health` | None | `{"status":"ok","service":"ml-gateway"}` |
| GET | `/api/v1/health` | None | `{"status":"ok","service":"ml-gateway"}` |
| GET | `/api/v1/dept/substation/telemetry?department_id=...` | Optional query `department_id` | Telemetry response generated from code-defined example feeder readings with jitter |
| POST | `/api/v1/dept/substation/iot-command` | `IoTDeviceCommand` | Acknowledgement-shaped response; no physical device integration is established |
| POST | `/api/v1/user/forecast`, `/api/v1/student/forecast` | `MLPayloadRequest` | `MLResponse`; requires at least seven history items; predicts 30 days |
| POST | `/api/v1/user/anomaly-trends`, `/api/v1/student/anomaly-trends` | `MLPayloadRequest` | `MLResponse`; requires at least seven history items |
| POST | `/api/v1/user/optimization-actions`, `/api/v1/student/optimization-actions` | `OptimizationRequest` | List of `OptimizationAction` |
| POST | `/api/v1/institution/milp-scenarios` | `InstitutionOptimizationRequest` | List of `OptimizationAction` |
| POST | `/api/v1/ocr/extract` | Multipart `file` upload | Extracted text or HTTP error; requires image and Tesseract |
| POST | `/api/v1/institution/xgboost-kpi-suggestions` | `MLPayloadRequest` (`history: ActivityLogModel[]`) | Always returns an empty list in the current endpoint implementation |
| POST | `/api/v1/institution/anomaly-trends` | `MLPayloadRequest` (`history: ActivityLogModel[]`) | Always returns an empty list in the current endpoint implementation |
| GET | `/api/v1/audit/model-cards` | None | List of model cards; source-defined/example values |
| GET | `/api/v1/audit/fairness-reports` | None | List of fairness reports; source-defined/example values |
| GET | `/api/v1/mlops/models` | None | Scans local model-store metadata |
| POST | `/api/v1/mlops/models/{model_id}/rollback` | Path `model_id` | Status/message; modifies local metadata files |
| GET / PUT | `/api/v1/mlops/milp-weights` | PUT: JSON object | GET defaults; PUT echoes supplied value |
| GET / PUT | `/api/v1/mlops/retrain-schedule` | PUT: `RetrainSchedule` | Schedule model; no scheduler execution is established |
| GET | `/api/v1/mlops/labeled-batches`, `/canary-deployments`, `/pipeline-nodes`, `/experiments`, `/registry-diff`, `/alert-rules` | None | Typed lists; current functions return empty lists |
| GET / PUT | `/api/v1/mlops/fastapi-config` | PUT: `FastApiServiceConfig` | Typed config; PUT returns supplied config |
| POST | `/api/v1/mlops/llm-gateway/query` | `LLMQueryRequest` | Incomplete: returns 503 when no key configured; configured-key path has no response implementation |
| GET | `/api/v1/mlops/llm-gateway/config` | None | In-memory `LLMConfig` |
| GET | `/api/v1/mlops/llm-gateway/routing-rules` | None | In-memory list, initially empty |

## FastAPI request and response models

### Activity and ML requests

`MLPayloadRequest` contains required `history: ActivityLogModel[]`. `ActivityLogModel` fields:

| Field | Type | Required/default |
|---|---|---|
| `id` | string or null | Optional |
| `householdId` | string or null | Optional |
| `timestamp` | datetime | Required |
| `kwhSaved` | number | Defaults to `0.0` |
| `carbonKgSaved` | number | Defaults to `0.0` |
| `savingsUSD` | number | Defaults to `0.0` |
| `ecoPointsEarned` | integer | Defaults to `0` |
| `type` | string or null | Optional |

`MLResponse` has required `status: string`, optional `message`, optional `forecast: ForecastPoint[]`, and optional `anomalies: object[]`. `ForecastPoint` declares optional `day`, `date`, `timestamp`, `isAnomaly`, and anomaly text fields, plus numeric forecast/baseline/confidence/carbon fields with defaults.

### Optimization requests

- `OptimizationRequest`: required `weights: OptimizationWeights`; `max_actions` defaults to `0`; `candidates` defaults to `[]`.
- `InstitutionOptimizationRequest`: required `weights`; `max_actions_per_household` defaults to `0`; `households` maps household IDs to candidate arrays and defaults to `{}`.
- `CandidateAction`: required `id`, `title`, `category`, and `description`; numeric score/delta fields default to `0`.
- `OptimizationWeights`: cost/carbon/comfort weights and related alias fields are numeric, default `0`.
- `OptimizationAction`: includes `id`, `title`, `category`, `rank`, `description`, `carbonDeltaKg`, `costDeltaUSD`, `ecoPointsBonus`, `easeScore`, `status`, and optional household ID fields.

### OCR and LLM requests

- OCR expects multipart form field `file`; non-image content type returns HTTP 400.
- `LLMQueryRequest`: required `prompt: string`, optional `context_data: object`.
- `LLMQueryResponse`: `response`, `provider`, `latency_ms`, and `cost_usd`; the query implementation currently does not return this model.

## Next.js route handlers

These are relative to the Next.js origin (`/api/...`). Request schemas are route-specific and not uniformly declared as shared types. Most routes return JSON; check the referenced handler for exact response fields and validation.

| Methods | Path | Query/body notes |
|---|---|---|
| GET, POST | `/api/activity` | GET query may include `userId`, `email`, `role`; POST request body handled in route |
| POST | `/api/ai/classify-sdg` | JSON includes `actionDescription`; optional `ocrText`, `locationName`, `category` |
| GET | `/api/alerts` | Query filters: `department`, `building`, `severity`, `startDate`, `endDate` |
| POST | `/api/assistant/synthesize` | JSON request; uses Mongo collections and optional LLM provider keys |
| GET, POST | `/api/audit/export` | Export configuration/records |
| GET, POST, PATCH | `/api/audit/requests` | Audit-request operations |
| POST | `/api/auth/login` | JSON email and optional role/name; password is not checked in current implementation |
| POST | `/api/auth/register` | JSON registration data; current auth flow is not production-secure |
| POST | `/api/auth/send-otp` | JSON email, optional name/purpose; development response may include an OTP hint |
| POST | `/api/auth/sync-user` | User synchronization payload |
| POST | `/api/auth/verify-otp` | OTP verification payload |
| GET | `/api/climate` | Query may include `lat`, `lon`, or `city` |
| GET | `/api/db/init` | Database initialization/status behavior; see handler |
| GET | `/api/db/status` | Mongo configuration/connectivity JSON |
| GET, POST | `/api/db/seed` | Destructive seed; resets by default |
| GET | `/api/dept/ecopoints-leaderboard` | Query may include `year`, `month`, `department` |
| GET, POST | `/api/dept/substation` | Query `departmentId`; POST command payload |
| POST | `/api/dept/verify-points` | Point verification payload |
| GET, POST | `/api/institutions` | GET optional `domain`; POST institution payload |
| GET, POST, PATCH | `/api/notifications` | GET optional `userId`; method-specific body |
| GET, POST | `/api/notifications/stream` | Notification stream/control handlers |
| POST | `/api/ocr/extract` | JSON image payload, including `imageBase64` and optional `mimeType` |
| POST | `/api/tenant-privacy/check` | Privacy/access request payload |
| GET, POST | `/api/users` | GET optional `email` and `role`; POST user payload |

## Example requests

Public FastAPI health check:

```bash
curl http://localhost:8000/health
```

Expected response:

```json
{"status":"ok","service":"ml-gateway"}
```

Optimization request (replace the placeholder with a valid local service key):

```bash
curl -X POST http://localhost:8000/api/v1/user/optimization-actions \
  -H "Content-Type: application/json" \
  -H "X-Internal-Service-Key: replace-with-local-secret" \
  -d "{\"weights\":{},\"max_actions\":2,\"candidates\":[]}"
```

With an empty candidate list, the current handler returns an empty JSON array. This demonstrates request shape only; it is not an authorization or deployment recommendation.

## Errors, status codes, and rate limits

- FastAPI request-model validation normally returns HTTP 422; internal-key rejection returns 403; OCR rejects non-image uploads with 400; some missing model-store resources return 404; LLM query reports 503 when no provider key is configured.
- Next.js route handlers commonly return `{ "error": "..." }` with route-specific status values; response consistency is not guaranteed.
- Spring controllers return typed responses and `ResponseEntity`, but no uniform error schema was found.
- Bucket4j and rate-limit configuration classes exist, but active enforcement and effective limits were not verified. Do not rely on rate limits as a security control.
- No inbound webhook endpoint was identified.

See [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md), [USER_FLOW.md](USER_FLOW.md), [SECURITY.md](SECURITY.md), and [TECH_STACK.md](TECH_STACK.md).
