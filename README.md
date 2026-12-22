# WorkPlus AI (WorkPlusAI)

**AI + Human Work Orchestration Platform**

WorkPlus AI is an AI-powered work orchestration platform designed to help businesses—starting with IT and software companies—manage daily work, analyze employee reports, understand project progress, and improve task planning.

## Vision

Build a platform where employees, managers, and AI assistants work together to improve organizational productivity and operational visibility.

## Initial Target Market

- Industry: IT and Software Companies
- Company Size: 10–50 Employees
- Primary Value: AI-powered work analysis and task planning

## Core Features

- Organization and user management
- Role-based access control
- Structured daily work reports
- AI conversational reporting
- Individual, team, and project analysis
- Automatic and on-demand AI analysis
- AI task recommendations
- Individual and bulk manager approvals
- Task and project management
- Operational analytics

## Technology Stack

### Frontend
- React
- TypeScript
- Vite
- Tailwind CSS
- React Router
- TanStack Query
- React Hook Form & Zod
- Recharts
- Lucide Icons

### Backend
- Python
- FastAPI
- SQLAlchemy

### Database
- PostgreSQL

### Development
- Git
- GitHub
- Docker
- Pytest

## Architecture

WorkPlus AI starts with a modular monolith architecture.

AI providers will be accessed through a provider-independent AI Gateway.

Important business rules, calculations, permissions, and approvals remain controlled by application code.

AI recommendations require the configured human approval process.

## Project Structure

- `frontend/` — React + TypeScript + Vite frontend application (Phase 1 UI foundation preview)
- `backend/` — FastAPI backend service scaffold (`app/main.py`, `requirements.txt`)
- Root documentation files — Product requirements, roadmap, roles, feature list, and acceptance criteria

## Project Status

**Current stage:** Product documentation, initial FastAPI backend scaffold, and Phase 1 frontend foundation preview (unauthenticated, no backend integration connected yet).

No production deployment is currently authorized.

## Documentation

- `PRODUCT_REQUIREMENTS.md` — Product requirements
- `PRODUCT_ROADMAP.md` — Development roadmap
- `USER_ROLES.md` — Roles and permissions
- `FEATURE_LIST.md` — Planned features and priorities
- `ACCEPTANCE_CRITERIA.md` — Feature completion requirements

## Development Principles

- Security first.
- Human approval for important decisions.
- Free and local development tools initially.
- Organization-level data isolation.
- Automated testing.
- Incremental development.
- No production changes without explicit approval.

## License

License to be decided before public distribution.
