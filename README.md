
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



## Job Compatibility Intelligence

ResuCore provides a multi-engine resume-to-job
comparison system that evaluates recognized skills,
lexical similarity and contextual meaning.

### Key Features

- Job description processing using NLP
- Technical and soft skill extraction
- Keyword matching using Python set operations
- TF-IDF vectorization and cosine similarity
- Semantic matching using Sentence Transformers
- Weighted job compatibility scoring
- Technical and professional skill gap detection
- Personalized improvement recommendations
- Downloadable JSON matching reports
- Persistent MySQL job comparison history
- User-specific data isolation
- Duplicate comparison prevention
- Dynamic career intelligence dashboard

### Matching Engines

| Engine | Weight |
|---|---:|
| Keyword matching | 50% |
| Lexical similarity | 20% |
| Semantic similarity | 30% |

When an optional engine is unavailable, its weight
is redistributed among the available engines.
Partial evaluations are explicitly identified.

At least two available engines are required for
an overall compatibility estimate.

### Semantic Model

The application integrates the pretrained
all-MiniLM-L6-v2 Sentence Transformer model.

The model generates 384-dimensional embeddings
for contextual text comparison.

Semantic inference runs locally on the application
server. Internet access is initially required
to download model files.

### Database Integration

Job comparisons are stored in the job_matches
table and associated with saved resume analyses.

Parameterized SQL queries and ownership checks
restrict access to authenticated user records.

SHA-256 fingerprints prevent duplicate job
comparisons for the same saved resume.

Deleting a resume analysis also deletes its
associated job comparisons.

### Limitations

ResuCore provides heuristic resume evaluation
and job compatibility estimates.

Scores are not official ATS scores, hiring
probabilities or verified eligibility assessments.

Skills not detected in a resume do not necessarily
indicate that the candidate lacks those skills.


## Generative AI Resume Intelligence

ResuCore integrates Google Gemini through the
official Google Gen AI Python SDK.

The generative AI service complements the existing
NLP, ATS scoring and semantic matching engines.

### AI Resume Feedback

- Personalized resume assessment
- Professional strength identification
- Prioritized improvement recommendations
- ATS improvement explanations
- Actionable career development suggestions
- Downloadable JSON feedback reports

### Professional Summary Generator

- Target role customization
- Professional writing style
- Concise writing style
- Fresher-friendly writing style
- Technical writing style
- Fact-preserving prompt instructions
- Downloadable professional summaries

### Privacy and Security

- API keys stored in environment variables
- User approval required before AI submission
- Selected professional information instead of
  complete raw resumes
- User-visible AI request preview
- JSON response validation
- User-specific session state
- Session-level request cooldown

### Limitations

AI-generated content may contain incorrect or
unsupported statements.

Users must verify all generated claims before
using them in resumes or job applications.

Automatic contact information redaction is not
a complete anonymization solution.

Gemini processes approved requests externally.
Users should review applicable provider data
processing terms before submitting personal data.


## AI Resume Rewriter

ResuCore includes a dedicated generative AI workspace
for professional resume content improvement.

### Smart Rewrite

- Professional summary rewriting
- Technical project description improvement
- Work experience rewriting
- Achievement and bullet point improvement
- Five configurable writing styles
- Paragraph and bullet point output formats
- Manual and saved resume content selection

### Job-Specific Resume Tailoring

- Integration with saved job matching reports
- Automatic loading of associated resume analyses
- Job-specific terminology recommendations
- Recognized skill awareness
- Potential skill gap identification
- Fact-preserving rewriting instructions

### Writing Intelligence

- Original and improved content comparison
- Professional action verb suggestions
- Writing improvement explanations
- Editable AI-generated content
- Downloadable TXT and JSON reports

### Privacy and Security

- User-visible professional information preview
- Explicit approval before external AI requests
- Contact information redaction
- User-specific saved record access
- Session-scoped generated results
- Shared AI request cooldown
- Structured AI response validation

### Limitations

Generated content must be manually reviewed.

AI may introduce inaccurate or unsupported claims
despite fact-preserving prompt instructions.

Potential skill gaps represent skills not detected
in the resume, rather than verified lack of ability.

