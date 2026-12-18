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

-- Saved resume analyses
CREATE TABLE IF NOT EXISTS resume_analyses (

    analysis_id BIGINT AUTO_INCREMENT PRIMARY KEY,

    user_id BIGINT NOT NULL,

    file_name VARCHAR(255) NOT NULL,

    file_type VARCHAR(10) NOT NULL,

    file_hash CHAR(64) NOT NULL,

    file_size BIGINT NOT NULL,

    word_count INT DEFAULT 0,

    total_skills INT DEFAULT 0,

    profile_coverage DECIMAL(5,2) DEFAULT 0.00,

    extracted_text LONGTEXT NOT NULL,

    analysis_json JSON NOT NULL,

    created_at TIMESTAMP NULL
        DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMP NULL
        DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    UNIQUE KEY uq_user_resume_hash (
        user_id,
        file_hash
    ),

    INDEX idx_user_updated (
        user_id,
        updated_at
    ),

    CONSTRAINT fk_resume_analysis_user
        FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE CASCADE

) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_0900_ai_ci;
  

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


CREATE TABLE IF NOT EXISTS ai_daily_usage (

    user_id BIGINT NOT NULL,

    usage_date DATE NOT NULL,

    request_count INT UNSIGNED NOT NULL DEFAULT 0,

    PRIMARY KEY (
        user_id,
        usage_date
    ),

    CONSTRAINT fk_ai_daily_user
        FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE CASCADE

) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4;


CREATE TABLE IF NOT EXISTS ai_requests (

    request_id BIGINT AUTO_INCREMENT PRIMARY KEY,

    user_id BIGINT NOT NULL,

    task VARCHAR(50) NOT NULL,

    model VARCHAR(150) NOT NULL,

    status ENUM(
        'pending',
        'success',
        'failed'
    ) NOT NULL DEFAULT 'pending',

    input_tokens BIGINT UNSIGNED NULL,

    output_tokens BIGINT UNSIGNED NULL,

    thinking_tokens BIGINT UNSIGNED NULL,

    total_tokens BIGINT UNSIGNED NULL,

    error_type VARCHAR(100) NULL,

    created_at TIMESTAMP
        DEFAULT CURRENT_TIMESTAMP,

    completed_at TIMESTAMP NULL,

    UNIQUE KEY uq_ai_request_owner (
        request_id,
        user_id
    ),

    INDEX idx_ai_request_user (
        user_id,
        created_at
    ),

    CONSTRAINT fk_ai_request_user
        FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE CASCADE

) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4;


CREATE TABLE IF NOT EXISTS ai_generations (

    generation_id BIGINT AUTO_INCREMENT PRIMARY KEY,

    user_id BIGINT NOT NULL,

    request_id BIGINT NOT NULL,

    title VARCHAR(150) NOT NULL,

    result_json JSON NOT NULL,

    created_at TIMESTAMP
        DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMP
        DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    UNIQUE KEY uq_ai_saved_request (
        request_id
    ),

    INDEX idx_ai_generation_user (
        user_id,
        updated_at
    ),

    CONSTRAINT fk_ai_generation_request
        FOREIGN KEY (request_id, user_id)
        REFERENCES ai_requests(request_id, user_id)
        ON DELETE CASCADE

) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4;

#Create career reports table
CREATE TABLE IF NOT EXISTS career_reports (

    report_id BIGINT AUTO_INCREMENT PRIMARY KEY,

    user_id BIGINT NOT NULL,

    report_type VARCHAR(50) NOT NULL,

    title VARCHAR(150) NOT NULL,

    target_role VARCHAR(150) NULL,

    score DECIMAL(5, 2) NULL,

    evaluation_type VARCHAR(30) NULL,

    report_json JSON NOT NULL,

    created_at TIMESTAMP
        NOT NULL DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMP
        NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    UNIQUE KEY uq_career_report_owner (
        report_id,
        user_id
    ),

    INDEX idx_career_report_user (
        user_id,
        created_at
    ),

    INDEX idx_career_report_type (
        user_id,
        report_type
    ),

    CONSTRAINT fk_career_report_user
        FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE CASCADE,

    CONSTRAINT chk_career_report_score
        CHECK (
            score IS NULL
            OR score BETWEEN 0 AND 100
        )

) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4;

