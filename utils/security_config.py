class SecurityConfig:

    # Session inactivity timeout
    SESSION_IDLE_TIMEOUT = 30 * 60

    # Maximum authenticated session lifetime
    SESSION_MAX_LIFETIME = 12 * 60 * 60

    # Maximum failed login attempts
    MAX_LOGIN_ATTEMPTS = 5

    # Failed login observation window
    LOGIN_ATTEMPT_WINDOW = 15 * 60

    # Temporary login restriction
    LOGIN_LOCKOUT_DURATION = 15 * 60

    # Password reset link lifetime
    PASSWORD_RESET_LIFETIME = 15 * 60

    # Minimum interval between reset requests
    PASSWORD_RESET_COOLDOWN = 60