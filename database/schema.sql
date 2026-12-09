CREATE DATABASE IF NOT EXISTS resucore_db
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE resucore_db;

-- User accounts
CREATE TABLE IF NOT EXISTS users (
    user_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- Uploaded resumes
CREATE TABLE IF NOT EXISTS resumes (
    resume_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT NOT NULL,
    file_name VARCHAR(255) NOT NULL,
    file_type VARCHAR(20) NOT NULL,
    extracted_text LONGTEXT,
    file_path VARCHAR(500),
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE CASCADE
) ENGINE=InnoDB;

-- Saved job descriptions
CREATE TABLE IF NOT EXISTS job_descriptions (
    job_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT NOT NULL,
    job_title VARCHAR(150) NOT NULL,
    company_name VARCHAR(150),
    description LONGTEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE CASCADE
) ENGINE=InnoDB;



CREATE TABLE IF NOT EXISTS job_matches (

    match_id BIGINT AUTO_INCREMENT PRIMARY KEY,

    analysis_id BIGINT NOT NULL,

    job_title VARCHAR(150) NOT NULL,

    company VARCHAR(150) NOT NULL,

    job_description LONGTEXT NOT NULL,

    job_hash CHAR(64) NOT NULL,

    keyword_score DECIMAL(5,2) NULL,

    lexical_score DECIMAL(5,2) NULL,

    semantic_score DECIMAL(5,2) NULL,

    compatibility_score DECIMAL(5,2) NULL,

    evaluation_type ENUM(
        'full',
        'partial',
        'insufficient'
    ) NOT NULL,

    match_json JSON NOT NULL,

    created_at TIMESTAMP
        DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMP
        DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    CONSTRAINT fk_job_match_resume
        FOREIGN KEY (analysis_id)
        REFERENCES resume_analyses(analysis_id)
        ON DELETE CASCADE,

    CONSTRAINT uq_resume_job_match
        UNIQUE (analysis_id, job_hash),

    INDEX idx_job_match_updated (
        analysis_id,
        updated_at
    )

) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4;
