-- Database initialization script
-- This script runs when the PostgreSQL container starts for the first time

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Create additional indexes for better performance
-- (These will be created by Alembic migrations, but can be added here for initial setup)

-- Grant permissions
GRANT ALL PRIVILEGES ON DATABASE fastapi_db TO fastapi_user;