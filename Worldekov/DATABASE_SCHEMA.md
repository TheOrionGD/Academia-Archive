# Database Schema — Worldekov Ecosphere

This document lists schema elements directly represented by Spring Data MongoDB entities and collection names used by Next.js route handlers. It is not a normalized or migration-backed schema. Field types below are Java declarations; MongoDB BSON representation depends on the configured driver/converters.

## Database technology and configuration

- MongoDB is accessed by the Next.js MongoDB Node driver and Spring Data MongoDB.
- The default application database name in client code is `worldekov`; Spring/ML examples use `Worldekov`. Set one explicit database name consistently for local integration.
- No Prisma schema, SQL database, migration tool, or central schema registry was found.
- See [.env.example](.env.example) for variable names and [ARCHITECTURE.md](ARCHITECTURE.md) for service boundaries.

## Java `@Document` entities

The following collection names and fields are taken from the Java `@Document` classes. Field names and declared Java types are listed; nullable/required constraints are not inferred unless explicitly noted in source.

| Collection | Entity | Declared fields (name: Java type) |
|---|---|---|
| `accessgrants` | `AccessGrant` | `id: String`, `granteeId: String`, `role: String`, `expiresAt: Date` |
| `AuditLogs` | `AuditLog` | `id: String`, `uid: String`, `userEmail: String`, `userRole: String`, `tenantId: String`, `action: String`, `resourceType: String`, `resourceId: String`, `details: String`, `createdAt: Instant` |
| `linkeddevices` | `LinkedDevice` | `id: String`, `householdId: String`, `deviceType: String`, `manufacturer: String`, `status: String`, `averageDailyKwh: Double` |
| `Households` | `DigitalTwinHouse` | `id: String`, `version: String`, `timestamp: Instant`, `note: String`, `houseSizeSqFt: Integer`, `occupants: Integer`, `homeType: String`, `appliances: List<String>`, `solarCapacityKw: Double`, `batteryCapacityKwh: Double`, `evCharger: Boolean`, `heatPump: Boolean`, `estAnnualEmissionsKg: Double`, `estMonthlySavingsUSD: Double` |
| `user_reports` | `UserReport` | `id: String`, `householdId: String`, `title: String`, `generatedAt: Instant`, `reportUrl: String`, `summary: String` |
| `user_goals` | `UserGoal` | `id: String`, `householdId: String`, `title: String`, `target: double`, `currentProgress: double`, `deadline: Instant`, `status: String` |
| `users` | `User` | `id: String`, `email: String`, `name: String`, `passwordHash: String`, `role: String`, `tenantId: String`, `departmentId: String`, `createdAt: String`, `updatedAt: String` |
| `activityhistoryitems` | `ActivityHistoryItem` | `id: String`, `tenantId: String`, `title: String`, `read: boolean` |
| `notifications` | `Notification` | `id: String`, `tenantId: String`, `title: String`, `read: boolean`, `targetRole: String`, `targetDeptId: String`, `targetHouseholdId: String` |
| `reward_items` | `RewardItem` | `id: String`, `householdId: String`, `title: String`, `description: String`, `pointsCost: int`, `redeemedAt: Instant` |
| `tenanthistoryentrys` | `TenantHistoryEntry` | `id: String`, `name: String` |
| `otps` | `OtpEntity` | `email: String`, `code: String`, `expiry: Instant` |
| `featureflags` | `FeatureFlag` | `id: String`, `name: String` |
| `rbacschemaroles` | `RBACSchemaRole` | `id: String`, `name: String` |
| `adminauditlogs` | `AdminAuditLog` | `id: String`, `name: String` |
| `systembroadcasts` | `SystemBroadcast` | `id: String`, `name: String` |
| `ratelimitrules` | `RateLimitRule` | `id: String`, `endpointPrefix: String`, `capacity: int`, `refillTokens: int`, `refillDurationSeconds: int` |
| `dataflownodes` | `DataFlowNode` | `id: String`, `name: String` |
| `auditrequests` | `AuditRequest` | `id: String`, `name: String` |
| `activity_logs` | `ActivityLog` | `id: String`, `householdId: String`, `tenantId: String`, `timestamp: Instant`, `kwhSaved: double`, `carbonKgSaved: double`, `savingsUSD: double`, `ecoPointsEarned: int`, `type: String` |
| `deptauditlogs` | `DeptAuditLog` | `id: String`, `tenantId: String`, `deptId: String`, `evidenceUrl: String`, `action: String`, `status: String` |
| `deptchallengetemplates` | `DeptChallengeTemplate` | `id: String`, `tenantId: String`, `deptId: String`, `evidenceUrl: String`, `action: String`, `status: String` |
| `deptmembers` | `DeptMember` | `id: String`, `tenantId: String`, `deptId: String`, `evidenceUrl: String`, `action: String`, `status: String` |
| `depttriggersettingss` | `DeptTriggerSettings` | `id: String`, `tenantId: String`, `deptId: String`, `evidenceUrl: String`, `action: String`, `status: String` |
| `escalationcases` | `EscalationCase` | `id: String`, `tenantId: String`, `deptId: String`, `evidenceUrl: String`, `action: String`, `status: String` |
| `onboardingrequests` | `OnboardingRequest` | `id: String`, `tenantId: String`, `deptId: String`, `evidenceUrl: String`, `action: String`, `status: String` |
| `studentregistryrecords` | `StudentRegistryRecord` | `id: String`, `tenantId: String`, `deptId: String`, `evidenceUrl: String`, `action: String`, `status: String` |
| `subcohorts` | `SubCohort` | `id: String`, `tenantId: String`, `deptId: String`, `evidenceUrl: String`, `action: String`, `status: String` |
| `verificationitems` | `VerificationItem` | `id: String`, `tenantId: String`, `deptId: String`, `evidenceUrl: String`, `action: String`, `status: String` |
| `accepteddomains` | `AcceptedDomain` | `id: String`, `tenantId: String`, `name: String` |
| `challengeapprovalitems` | `ChallengeApprovalItem` | `id: String`, `tenantId: String`, `name: String` |
| `escalationresolutions` | `EscalationResolution` | `id: String`, `tenantId: String`, `name: String` |
| `executivereportschedules` | `ExecutiveReportSchedule` | `id: String`, `tenantId: String`, `name: String` |
| `geofencepolygons` | `GeofencePolygon` | `id: String`, `tenantId: String`, `name: String`, `location: GeoJsonPolygon` |
| `institutionanalyticsdatas` | `InstitutionAnalyticsData` | `id: String`, `tenantId: String`, `name: String` |
| `institutionchallenges` | `InstitutionChallenge` | `id: String`, `tenantId: String`, `name: String` |
| `institutiondepartmentrecords` | `InstitutionDepartmentRecord` | `id: String`, `tenantId: String`, `name: String` |
| `institutionreports` | `InstitutionReport` | `id: String`, `tenantId: String`, `name: String` |
| `institutionsettingss` | `InstitutionSettings` | `id: String`, `tenantId: String`, `name: String` |
| `onboardingfunnelsteps` | `OnboardingFunnelStep` | `id: String`, `tenantId: String`, `name: String` |
| `domainoversightrecords` | `DomainOversightRecord` | `id: String`, `regionId: String`, `stateId: String`, `status: String` |
| `growthtrenddatapoints` | `GrowthTrendDataPoint` | `id: String`, `regionId: String`, `stateId: String`, `status: String` |
| `householdrecords` | `HouseholdRecord` | `id: String`, `name: String`, `email: String`, `regionId: String`, `stateId: String`, `districtId: String`, `address: String`, `registeredAt: String`, `status: String` |
| `institutionrecords` | `InstitutionRecord` | `id: String`, `regionId: String`, `stateId: String`, `status: String` |
| `regionalbenchmarks` | `RegionalBenchmark` | `id: String`, `regionId: String`, `stateId: String`, `status: String` |
| `regionalpolicyconfigs` | `RegionalPolicyConfig` | `id: String`, `regionId: String`, `stateId: String`, `status: String` |
| `sharedchallengetemplates` | `SharedChallengeTemplate` | `id: String`, `regionId: String`, `stateId: String`, `status: String` |
| `supporttickets` | `SupportTicket` | `id: String`, `regionId: String`, `stateId: String`, `status: String` |
| `tenantrequests` | `TenantRequest` | `id: String`, `regionId: String`, `stateId: String`, `institutionName: String`, `applicantName: String`, `applicantEmail: String`, `domainRequested: String`, `regionDistrict: String`, `estimatedStudents: Integer`, `accreditationDoc: String`, `status: String`, `submittedAt: String`, `notes: String`, `springBootLog: List<String>` |
| `academicprojects` | `AcademicProject` | `id: String`, `tenantId: String`, `deptId: String`, `uid: String` |
| `communitydatas` | `CommunityData` | `id: String`, `tenantId: String`, `deptId: String`, `uid: String` |
| `digitaltwindorms` | `DigitalTwinDorm` | `id: String`, `tenantId: String`, `deptId: String`, `uid: String` |
| `geofencedchallenges` | `GeofencedChallenge` | `id: String`, `tenantId: String`, `deptId: String`, `uid: String` |

