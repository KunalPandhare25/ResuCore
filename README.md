# ResuCore

**AI-powered career intelligence platform**

ResuCore is a Python-based application that helps job seekers understand their resumes, evaluate their alignment with job opportunities, identify learning priorities and prepare for interviews. It combines rule-based natural language processing, local semantic similarity, optional Google Gemini integration and persistent career development history in a single workspace.

![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?logo=streamlit&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Authentication-009688?logo=fastapi&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-Database-4479A1?logo=mysql&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-668%20passed-2E7D32)

ResuCore is a portfolio project designed for local use. Core resume analysis and career assessment features work without a Gemini API key; generative AI features require a configured Gemini account and an internet connection.

## Contents

- [Features](#features)
- [Application screenshots](#application-screenshots)
- [How the intelligence engines work](#how-the-intelligence-engines-work)
- [Technology stack](#technology-stack)
- [Architecture](#architecture)
- [Getting started](#getting-started)
- [Using the application](#using-the-application)
- [Testing](#testing)
- [Security and privacy](#security-and-privacy)
- [Performance](#performance)
- [Limitations and future improvements](#limitations-and-future-improvements)

## Features

| Module | Capabilities |
| --- | --- |
| **Resume Analyzer** | PDF and DOCX parsing, contact and section extraction, skill recognition, structured professional profiles, heuristic ATS assessment, optional AI feedback and professional summary generation |
| **Job Matcher** | Resume-to-job comparison, keyword matching, lexical similarity, semantic similarity, compatibility breakdown and skill recommendations |
| **Career Gap Analyzer** | Skill gap analysis, development priorities and optional AI-generated learning roadmaps with weekly milestone tracking |
| **Mock Interview** | AI-generated technical, HR, behavioral, project-based and mixed interviews; answer evaluation, performance analysis, interview history and improvement plans |
| **Resume Rewriter** | AI-assisted professional summaries, bullet points, projects and job-specific tailoring, with editable results and TXT/JSON downloads |
| **Career Paths** | Ranked recommendations using technical skills, professional skills, interests and work preferences; optional personalized AI guidance |
| **Reality Check** | Self-assessment of career expectations, technical preparation, practical experience, interview preparation and realistic study timelines |
| **Job Readiness** | Job-specific preparation indicators, explainable dimension scores and development recommendations |

### Dashboard and career management

- Personalized overview with career activity, aggregate statistics and recent resume analysis.
- Persistent resume, job match, AI generation, career report and interview history.
- User-specific search, filters, report retrieval and deletion.
- Career development trends, roadmap completion tracking and comparable assessment history.
- Career Action Center with rule-based recommendations and optional AI insights.
- Career snapshot exports in PDF, CSV and JSON, plus module-specific downloads.
- Forest-green and lime interface with light and dark themes.

### Authentication

- Registration and login with bcrypt password hashing.
- Dedicated FastAPI authentication gateway.
- Cookie-based persistent sessions, server-side session records and expiration checks.
- Browser refresh authentication and restoration of the selected workspace page.
- Persistent failed-login protection, CSRF validation and logout/session revocation.
- Password-reset and password-change service components; the email recovery workflow is not available as an end-to-end feature.

## Application screenshots

ResuCore includes light and dark workspaces. These screenshots show the local application interface.

### Authentication

| Login | Registration |
| --- | --- |
| ![Login page](screenshots/login.png) | ![Registration page](screenshots/registration.png) |

### Overview dashboard

| Light theme | Dark theme |
| --- | --- |
| [![Light dashboard](screenshots/dashboard-light.png)](screenshots/dashboard-light.png) | [![Dark dashboard](screenshots/dashboard-dark.png)](screenshots/dashboard-dark.png) |

### Career intelligence modules

<details>
<summary><strong>Resume Analyzer and Job Matcher</strong></summary>

#### Resume Analyzer

![Resume Analyzer](screenshots/resume-analyzer.png)

#### Job Matcher

![Job Matcher](screenshots/job-matcher.png)

</details>

<details>
<summary><strong>Career Gap Analyzer and Mock Interview</strong></summary>

#### Career Gap Analyzer

![Career Gap Analyzer](screenshots/career-gap-analyzer.png)

#### Mock Interview configuration

![Mock Interview](screenshots/mock-interview.png)

</details>

<details>
<summary><strong>Resume Rewriter and Career Paths</strong></summary>

#### Resume Rewriter

![Resume Rewriter](screenshots/resume-rewriter.png)

#### Career Paths

![Career Paths](screenshots/career-paths.png)

</details>

<details>
<summary><strong>Reality Check and Job Readiness</strong></summary>

#### Reality Check

![Reality Check](screenshots/reality-check.png)

#### Job Readiness

![Job Readiness](screenshots/job-readiness.png)

</details>

<details>
<summary><strong>Profile and History</strong></summary>

![Profile and History](screenshots/profile-history.png)

</details>

## How the intelligence engines work

### Resume processing and NLP

1. Validate and extract text from PDF or DOCX documents.
2. Normalize extracted text and identify common resume sections and contact information.
3. Recognize technical and soft skills using spaCy and a curated skill knowledge base.
4. Build structured profile information, text statistics and ATS-related observations.
5. Present results and let the user choose whether to save the analysis.

A SHA-256 document fingerprint helps prevent duplicate saved analyses. The ATS assessment is a heuristic review of resume characteristics, not a score produced by a commercial applicant tracking system.

### Multi-engine job matching

| Engine | Technique | Default weight |
| --- | --- | ---: |
| Keyword matching | Python set operations over recognized skills | 50% |
| Lexical similarity | TF-IDF vectorization and cosine similarity | 20% |
| Semantic similarity | Sentence Transformers embeddings and cosine similarity | 30% |

The semantic engine uses `all-MiniLM-L6-v2` to generate 384-dimensional embeddings. Inference runs locally on the application host using CPU resources. The pretrained model may need to be downloaded on first use.

The overall compatibility engine normalizes available weights when an optional engine is unavailable and identifies partial evaluations. At least two available engines are required for an overall estimate. A missing skill means it was not detected, not that the candidate definitively lacks it.

### Career path alignment

| Dimension | Default weight |
| --- | ---: |
| Technical skills | 45% |
| Professional skills | 15% |
| Career interests | 30% |
| Work preferences | 10% |

The curated career role knowledge base supplies example role profiles. Unavailable dimensions are handled through proportional weight normalization. The results are explainable recommendation estimates rather than predictions of hiring success.

### Generative AI

Google Gemini is an optional complement to the local evaluation engines. The shared AI service provides:

- Centralized prompt construction, task-specific schemas and structured response validation.
- Candidate information previews and explicit user approval before external requests.
- Per-user persistent daily quotas, usage tracking and request cooldowns.
- Configured request timeouts and retries for supported temporary failures.
- Explicit saving of generated results and career reports.

Generated content should be reviewed for accuracy before use. Structured output validation does not guarantee factual correctness.

## Technology stack

| Area | Technologies |
| --- | --- |
| Application | Python, Streamlit |
| Authentication gateway | FastAPI, Uvicorn |
| Database | MySQL, MySQL Connector/Python |
| Authentication | bcrypt, persistent server-side sessions |
| NLP | spaCy, regular expressions, JSON knowledge bases |
| Similarity | scikit-learn, NumPy, Sentence Transformers, PyTorch CPU |
| Generative AI | Google Gen AI SDK (Gemini) |
| Document processing | PyMuPDF, python-docx |
| Visualization | Streamlit charts, Plotly, custom HTML/CSS |
| Reporting | ReportLab, JSON, CSV |
| Configuration | python-dotenv |
| Testing | pytest, unittest.mock |

## Architecture

```mermaid
flowchart TD
    U[Browser] --> G[FastAPI authentication gateway]
    U --> S[Streamlit workspace]
    G --> A[Authentication and session services]
    S --> A
    S --> C[UI components and career modules]
    C --> B[Business logic and analysis services]
    B --> N[Local NLP and matching engines]
    B --> R[Repository layer]
    A --> R
    R --> D[(MySQL)]
    B -->|Optional, user-approved requests| AI[Google Gemini]
    B --> E[PDF, CSV and JSON reports]
```

UI components focus on presentation. Service functions handle business rules, analysis and validation. Repository modules isolate SQL operations from application logic.

### Project structure

```text
ResuCore/
├── app.py                     # Streamlit entry point
├── auth_gateway.py            # FastAPI browser authentication gateway
├── run.py                     # Single-command local launcher
├── config.py                  # Application and database settings
├── assets/                    # Theme, module stylesheets and favicon
├── screenshots/               # Application previews for GitHub
├── components/                # Reusable UI components
├── modules/                   # Career intelligence workspaces
├── services/                  # Business logic, analysis and AI services
├── database/                  # Connections, repositories and SQL schema
│   └── schema.sql
├── data/                      # Skill and career role knowledge bases
│   ├── skills.json
│   └── career_roles.json
├── utils/                     # Validation, security and shared configuration
├── tests/                     # Automated tests and environment checks
├── .streamlit/config.toml     # Streamlit settings
├── .env.example               # Environment configuration template
├── .gitignore
├── requirements.txt
└── README.md
```

### Database design

The MySQL schema contains 14 application tables:

| Domain | Tables |
| --- | --- |
| Accounts and authentication | `users`, `auth_sessions`, `auth_login_attempts`, `password_reset_tokens` |
| Resume intelligence | `resumes`, `resume_analyses` |
| Job comparisons | `job_descriptions`, `job_matches` |
| AI usage and history | `ai_daily_usage`, `ai_requests`, `ai_generations` |
| Career development | `career_reports`, `career_roadmap_progress` |
| Interview preparation | `interview_sessions` |

The data layer uses parameterized queries, account ownership checks, indexes, foreign key relationships and transaction handling where applicable.

## Getting started

### Prerequisites

- Python 3.14 (development and test environment: Python **3.14.7** on Windows).
- A running MySQL server and a database user authorized to access the application database.
- Git (if cloning the repository).
- Internet access to install packages and initially download the semantic model.
- A Gemini API key only if using generative AI features.

The pinned dependency set was verified in the existing Windows environment. Other Python versions and operating systems have not been verified.

### 1. Obtain the project

Use the GitHub **Code** button to clone or download this repository. Open a PowerShell terminal inside the project root (`ResuCore`).

### 2. Create the environment and install dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

The requirements include a CPU-specific PyTorch build. Install it from the official PyTorch CPU package index before installing the remaining dependencies:

```powershell
python -m pip install torch==2.15.0+cpu --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
python -m pip check
```

The installed CPU build was confirmed in the development environment; a completely fresh install is still recommended to validate wheel availability for your platform. See [PyTorch installation guidance](https://pytorch.org/get-started/locally/) if the pinned CPU wheel is unavailable.

### 3. Initialize MySQL

Open MySQL Workbench or your preferred MySQL client and create the database if it does not exist:

```sql
CREATE DATABASE IF NOT EXISTS resucore_db
    CHARACTER SET utf8mb4;
USE resucore_db;
```

Open and execute `database/schema.sql` against the intended database. Use a fresh database for a new installation; do not blindly reinitialize an existing database containing valuable records. Configure a dedicated application database user with the necessary privileges rather than using an administrative account for routine application access.

### 4. Configure the environment

Copy the example file into a local `.env`:

```powershell
Copy-Item .env.example .env
```

Edit `.env` with your own database settings. The template is:

```dotenv
APP_NAME=ResuCore
APP_ENV=development

DB_HOST=localhost
DB_PORT=3306
DB_USER=your_database_user
DB_PASSWORD=your_database_password
DB_NAME=resucore_db
DB_POOL_SIZE=3

GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.8-flash
GEMINI_ENABLED=false

RC_APP_URL=http://127.0.0.1:8501
RC_AUTH_URL=http://127.0.0.1:8001
```

Keep `GEMINI_ENABLED=false` if you only want to use features that do not need generative AI. For AI features, supply your own valid Gemini API key, set `GEMINI_ENABLED=true` and use a model available to your account. The model shown is the project's configuration example, not a guarantee of provider availability or free usage.

Never commit the real `.env` file. Keep the application and gateway URLs consistent and use the same browser hostname (for example, `127.0.0.1`, not a mixture of `localhost` and `127.0.0.1`).

### 5. Verify the database

```powershell
python -m tests.check_database
```

Expected: a successful connection to `resucore_db` and the application tables listed above.

### 6. Launch ResuCore

From the project root, with the virtual environment activated, run:

```powershell
python run.py
```

The launcher starts the FastAPI authentication gateway and Streamlit workspace, waits for both servers to respond, then opens the gateway in the default browser. A new visitor is directed to the login page; an existing valid session is restored automatically. Press `Ctrl+C` in the launcher terminal to stop both services.

Default local addresses:

| Service | URL |
| --- | --- |
| Authentication gateway (entry point) | http://127.0.0.1:8001/ |
| Streamlit workspace | http://127.0.0.1:8501/ |

If the browser does not open automatically, visit the gateway URL manually. Use the gateway as the entry point, not the Streamlit workspace URL.

<details>
<summary><strong>Alternative: start the services manually</strong></summary>

First PowerShell terminal:

```powershell
python -m uvicorn auth_gateway:app --host 127.0.0.1 --port 8001
```

Second PowerShell terminal, from the same project root:

```powershell
.\.venv\Scripts\Activate.ps1
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501 --server.headless=true
```

Open http://127.0.0.1:8001/ and keep both terminals running. Press `Ctrl+C` in each terminal to stop the services.

</details>

## Using the application

1. Register or sign in and open the Resume Analyzer.
2. Upload a supported resume and review the professional profile and ATS assessment.
3. Save the analysis if you want to use it for later comparisons.
4. Open Job Matcher, select the saved resume and provide a target job description.
5. Analyze compatibility and save the comparison to unlock opportunity-specific career gap, reality check and readiness workflows.
6. Explore career paths and track learning milestones in saved career reports.
7. If Gemini is enabled, review the information-sharing preview and approve individual AI requests for writing assistance, mock interviews or personalized guidance.
8. Review saved records in **Profile & History** or generate a career report from the Overview dashboard.

## Testing

Run the automated test suite from the project root in the activated environment:

```powershell
python -m pytest tests/ -q --durations=10
```

Recorded full-suite result before the final launcher, favicon and screenshot changes (18 December 2026):

```text
668 passed in 9.48s
```

Tests cover authentication, credential handling, sessions, login protection, database connection management, parsing, NLP, ATS evaluation, matching, AI validation, histories, career assessments, interviews, analytics, report exports and error handling. Passing automated tests does not establish complete real-world security or coverage of every browser workflow. Rerun the suite after the latest changes before release.

Optional environment checks:

```powershell
python -m tests.check_database
python -m pip check
```

With Gemini correctly configured, its connection can also be checked using:

```powershell
python -m tests.check_gemini
```

The development dependency audit reported no known vulnerabilities for the packages it could inspect. The CPU-specific PyTorch build was skipped by the audit and is not covered by that result.

## Security and privacy

- Registration uses bcrypt password hashing and validated input.
- Authentication includes persistent session tokens, expiration, logout revocation, login attempt controls and CSRF checks.
- Saved record access is scoped to authenticated account ownership, with parameterized SQL queries.
- Credentials and local private files are excluded from ordinary version-controlled project files.
- Resume, career and AI results are saved through explicit user actions.
- Local NLP and semantic matching do not need Gemini. Approved generative AI requests are processed externally by Google; users should review the preview and provider terms before sending personal information.
- Common contact information redaction reduces exposure but is not complete anonymization.
- The local HTTP configuration is for development. A public deployment requires additional security review, HTTPS, correctly configured production cookies, secret management and operational controls.

## Performance

- MySQL connection pooling reduces repeated connection setup (default pool size in the example: three).
- Query indexes support common lookups, filtering and history retrieval.
- NLP resources, knowledge bases and semantic models are loaded on demand and cached.
- Shared stylesheet caching reduces repeated file reads.
- Centralized logging and error handling support troubleshooting without exposing unnecessary technical details in the UI.
- External AI calls use managed quotas, timeouts and retry configuration.

## Limitations and future improvements

- Resume extraction is heuristic. Complex layouts, unusual headings and scanned/image-only documents may need manual review.
- ATS, compatibility, career alignment and readiness scores are estimates, not official employer assessments or hiring probabilities.
- Career profiles use a curated knowledge base, not a real-time labor market feed.
- Self-assessment and learning progress depend on user-provided information.
- Generative AI can be inaccurate, unavailable or subject to provider quotas and charges. Generated resume claims must reflect genuine experience.
- Complete forgot-password email delivery, a user-facing password recovery workflow and broader account management remain future work. Related backend components are not a finished end-to-end recovery feature.
- Public hosting, HTTPS deployment, cross-platform fresh-install verification and broader integration/security testing remain future improvements.

## Development status

The eight career intelligence modules, analytics, report exports, persistent authentication and local application workflows are implemented. ResuCore is prepared as a locally runnable portfolio project, not a production-hosted service.

## Developer

**Kunal Pandhare**

ResuCore demonstrates modular Python application development, relational database design, authentication, NLP and machine learning integration, structured generative AI, reusable UI components and automated testing.
