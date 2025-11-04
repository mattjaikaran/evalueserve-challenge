# PearlCard Fare Calculator

A full-stack application for calculating metro fares using Django REST API backend and Next.js frontend.

## Architecture

- **Backend**: Django + Django Ninja + PostgreSQL
- **Frontend**: Next.js 15+ + TypeScript + Tailwind CSS + shadcn/ui
- **State Management**: Zustand with multiple slices
- **API Client**: React Query + Axios
- **Forms**: React Hook Form + Zod validation
- **Containerization**: Docker + Docker Compose

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Bun (for local frontend development)

### Running with Docker

1. Clone the repository:

```bash
git clone <repository-url>
cd evalueserve
```

2. Start all services:

```bash
cd backend
docker-compose up --build
```

This will start:

- PostgreSQL database on port 5432
- Django API on port 8000
- Next.js frontend on port 3000

3. Access the application:

- Frontend: http://localhost:3000
- API: http://localhost:8000
- API Documentation: http://localhost:8000/api/docs

### Local Development

#### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -e .
python manage.py migrate
python manage.py runserver
```

#### Frontend

```bash
cd frontend
bun install
bun run dev
```

## Project Structure

```
evalueserve/
├── backend/                 # Django backend
│   ├── api/                # Django project settings
│   ├── core/               # Core app (users, auth)
│   ├── pearlcard/          # PearlCard app (zones, stations, fares)
│   ├── todos/              # Example todos app
│   ├── docker-compose.yml  # Docker configuration
│   └── Dockerfile          # Backend Docker image
├── frontend/               # Next.js frontend
│   ├── src/
│   │   ├── app/           # Next.js app router
│   │   ├── components/    # React components
│   │   ├── hooks/         # Custom React hooks
│   │   ├── lib/           # Utilities and configurations
│   │   ├── services/      # API services
│   │   ├── store/         # Zustand store with slices
│   │   ├── types/         # TypeScript type definitions
│   │   └── utils/         # Utility functions
│   ├── Dockerfile         # Development Docker image
│   └── Dockerfile.prod    # Production Docker image
└── README.md
```

## Store Architecture

The frontend uses a unified Zustand store with multiple slices and Redux DevTools integration:

- **Journey Slice**: Manages journey data and fare calculations
- **UI Slice**: Handles UI state, notifications, theme
- **Data Slice**: Manages zones, stations, and fare rules

```typescript
// Usage
import { useJourneyStore, useUIStore, useDataStore } from "@/store";

// In components
const { journeys, setJourneys } = useJourneyStore();
const { addNotification } = useUIStore();
const { zones, getZoneById } = useDataStore();
```

### 🛠️ Redux DevTools Integration

- Install [Redux DevTools Extension](https://chrome.google.com/webstore/detail/redux-devtools/lmhkpmbekcpmknklioeibfkpmmfibljd)
- Open DevTools → Redux tab → Select "PearlCard-Store"
- All actions are properly named (e.g., `journey/setJourneys`, `ui/addNotification`)
- Development utilities available in console: `window.storeUtils.logState()`
- See `frontend/STORE_DEBUGGING.md` for detailed debugging guide

## API Endpoints

- `GET /api/zones/` - List all zones
- `GET /api/stations/` - List all stations
- `GET /api/fare-rules/` - List all fare rules
- `POST /api/journeys/calculate-fares/` - Calculate fares for journeys

## Environment Variables

### Backend (.env)

```
DEBUG=1
SECRET_KEY=your-secret-key
DB_NAME=pearlcard_db
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=postgres
DB_PORT=5432
```

### Frontend (.env.local)

```
NEXT_PUBLIC_API_URL=http://localhost:8000
NODE_ENV=development
```

## Development Features

- Hot reloading for both frontend and backend
- TypeScript support with strict type checking
- ESLint and Prettier for code formatting
- React Query for API state management
- Form validation with Zod schemas
- Responsive design with Tailwind CSS
- Component library with shadcn/ui

## Testing

The project includes comprehensive test suites for both backend and frontend with high coverage.

### Backend Testing

The backend has extensive test coverage including:
- **Service Tests**: Fare calculation logic, journey processing
- **Controller Tests**: API endpoint functionality
- **Model Tests**: Database model validation
- **Integration Tests**: End-to-end API workflows

```bash
cd backend
# Run all tests
python -m pytest

# Run with coverage
python -m pytest --cov=. --cov-report=html

# Run specific test file
python -m pytest pearlcard/tests/test_fare_service.py

# Run tests with verbose output
python -m pytest -v
```

**Backend Test Coverage**: 6 comprehensive test files covering all core functionality

### Frontend Testing

The frontend includes comprehensive tests for:
- **Component Tests**: UI component behavior and rendering
- **Hook Tests**: Custom React hooks functionality
- **Service Tests**: API service calls and error handling
- **Store Tests**: Zustand state management
- **Utility Tests**: Helper functions and formatters
- **Integration Tests**: Component interactions

```bash
cd frontend
# Run all tests
bun test

# Run tests in watch mode
bun test --watch

# Run tests with coverage
bun test --coverage

# Run specific test file
bun test src/components/__tests__/fare-results.test.tsx

# Run tests matching pattern
bun test --testNamePattern="should calculate fares"
```

**Frontend Test Coverage**:
- ✅ Components: `FareResults`, `JourneyForm`, `Home` page
- ✅ Hooks: `useLocalStorage`, `useJourneyQueries`
- ✅ Services: `journey-service` API calls
- ✅ Store: `journey-slice`, `data-slice` state management
- ✅ Utils: `format` currency formatting

### Test Structure

```
frontend/src/
├── __tests__/              # Global test utilities
├── components/__tests__/    # Component tests
├── hooks/__tests__/        # Hook tests
├── services/__tests__/     # Service tests
├── store/__tests__/        # Store tests
├── utils/__tests__/        # Utility tests
├── test-setup.ts          # Test configuration
└── test-utils.tsx         # Test helpers

backend/
├── core/tests/            # Core app tests
├── pearlcard/tests/       # PearlCard app tests
└── conftest.py           # Test configuration
```

### Running All Tests

```bash
# Backend tests
cd backend && python -m pytest

# Frontend tests
cd frontend && bun test

# Or run both from root
./scripts/test-all.sh
```

## Production Deployment

1. Update environment variables for production
2. Use production Docker Compose:

```bash
docker-compose -f docker-compose.prod.yml up --build
```

## Contributing

1. Follow the existing code structure
2. Use TypeScript for type safety
3. Follow the component-based architecture
4. Write tests for new features
5. Use conventional commit messages

## License

MIT License
