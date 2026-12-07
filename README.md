
# ResuCore

### AI-Powered Career Intelligence Platform

ResuCore is a career intelligence platform designed to help job seekers understand their resumes, identify skill gaps, evaluate job compatibility and prepare for career opportunities.

The application combines Python, Streamlit, MySQL, Natural Language Processing and planned Generative AI capabilities into a centralized career development workspace.

## Features

### Implemented

- User registration and login
- Secure password hashing using bcrypt
- MySQL database integration
- Automatic login after registration
- Session-based authentication
- Protected application workspace
- Personalized dashboard
- Module navigation
- User profile
- Responsive desktop, tablet and mobile interface
- Custom forest-green and lime design system

### Planned Intelligence Modules

- Resume Analyzer
- Job Matcher
- Career Gap Analyzer
- AI Mock Interview
- Resume Rewriter
- Career Path Predictor
- Resume Reality Check
- Job Readiness Assessment

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Streamlit | User interface |
| MySQL | Database |
| bcrypt | Password hashing |
| python-dotenv | Environment configuration |
| HTML and CSS | Custom interface styling |
| Gemini AI | Planned AI integration |
| NLP | Planned resume intelligence |

## Application Architecture

User Interface
    |
Application Components
    |
Service Layer
    |
Repository Layer
    |
MySQL Database

The application follows a modular architecture to separate user interface, application logic and database operations.

## Installation

Clone the repository after it has been published.

Create a Python virtual environment:

    python -m venv venv

Activate the environment on Windows:

    .\venv\Scripts\Activate.ps1

Install dependencies:

    python -m pip install -r requirements.txt

Create a MySQL database named resucore_db.

Configure environment variables using .env.example as a reference.

Initialize the required database tables using the project's database setup scripts.

Run the application:

    python -m streamlit run app.py

## Development Roadmap

- Phase 1: Application Foundation
- Phase 2: Resume Parsing and NLP
- Phase 3: ATS Analysis and Job Matching
- Phase 4: Gemini AI Integration
- Phase 5: Career Intelligence
- Phase 6: AI Mock Interview
- Phase 7: Testing and Deployment

## Security

- Password hashing using bcrypt
- Environment-based credential management
- Session-based authentication
- Protected application navigation
- Sensitive files excluded from version control

## Project Status

Under active development.

The application foundation and navigation are implemented. Resume analysis and AI-powered modules are currently under development.

## Developer

Kunal Pandhare

## Project Purpose

ResuCore is being developed as a practical career intelligence project focused on real-world problem solving, modular software architecture, AI integration and modern application development.



## Phase 2 — Resume Parsing and NLP

ResuCore includes a modular resume processing engine
that converts unstructured resume documents into
structured professional profiles.

### Resume Processing Features

- PDF and DOCX resume uploads
- File type and size validation
- PDF text extraction using PyMuPDF
- DOCX paragraph and table extraction
- Unicode text normalization
- Contact information extraction using regex
- Resume section identification
- spaCy-based NLP processing
- Categorized skill recognition
- Technical and soft skill identification
- Candidate name and headline identification
- Education and qualification extraction
- Experience and internship grouping
- Project and technology identification
- Certification and language extraction
- Profile information coverage
- Structured JSON report export

### Resume History and Persistence

- MySQL-based analysis storage
- User-specific resume history
- SHA-256-based duplicate prevention
- Previously saved analysis retrieval
- Resume history search
- Saved analysis deletion with confirmation
- Dynamic dashboard statistics
- Recent resume activity

### Additional Technologies

| Technology | Purpose |
|---|---|
| PyMuPDF | PDF document parsing |
| python-docx | Word document parsing |
| spaCy | Natural language processing |
| Regular Expressions | Pattern extraction |
| SHA-256 | Document fingerprinting |
| JSON | Structured analysis storage |
| pytest | Automated testing |

### Privacy

Resume analysis is saved only when the authenticated
user explicitly chooses to save it. Saved analysis
records are associated with their owner's account.

### Current Limitations

The resume intelligence engine uses rule-based NLP
and heuristic information extraction. Extracted
information may require manual verification.

Profile information coverage is not an ATS score.
ATS evaluation and semantic job matching will be
implemented in the next development phase.
