-- ============================================================================
-- Migration 00000000000000: Required PostgreSQL Extensions
-- ============================================================================
-- Installs cryptographic and UUID helpers in the `extensions` schema so they
-- are cleanly separated from application tables in `public`.
-- ============================================================================

CREATE SCHEMA IF NOT EXISTS extensions;

CREATE EXTENSION IF NOT EXISTS "pgcrypto" WITH SCHEMA extensions;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp" WITH SCHEMA extensions;