Several entity classes currently expose only stub fields such as `id` and `name`, or generic copied placeholder fields. The table records the declarations as written; it does not assert a complete domain model.

## Identifiers, indexes, and constraints

- `@Id` fields define MongoDB document identifiers; most entities use a string `id`. OTP storage uses email as its identifier in the entity.
- `User.email` is marked unique; `User.tenantId` and `User.departmentId` have indexes.
- `AccessGrant.expiresAt` has a TTL index (`expireAfterSeconds = 0`).
- Both `tenantId` and `deptId` are indexed on `DeptAuditLog`, `DeptChallengeTemplate`, `DeptMember`, `DeptTriggerSettings`, `EscalationCase`, `OnboardingRequest`, `StudentRegistryRecord`, `SubCohort`, and `VerificationItem`.
- `tenantId` is indexed on `AcceptedDomain`, `ChallengeApprovalItem`, `EscalationResolution`, `ExecutiveReportSchedule`, `GeofencePolygon`, `InstitutionAnalyticsData`, `InstitutionChallenge`, `InstitutionDepartmentRecord`, `InstitutionReport`, `InstitutionSettings`, and `OnboardingFunnelStep`.
- Both `regionId` and `stateId` are indexed on `DomainOversightRecord`, `GrowthTrendDataPoint`, `HouseholdRecord`, `InstitutionRecord`, `RegionalBenchmark`, `RegionalPolicyConfig`, `SharedChallengeTemplate`, `SupportTicket`, and `TenantRequest`.
- `tenantId`, `deptId`, and `uid` are indexed on `AcademicProject`, `CommunityData`, `DigitalTwinDorm`, and `GeofencedChallenge`.
- `ActivityLog` indexes `householdId` and `tenantId`; `RewardItem`, `UserGoal`, and `UserReport` each index `householdId`.
- No comprehensive unique constraints, cross-document foreign keys, or migration-managed indexes were found.

