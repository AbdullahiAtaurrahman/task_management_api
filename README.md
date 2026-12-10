# Task Management API

A RESTful Task Management API built with FastAPI, PostgreSQL, and SQLAlchemy. It provides secure user authentication and comprehensive task management features, including categories, tags, filtering, sorting, pagination, and task statistics.

## Features

- User registration and authentication using JWT.
- Secure password hashing.
- Create, retrieve, update, and delete tasks.
- User-specific task ownership and access control.
- Task categories.
- Task tags with many-to-many relationships.
- Filter tasks by completion status and priority.
- Search tasks by title.
- Sort tasks by creation date.
- Paginate task results.
- Task statistics and completion percentage.
- User profile management.
- Database migrations using Alembic.
- Automated testing with pytest.
- Docker and Docker Compose support.

## Technologies Used

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy (Async)
- Alembic
- Pydantic
- PyJWT
- pwdlib
- pytest
- HTTPX
- Docker
- Docker Compose

## Project Architecture

The application follows a layered architecture:

**Router → Service → Repository → Database**

- **Routers:** Handle HTTP requests and responses.
- **Services:** Contain application business logic.
- **Repositories:** Handle database operations.
- **Models:** Define database tables.
- **Schemas:** Validate request data and structure responses.

## Getting Started

### Prerequisites

- Python 3.12 or later
- PostgreSQL
- Git
- Docker Desktop (for containerized setup)

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd task_management_api
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

Configure the following variables using your own credentials:

```env
DATABASE_URL=your_async_postgresql_database_url
TEST_DATABASE_URL=your_test_database_url
SECRET_KEY=your_secret_key
POSTGRES_USER=your_postgres_username
POSTGRES_PASSWORD=your_postgres_password
POSTGRES_DB=task_management_db
```

Never commit your actual `.env` file or expose your secret key.

### 5. Run database migrations

```bash
alembic upgrade head
```

### 6. Start the application

```bash
uvicorn main:app --reload
```

The API will be available at:

`http://localhost:8000`

## Docker Setup

You can also run the application using Docker Compose.

Build and start the containers:

```bash
docker compose up --build
```

For a fresh database, run migrations:

```bash
docker compose run --rm api alembic upgrade head
```

Access the API at:

`http://localhost:8000`

Stop the containers with:

```bash
docker compose down
```

## API Documentation

FastAPI automatically generates interactive API documentation.

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Running Tests

Run the automated test suite with:

```bash
pytest
```

The tests cover authentication, task management, categories, tags, filtering, statistics, and user profile functionality.

## Security

- Passwords are hashed before storage.

- JWT authentication protects private endpoints.

- Users can only access resources they own.

- Environment variables are used for sensitive configuration.

- Environment files are excluded from Git tracking.

License

This project is available for educational and portfolio purposes.