Generated rewriting results are session-based and
are not currently stored in MySQL.

## Structured AI Intelligence

ResuCore integrates Gemini structured output
using centralized JSON response schemas.

### AI Architecture

- Centralized AI configuration
- Reusable prompt management
- Provider-enforced structured responses
- Application-level JSON validation
- Fact-preserving generation instructions
- User-approved professional data submission

### AI Usage Management

- Persistent per-user daily request limits
- Atomic MySQL quota reservation
- Shared quota across generative AI features
- Request success and failure tracking
- Reported input and output token statistics
- Session-level generation cooldown

### AI Generation History

- Explicit user approval before permanent saving
- Resume feedback history
- Professional summary history
- Smart rewriting history
- Job-specific tailoring history
- Editable resume content persistence
- Search, view, download and delete functionality

### Database Tables

- ai_daily_usage
- ai_requests
- ai_generations

### Security and Privacy

- API credentials stored in environment variables
- Parameterized SQL queries
- User-specific data ownership checks
- Common contact information redaction
- Professional information preview
- Raw prompts excluded from AI request history

### Limitations

AI responses require human review.

Structured output validates response structure,
not factual accuracy.

Reported token statistics do not represent a
complete billing statement.

The daily request allowance is an application-level
limit and does not replace provider-wide quotas.

## Career Gap Analyzer

ResuCore provides career development intelligence
using existing resume-to-job comparison reports.

### Features

- Recognized skill coverage analysis
- Technical and professional skill gap detection
- Suggested learning priorities
- User-confirmed learning requirements
- Integration with saved job comparisons
- Downloadable career gap analysis

## Personalized Learning Roadmap

- AI-generated personalized learning plans
- Four, eight and twelve-week learning durations
- Configurable weekly study hours
- Project-based learning
- Theory and practice
- Interview-focused learning
- Weekly practical tasks and checkpoints
- Portfolio project suggestions
- Learning success indicators

### AI Integration

Learning roadmap generation uses the existing
centralized Gemini AI service, structured JSON
schemas, persistent request quotas and token
usage tracking.

### Limitations

Detected skill gaps do not establish an actual
lack of professional proficiency.

Learning recommendations are estimates and
require user review.

Roadmap completion does not guarantee mastery,
job eligibility or employment.

Generated career roadmaps are currently stored
in session state and can be downloaded as JSON.

## Career Path Intelligence

ResuCore provides skill and preference-based
career exploration through a structured
career role knowledge base.

### Career Path Predictor

- Twelve curated career role profiles
- Technical skill alignment
- Professional skill alignment
- Career interest matching
- Work preference matching
- Weighted career alignment scoring
- Ranked career recommendations
- Detailed alignment breakdowns
- Potential development areas
- Portfolio project suggestions

### Career Alignment Weights

| Dimension | Weight |
|---|---:|
| Technical skills | 45% |
| Professional skills | 15% |
| Career interests | 30% |
| Work preferences | 10% |

Unavailable dimensions are excluded through
proportional weight normalization.

### Intelligent Career Recommendations

- Personalized Gemini-powered career guidance
- Career advantages and tradeoffs
- Development opportunities
- Career transition strategies
- Thirty-day action plans
- User-approved information sharing
- Structured AI response validation
- Persistent AI request usage tracking
- Downloadable JSON reports

### Limitations

Career alignment scores are heuristic indicators.

They are not scientifically validated aptitude
tests or predictions of employment success.

Career role profiles are curated examples
rather than live labor market requirements.

Generated recommendations require independent
review before making career decisions.

Career reports are currently session-based.

## Career Reality Check

ResuCore provides career expectation and preparation
assessment through an explainable evaluation engine.

### Features

- Career goal selection
- Target development timeline
- Weekly learning commitment
- Estimated learning budget
- Technical foundation assessment
- Practical project preparation
- Interview preparation assessment
- Learning consistency evaluation
- Prioritized development observations
- Personalized AI improvement strategies

## Job Readiness Intelligence

ResuCore evaluates preparation indicators for
specific saved job opportunities.

### Features

