# 🚀 Quick Start Guide

Get your professional FastAPI application running in minutes!

## Option 1: Docker (Recommended for Beginners)

### 1. Start the application with Docker Compose
```bash
# Clone and navigate to the project
cd fastapi-professional-setup

# Start all services (app, database, redis)
docker-compose up --build
```

### 2. Access your application
- **API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### 3. Test the API
```bash
# Register a new user
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "testpassword123",
    "full_name": "Test User"
  }'

# Login
curl -X POST "http://localhost:8000/api/v1/auth/login-json" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "testpassword123"
  }'
```

## Option 2: Local Development Setup

### 1. Prerequisites
- Python 3.11+
- PostgreSQL 12+
- Git

### 2. Setup Environment
```bash
# Clone the repository
git clone <your-repo-url>
cd fastapi-professional-setup

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment
```bash
# Copy environment template
cp .env.example .env

# Edit .env file with your settings
# At minimum, set:
# DATABASE_URL=postgresql://username:password@localhost:5432/fastapi_db
# SECRET_KEY=your-super-secret-key-change-this
```

### 4. Setup Database
```bash
# Create PostgreSQL database
createdb fastapi_db

# The app will create tables automatically on first run
```

### 5. Run the Application
```bash
# Development mode with auto-reload
uvicorn app.main:app --reload

# Or use the Makefile
make run
```

### 6. Access your application
- **API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## Option 3: Using Makefile Commands

```bash
# Install development dependencies
make install-dev

# Run the application
make run

# Run tests
make test

# Format code
make format

# Run all checks
make check
```

## 🧪 Testing the Setup

### Run Tests
```bash
# Using Docker
docker-compose -f docker-compose.test.yml up --build --abort-on-container-exit

# Or locally
pytest
```

### Test API Endpoints
```bash
# Health check
curl http://localhost:8000/health

# Get application info
curl http://localhost:8000/info

# Register user
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "username": "user", "password": "password123", "full_name": "User"}'
```

## 📚 Next Steps

1. **Explore the API**: Visit http://localhost:8000/docs
2. **Read the Documentation**: Check README.md for detailed information
3. **Run Tests**: Ensure everything works with `pytest`
4. **Customize**: Modify the code to fit your needs
5. **Deploy**: Follow the deployment guide in README.md

## 🆘 Troubleshooting

### Common Issues

**Port already in use:**
```bash
# Kill process using port 8000
lsof -ti:8000 | xargs kill -9
```

**Database connection issues:**
```bash
# Check if PostgreSQL is running
pg_isready

# Check database exists
psql -l | grep fastapi_db
```

**Docker issues:**
```bash
# Clean up Docker containers
docker-compose down
docker system prune -f

# Rebuild
docker-compose up --build
```

### Getting Help

- Check the logs: `docker-compose logs -f`
- Review the README.md for detailed documentation
- Check the API documentation at http://localhost:8000/docs
- Run tests to verify setup: `pytest`

## 🎉 You're Ready!

Your professional FastAPI application is now running! Start building your API endpoints and enjoy the benefits of this production-ready setup.