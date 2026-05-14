# Crime Record Management System (CRMS)

A modern, full-stack web application for law enforcement agencies to manage crime records, investigations, evidence, and analytics.

## Tech Stack

- **Frontend**: React 18 + TypeScript + Tailwind CSS + Recharts
- **Backend**: FastAPI (Python 3.11+) + SQLAlchemy
- **Database**: PostgreSQL 15
- **Authentication**: JWT with bcrypt password hashing

## Features

### Case Management
- Create and manage criminal cases
- Track case status (Open → Under Investigation → Awaiting Trial → Closed)
- Assign cases to investigating officers
- Generate First Information Reports (FIR)
- Case timeline and audit trail

### Evidence Management
- Register evidence with barcode generation
- Chain-of-custody tracking
- Evidence status workflow
- Lab submission and results integration

### Suspect Management
- Suspect profiles with biometric data
- Criminal history tracking
- Link suspects to multiple cases

### Victim & Witness Management
- Record victim information and statements
- Witness statements with optional anonymity

### Analytics & Reporting
- Crime statistics dashboard
- Case status distribution
- Crime trends analysis
- Custom report generation

### User Management
- Role-based access control (RBAC)
- Department-based organization
- Activity audit logging

## Project Structure

```
crime/
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/     # API route handlers
│   │   ├── core/                 # Config, security, deps
│   │   ├── db/                   # Database session
│   │   ├── models/               # SQLAlchemy models
│   │   ├── schemas/              # Pydantic schemas
│   │   └── main.py               # FastAPI application
│   ├── migrations/               # Alembic migrations
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── api/                 # API client
│   │   ├── components/          # React components
│   │   ├── pages/               # Page components
│   │   ├── store/               # Zustand stores
│   │   ├── types/               # TypeScript types
│   │   └── utils/               # Helper functions
│   └── package.json
└── README.md
```

## Quick Start

### Prerequisites

- Node.js 18+ (for local development)
- Python 3.11+ (for local development)
- PostgreSQL 15

### Local Development

1. Create a PostgreSQL database named `crime_db` and ensure your local credentials
   match the backend settings in `backend/app/core/config.py`.

2. Backend setup:
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   uvicorn app.main:app --reload
   ```

3. Frontend setup:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

## Default Credentials

For development/demo purposes:

- **Username**: admin
- **Password**: admin123

## API Endpoints

### Authentication
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/logout` - User logout
- `GET /api/v1/auth/me` - Get current user

### Cases
- `GET /api/v1/cases` - List cases
- `POST /api/v1/cases` - Create case
- `GET /api/v1/cases/{id}` - Get case details
- `PUT /api/v1/cases/{id}` - Update case
- `PATCH /api/v1/cases/{id}/status` - Update status
- `POST /api/v1/cases/{id}/assign` - Assign officer
- `POST /api/v1/cases/{id}/close` - Close case

### Evidence
- `GET /api/v1/evidence` - List evidence
- `POST /api/v1/evidence` - Register evidence
- `GET /api/v1/evidence/{id}` - Get evidence details
- `PATCH /api/v1/evidence/{id}/status` - Update status
- `POST /api/v1/evidence/{id}/transfer` - Transfer custody

### Suspects
- `GET /api/v1/suspects` - List suspects
- `POST /api/v1/suspects` - Create suspect
- `GET /api/v1/suspects/{id}` - Get suspect details
- `PUT /api/v1/suspects/{id}` - Update suspect

### Dashboard
- `GET /api/v1/dashboard/stats` - Dashboard statistics
- `GET /api/v1/analytics/crime-by-type` - Crime statistics
- `GET /api/v1/analytics/case-status-distribution` - Status distribution

## Database Schema

### Core Tables

- **users** - System users with role assignments
- **roles** - User roles with permissions
- **departments** - Organizational departments
- **cases** - Criminal case records
- **incidents** - Individual incident reports
- **suspects** - Suspect profiles
- **case_suspects** - Many-to-many case-suspect links
- **evidence** - Evidence items with barcodes
- **evidence_custody_log** - Chain-of-custody records
- **victims** - Victim information
- **witnesses** - Witness information
- **case_notes** - Investigation notes
- **documents** - File attachments
- **notifications** - User notifications
- **audit_logs** - System activity logs

## Security Features

- JWT-based authentication
- Password hashing with bcrypt
- Role-based access control (RBAC)
- Complete audit logging
- CORS protection
- Input validation with Pydantic

## License

This project is for educational purposes.

## Contributing

Contributions are welcome! Please open an issue or submit a pull request.