- Recognized job skill alignment
- Technical understanding assessment
- Practical project evidence assessment
- Interview preparation
- Application preparation
- Weighted readiness scoring
- Explainable dimension breakdown
- Prioritized improvement recommendations
- Structured AI-generated guidance
- Downloadable assessment reports

### AI Integration

Both modules reuse the centralized Gemini service,
structured response schemas, user consent controls,
persistent AI request quotas and token tracking.

### Limitations

Assessment scores combine recognized resume skills
and subjective user-reported preparation.

They are not verified technical examinations,
professional aptitude tests, hiring probabilities
or guarantees of career success.

Learning budgets do not guarantee proficiency.

Career assessment reports are currently session-based.

## Career Development History

ResuCore supports persistent career intelligence
reports and personalized development tracking.

### Career Reports

- Career gap analysis
- Personalized learning roadmaps
- Career path exploration
- AI career recommendations
- Career reality assessments
- Job readiness assessments
- Personalized improvement strategies

### Learning Progress

- Interactive weekly milestone tracking
- Persistent MySQL progress storage
- Milestone completion percentages
- Completed planned learning hours
- Remaining learning milestones
- Next milestone identification
- Reversible completion status

### Career Development Dashboard

- Total saved career reports
- Saved learning roadmaps
- Career assessment statistics
- Completed learning milestones
- Preparation assessment history
- Career report search and filtering

### Database Tables

- career_reports
- career_roadmap_progress

### Security

- Explicit approval before saving career reports
- Parameterized SQL queries
- Authenticated user ownership validation
- Composite foreign key relationships
- Cascade deletion of associated roadmap progress
- Session isolation between user accounts

### Limitations

Learning progress is self-reported.

Completed milestone hours represent planned
study hours, not independently measured activity.

Career assessment scores are heuristic preparation
indicators rather than verified aptitude measurements
or hiring probabilities.

Historical assessment comparisons require comparable
target requirements and evaluation conditions.

## AI Mock Interview Intelligence

ResuCore provides personalized interview preparation
using structured question generation.

### Interview Types

- Technical interviews
- HR interviews
- Behavioral interviews
- Project-based interviews
- Mixed interviews

### Configuration

- Personalized target roles
- Beginner, intermediate and advanced difficulty
- Configurable question counts
- Manual professional context
- Saved resume-based interviews
- Saved job-specific interviews

### AI Integration

Interview question generation uses the centralized
Gemini service with structured response schemas,
user consent, response validation, daily request
limits and token tracking.

### Question Validation

- Exact question count
- Sequential question numbering
- Interview category validation
- Difficulty validation
- Duplicate question detection
- Structured evaluation topics

### Limitations

Generated interview questions are practice materials
and do not represent confirmed employer questions.

Interactive interview sessions, answer evaluation
and persistent interview history are introduced
in subsequent development milestones.

### Phase 6 — AI Mock Interview and Interview Intelligence

- Gemini-powered personalized interview question generation.
- Technical, HR, behavioral, project-based and mixed interviews.
- Configurable interview difficulty and question count.
- Interactive sequential interview sessions.
- Structured AI answer evaluation.
- Weighted scoring and performance analytics.
- Category-wise and dimension-wise performance analysis.
- Personalized seven-day improvement plans.
- Consent-based AI integration and managed usage limits.
- Persistent MySQL interview history.
- User-specific interview data access.
- Interview performance progress tracking.
- Responsive performance and interview history dashboards.

### Phase 7 — Advanced Career Analytics and Reporting

- Unified career analytics dashboard.
- Aggregated statistics from multiple MySQL tables.
- Interactive career activity charts.
- Seven-day, thirty-day and ninety-day analytics filters.
- Comparable interview performance tracking.
- Rule-based personalized career recommendations.
- AI-powered Career Action Center.
- Centralized professional PDF generation.
- Unified career intelligence PDF reports.
- CSV analytics exports.
- Structured JSON reports.
- Optional inclusion of current AI career insights.
- Spreadsheet formula injection protection.
- In-memory document generation.
- Privacy-conscious reporting.
- Animated and responsive dashboard components.
- Custom Light and Dark theme support.
- Automated analytics, export and PDF validation tests.