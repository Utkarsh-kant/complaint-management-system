-- Optional: MySQL schema initialization script
-- This file is auto-mounted by docker-compose when the DB volume is empty.
-- SQLAlchemy creates tables automatically via db.create_all() in run.py,
-- so this file is provided as a reference for DBA teams.

CREATE DATABASE IF NOT EXISTS complaint_system
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE complaint_system;