Verify actual index creation against the target database; annotations alone are not deployment verification.

## Next.js-only collection references

Client API code also refers to collections without a corresponding Java `@Document` class in the inventory above. Names observed in route code include:

`institutions`, `departments`, `students`, `alerts`, `exportconfigs`, `carbon_inventory`, `redactedauditlogs`, `student_ecopoints_leaderboard`, and `points_audit_logs`.

These are collection references, not verified canonical schemas. The `db/seed` route includes example documents for multiple collections; values are synthetic and should be treated as seed data.

## Relationships and validation

Fields such as `tenantId`, `departmentId`, `deptId`, `householdId`, `regionId`, and `stateId` are scalar references represented in entity classes. MongoDB does not enforce relational foreign keys for these values. Application-level ownership checks and validation are inconsistent and require testing.

Python request schemas are documented in [API_DOCUMENTATION.md](API_DOCUMENTATION.md); those are API payload models, not MongoDB persistence schemas.

## Data lifecycle, migrations, and seed data

- The Spring repositories persist and retrieve MongoDB documents in selected controller/service paths.
- Next.js route handlers also read/write MongoDB directly.
- There is no migration framework or canonical schema versioning process in the current tree.
- The Next.js `/api/db/seed` route uses `reset = body.reset !== false`, deletes documents in the configured seed collections when reset is true, and inserts sample values.
- A separate `WorldekovCLIENT/scripts/seed_database.js` script also exists. Review it before execution.
- No deletion/retention policy is consistently defined in the repository.

## Safe example record

The shape below is illustrative and uses non-personal placeholder values. Fields are taken from `User`; it does not imply that login is secure.

```json
{
  "id": "usr_example_001",
  "email": "example@example.invalid",
  "name": "Example User",
  "passwordHash": "<hash-placeholder>",
  "role": "user",
  "tenantId": "tenant_example",
  "departmentId": null,
  "createdAt": "2026-01-01T00:00:00Z",
  "updatedAt": "2026-01-01T00:00:00Z"
}
```

See [README.md](README.md), [ARCHITECTURE.md](ARCHITECTURE.md), [API_DOCUMENTATION.md](API_DOCUMENTATION.md), and [SECURITY.md](SECURITY.md).
