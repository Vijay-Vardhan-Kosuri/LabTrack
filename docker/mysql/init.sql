-- LabTrack MySQL Initialization
-- This script runs on first container start to configure the database.

CREATE DATABASE IF NOT EXISTS labtrack_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS labtrack_test CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Grant permissions (user created by Docker environment variables)
GRANT ALL PRIVILEGES ON labtrack_db.* TO 'labtrack_user'@'%';
GRANT ALL PRIVILEGES ON labtrack_test.* TO 'labtrack_user'@'%';
FLUSH PRIVILEGES;