#Create learning progress table  
CREATE TABLE IF NOT EXISTS career_roadmap_progress (

    progress_id BIGINT AUTO_INCREMENT PRIMARY KEY,

    report_id BIGINT NOT NULL,

    user_id BIGINT NOT NULL,

    week_number INT UNSIGNED NOT NULL,

    completed BOOLEAN NOT NULL DEFAULT FALSE,

    completed_at TIMESTAMP NULL,

    updated_at TIMESTAMP
        NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    UNIQUE KEY uq_roadmap_week (
        report_id,
        week_number
    ),

    INDEX idx_roadmap_progress_user (
        user_id,
        report_id
    ),

    CONSTRAINT fk_roadmap_progress_report

        FOREIGN KEY (
            report_id,
            user_id
        )

        REFERENCES career_reports (
            report_id,
            user_id
        )

        ON DELETE CASCADE,

    CONSTRAINT chk_roadmap_week
        CHECK (
            week_number BETWEEN 1 AND 12
        )

) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4;


-- Saved interview sessions
CREATE TABLE IF NOT EXISTS interview_sessions (

    history_id BIGINT AUTO_INCREMENT PRIMARY KEY,

    user_id BIGINT NOT NULL,

    session_id CHAR(32) NOT NULL,

    target_role VARCHAR(150) NOT NULL,

    interview_type VARCHAR(50) NOT NULL,

    difficulty VARCHAR(30) NOT NULL,

    status VARCHAR(20) NOT NULL,

    question_count INT NOT NULL DEFAULT 0,

    answered_count INT NOT NULL DEFAULT 0,

    skipped_count INT NOT NULL DEFAULT 0,

    evaluated_count INT NOT NULL DEFAULT 0,

    average_score DECIMAL(5,2) DEFAULT NULL,

    evaluation_coverage DECIMAL(5,2) NOT NULL DEFAULT 0,

    duration_seconds INT NOT NULL DEFAULT 0,

    snapshot_json JSON NOT NULL,

    completed_at DATETIME NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    UNIQUE KEY uq_user_interview_session (
        user_id,
        session_id
    ),

    INDEX idx_interview_history (
        user_id,
        completed_at
    ),

    CONSTRAINT fk_interview_user
        FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE CASCADE

) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4;  

  CREATE TABLE IF NOT EXISTS auth_sessions (

    session_id BIGINT AUTO_INCREMENT PRIMARY KEY,

    user_id BIGINT NOT NULL,

    token_hash CHAR(64)
        CHARACTER SET ascii
        COLLATE ascii_bin
        NOT NULL,

    created_at DATETIME(6) NOT NULL,

    last_activity_at DATETIME(6) NOT NULL,

    expires_at DATETIME(6) NOT NULL,

    revoked_at DATETIME(6) DEFAULT NULL,

    CONSTRAINT uq_auth_session_token
        UNIQUE (token_hash),

    CONSTRAINT fk_auth_session_user
        FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE CASCADE,

    INDEX idx_auth_session_user (user_id),

    INDEX idx_auth_session_expiry (expires_at)

) ENGINE=InnoDB;

USE resucore_db;

CREATE TABLE IF NOT EXISTS auth_login_attempts (

    login_key CHAR(64)
        CHARACTER SET ascii
        COLLATE ascii_bin
        PRIMARY KEY,

    failed_attempts INT UNSIGNED NOT NULL DEFAULT 0,

    window_started_at DATETIME(6) NOT NULL,

    locked_until DATETIME(6) DEFAULT NULL,

    updated_at DATETIME(6) NOT NULL,

    INDEX idx_auth_attempt_updated (updated_at)

) ENGINE=InnoDB;