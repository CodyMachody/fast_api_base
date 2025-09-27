# FastAPI Professional Setup

A production-ready FastAPI application demonstrating best practices for building scalable, secure, and maintainable web APIs.

## 🚀 Features

- **FastAPI Framework**: Modern, fast web framework for building APIs with Python 3.11+
- **Database Integration**: SQLAlchemy ORM with PostgreSQL support
- **Authentication & Authorization**: JWT-based authentication with password hashing
- **API Versioning**: Structured API versioning with `/api/v1/` prefix
- **Error Handling**: Comprehensive error handling with custom exceptions
- **Security**: CORS, security headers, rate limiting, and input validation
- **Testing**: Comprehensive test suite with pytest and test fixtures
- **Docker Support**: Multi-stage Docker build with docker-compose setup
- **Documentation**: Auto-generated API documentation with Swagger UI
- **Code Quality**: Pre-commit hooks, linting, formatting, and type checking

## 📁 Project Structure

```
fastapi-professional-setup/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py          # Application configuration
│   │   ├── database.py        # Database configuration
│   │   ├── security.py        # Authentication & security utilities
│   │   ├── exceptions.py      # Custom exceptions
│   │   └── middleware.py      # Custom middleware
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py           # User model and schemas
│   │   └── item.py           # Item model and schemas
│   └── api/
│       ├── __init__.py
│       └── v1/
│           ├── __init__.py
│           ├── auth.py       # Authentication endpoints
│           ├── users.py      # User management endpoints
│           └── items.py      # Item management endpoints
├── tests/
│   ├── __init__.py
│   ├── conftest.py           # Test configuration and fixtures
│   ├── test_auth.py          # Authentication tests
│   ├── test_users.py         # User management tests
│   ├── test_items.py         # Item management tests
│   └── test_main.py          # Main application tests
├── alembic/                  # Database migrations
├── uploads/                  # File upload directory
├── .env.example             # Environment variables template
├── .gitignore               # Git ignore rules
├── Dockerfile               # Docker configuration
├── docker-compose.yml       # Docker Compose setup
├── docker-compose.test.yml  # Test environment setup
├── nginx.conf               # Nginx configuration
├── init.sql                 # Database initialization
├── pyproject.toml           # Project configuration
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## 🛠️ Installation & Setup

### Prerequisites

- Python 3.11 or higher
- PostgreSQL 12 or higher
- Docker and Docker Compose (optional)

### Local Development

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd fastapi-professional-setup
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Set up database**
   ```bash
   # Create PostgreSQL database
   createdb fastapi_db
   
   # Run migrations (if using Alembic)
   alembic upgrade head
   ```

6. **Run the application**
   ```bash
   uvicorn app.main:app --reload
   ```

The API will be available at `http://localhost:8000`

### Docker Setup

1. **Build and run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

2. **Access the application**
   - API: `http://localhost:8000`
   - Database: `localhost:5432`
   - Redis: `localhost:6379`

## 📚 API Documentation

Once the application is running, you can access:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **OpenAPI Schema**: `http://localhost:8000/openapi.json`

### Key Endpoints

#### Authentication
- `POST /api/v1/auth/register` - Register a new user
- `POST /api/v1/auth/login` - Login with OAuth2 password flow
- `POST /api/v1/auth/login-json` - Login with JSON data
- `GET /api/v1/auth/me` - Get current user information

#### Users
- `GET /api/v1/users/` - List users (with pagination and search)
- `GET /api/v1/users/{user_id}` - Get user by ID
- `PUT /api/v1/users/{user_id}` - Update user
- `DELETE /api/v1/users/{user_id}` - Delete user (soft delete)

#### Items
- `GET /api/v1/items/` - List items (with pagination and filtering)
- `GET /api/v1/items/{item_id}` - Get item by ID
- `POST /api/v1/items/` - Create new item
- `PUT /api/v1/items/{item_id}` - Update item
- `DELETE /api/v1/items/{item_id}` - Delete item (soft delete)
- `GET /api/v1/items/user/{user_id}/items` - Get user's items

#### Health & Info
- `GET /` - Root endpoint with basic info
- `GET /health` - Health check endpoint
- `GET /info` - Detailed application information

## 🧪 Testing

### Run Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_auth.py

# Run with verbose output
pytest -v
```

### Test Database

For testing, the application uses SQLite in-memory database. Test fixtures are provided in `tests/conftest.py`.

## 🔧 Development Tools

### Code Quality

```bash
# Format code
black app/ tests/

# Sort imports
isort app/ tests/

# Lint code
flake8 app/ tests/

# Type checking
mypy app/
```

### Pre-commit Hooks

```bash
# Install pre-commit
pip install pre-commit

# Install hooks
pre-commit install

# Run hooks manually
pre-commit run --all-files
```

## 🚀 Deployment

### Production Considerations

1. **Environment Variables**: Set all required environment variables
2. **Database**: Use production PostgreSQL instance
3. **Security**: Change default secret keys and passwords
4. **HTTPS**: Use reverse proxy (Nginx) with SSL certificates
5. **Monitoring**: Set up logging and monitoring
6. **Scaling**: Use multiple application instances behind load balancer

### Docker Production

```bash
# Build production image
docker build -t fastapi-app .

# Run with production settings
docker run -d \
  -p 8000:8000 \
  -e DATABASE_URL=postgresql://user:pass@host:port/db \
  -e SECRET_KEY=your-secret-key \
  -e DEBUG=False \
  fastapi-app
```

## 🔒 Security Features

- **Password Hashing**: bcrypt for secure password storage
- **JWT Authentication**: Secure token-based authentication
- **CORS Protection**: Configurable cross-origin resource sharing
- **Security Headers**: XSS, CSRF, and clickjacking protection
- **Rate Limiting**: Request rate limiting to prevent abuse
- **Input Validation**: Pydantic models for request validation
- **SQL Injection Protection**: SQLAlchemy ORM prevents SQL injection
- **Environment Security**: Sensitive data in environment variables

## 📈 Performance Features

- **Connection Pooling**: Database connection pooling for efficiency
- **Async Support**: Full async/await support for I/O operations
- **Caching**: Redis integration for caching (optional)
- **Pagination**: Efficient pagination for large datasets
- **Database Indexing**: Proper database indexes for performance
- **Static File Serving**: Efficient static file handling

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/) - The web framework used
- [SQLAlchemy](https://www.sqlalchemy.org/) - The ORM used
- [Pydantic](https://pydantic-docs.helpmanual.io/) - Data validation
- [pytest](https://pytest.org/) - Testing framework
- [Docker](https://www.docker.com/) - Containerization platform

## 📞 Support

For support, email your-email@example.com or create an issue in the repository.