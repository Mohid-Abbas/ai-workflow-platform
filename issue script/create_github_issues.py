#!/usr/bin/env python3
"""
GitHub Issue Creator Script for AI Workflow Automation Platform
Adds issues one by one with random delays (3-8 minutes) to simulate natural contribution activity.
Includes network waiting logic and progress saving for resilience.
"""

import os
import time
import random
import json
import socket
import requests
from github import Github
from datetime import datetime

# Configuration
GITHUB_TOKEN = os.getenv('GITHUB_TOKEN')  # Set your GitHub token as environment variable
REPO_NAME = 'Mohid-Abbas/ai-workflow-platform'  # Repository name
MIN_DELAY = 3 * 60  # Minimum delay in seconds (3 minutes)
MAX_DELAY = 10 * 60  # Maximum delay in seconds (10 minutes)
PROGRESS_FILE = 'issue_creation_progress.json'  # File to track progress
NETWORK_CHECK_INTERVAL = 30  # Check network every 30 seconds when disconnected

# All issues data for AI Workflow Automation Platform
ISSUES_DATA = [
    # COMPLETED ISSUES (34)
    {
        'title': 'Set Up FastAPI Application with Modular Structure',
        'body': '''## Description
Created FastAPI application with modular routing structure, root endpoint, and dashboard placeholder.

## Implementation Details
- Created FastAPI app instance with project name and OpenAPI configuration
- Implemented modular routing with separate API routers
- Added root endpoint with welcome message
- Added dashboard placeholder endpoint
- Configured automatic API documentation generation

## Files Changed
- `backend/app/main.py`

## Status
✅ Completed''',
        'labels': ['completed', 'infrastructure'],
        'state': 'closed'
    },
    {
        'title': 'Implement CORS Middleware Configuration',
        'body': '''## Description
Added CORS middleware to allow cross-origin requests from web browsers.

## Implementation Details
- Configured CORSMiddleware with wildcard origins
- Added credentials support
- Allowed all HTTP methods and headers
- Integrated middleware in FastAPI app setup

## Files Changed
- `backend/app/main.py`

## Status
✅ Completed''',
        'labels': ['completed', 'security'],
        'state': 'closed'
    },
    {
        'title': 'Create Database Models with SQLAlchemy',
        'body': '''## Description
Implemented SQLAlchemy ORM models for User, Workflow, Execution, and Webhook entities.

## Implementation Details
- Created User model with email, hashed_password, is_active fields
- Created Workflow model with name, config, created_at, owner_id
- Created Execution model with workflow_id, status, timestamps, logs
- Created Webhook model with endpoint, payload, status_code, retry_count
- Added relationships between models
- Configured timezone-aware datetime fields

## Files Changed
- `backend/app/models.py`

## Status
✅ Completed''',
        'labels': ['completed', 'database'],
        'state': 'closed'
    },
    {
        'title': 'Set Up PostgreSQL Database Connection',
        'body': '''## Description
Configured SQLAlchemy engine and session management for PostgreSQL database.

## Implementation Details
- Created database engine with connection string
- Configured SessionLocal with proper session management
- Implemented get_db dependency for request-scoped sessions
- Added session cleanup in finally block
- Integrated with settings configuration

## Files Changed
- `backend/app/core/database.py`

## Status
✅ Completed''',
        'labels': ['completed', 'database'],
        'state': 'closed'
    },
    {
        'title': 'Implement Environment Configuration with Pydantic',
        'body': '''## Description
Created Settings class using Pydantic BaseSettings with environment variable support.

## Implementation Details
- Configured project name, API version, and JWT settings
- Added PostgreSQL connection parameters
- Implemented DATABASE_URL validator for automatic connection string assembly
- Added .env file support
- Configured case sensitivity settings

## Files Changed
- `backend/app/core/config.py`

## Status
✅ Completed''',
        'labels': ['completed', 'configuration'],
        'state': 'closed'
    },
    {
        'title': 'Implement JWT Authentication Endpoints',
        'body': '''## Description
Created OAuth2 password flow authentication with token endpoint and user dependency.

## Implementation Details
- Implemented /token endpoint for login
- Added OAuth2PasswordBearer token scheme
- Created get_current_user dependency for protected routes
- Implemented placeholder authentication (admin/password)
- Added proper error handling for invalid credentials

## Files Changed
- `backend/app/api/auth.py`

## Status
✅ Completed''',
        'labels': ['completed', 'authentication'],
        'state': 'closed'
    },
    {
        'title': 'Create Workflow CRUD API Endpoints',
        'body': '''## Description
Implemented full CRUD operations for workflows with Pydantic schemas and user isolation.

## Implementation Details
- Created WorkflowCreate, WorkflowRead Pydantic models
- Implemented POST / for workflow creation
- Added GET / for listing user workflows with pagination
- Implemented GET /{id} for single workflow retrieval
- Added POST /{id}/execute for manual workflow execution
- Implemented user ownership filtering
- Added proper error handling for not found cases

## Files Changed
- `backend/app/api/workflows.py`

## Status
✅ Completed''',
        'labels': ['completed', 'api'],
        'state': 'closed'
    },
    {
        'title': 'Implement Webhook Receiver Endpoints',
        'body': '''## Description
Created webhook endpoints for receiving external service callbacks and status checking.

## Implementation Details
- Implemented POST /webhooks/incoming/{token} for webhook triggers
- Added webhook logging to database
- Implemented GET /webhooks/status/{id} for delivery status
- Added proper error handling for missing webhooks

## Files Changed
- `backend/app/api/webhooks.py`

## Status
✅ Completed''',
        'labels': ['completed', 'api'],
        'state': 'closed'
    },
    {
        'title': 'Create Analytics and Monitoring Endpoints',
        'body': '''## Description
Implemented analytics endpoints for metrics, execution history, and data sync triggers.

## Implementation Details
- Created GET /analytics/metrics for workflow statistics
- Implemented GET /analytics/executions for execution history
- Added POST /analytics/sync for triggering data synchronization
- Integrated MonitorService and SyncService
- Added database querying for execution logs

## Files Changed
- `backend/app/api/analytics.py`

## Status
✅ Completed''',
        'labels': ['completed', 'monitoring'],
        'state': 'closed'
    },
    {
        'title': 'Implement Monitor Service for Health and Stats',
        'body': '''## Description
Created MonitorService for health checks and workflow execution statistics.

## Implementation Details
- Implemented check_health method for service status
- Added get_stats method for execution metrics
- Calculated success rate from execution data
- Integrated database queries for real-time statistics
- Added proper session management

## Files Changed
- `backend/app/services/monitor_service.py`

## Status
✅ Completed''',
        'labels': ['completed', 'monitoring'],
        'state': 'closed'
    },
    {
        'title': 'Implement Sync Service for Data Integration',
        'body': '''## Description
Created SyncService for handling data synchronization between different services.

## Implementation Details
- Implemented sync_data method for source-destination sync
- Added logging for sync operations
- Configured flexible source and destination parameters
- Added status reporting for sync operations

## Files Changed
- `backend/app/services/sync_service.py`

## Status
✅ Completed''',
        'labels': ['completed', 'integration'],
        'state': 'closed'
    },
    {
        'title': 'Create Docker Configuration for Backend',
        'body': '''## Description
Implemented Dockerfile for containerized backend deployment.

## Implementation Details
- Created optimized Dockerfile for Python backend
- Configured .dockerignore for smaller images
- Set up proper working directory and dependencies
- Configured command for running the application

## Files Changed
- `backend/Dockerfile`, `backend/.dockerignore`

## Status
✅ Completed''',
        'labels': ['completed', 'deployment'],
        'state': 'closed'
    },
    {
        'title': 'Create Docker Compose Configuration',
        'body': '''## Description
Implemented docker-compose.yml for full-stack deployment with all services.

## Implementation Details
- Configured backend service with build and ports
- Added PostgreSQL service with environment variables
- Configured Redis service for caching
- Added n8n service for workflow automation
- Set up volume mounting for data persistence
- Configured service dependencies and networks

## Files Changed
- `docker-compose.yml`

## Status
✅ Completed''',
        'labels': ['completed', 'deployment'],
        'state': 'closed'
    },
    {
        'title': 'Create Database Initialization Script',
        'body': '''## Description
Implemented SQL script for database schema initialization and user setup.

## Implementation Details
- Created database and user creation commands
- Added privilege granting for database access
- Configured proper SQL syntax for PostgreSQL
- Set up initial database structure

## Files Changed
- `init-db.sql`

## Status
✅ Completed''',
        'labels': ['completed', 'database'],
        'state': 'closed'
    },
    {
        'title': 'Create n8n Workflow Templates',
        'body': '''## Description
Implemented pre-built n8n workflow templates for common automation scenarios.

## Implementation Details
- Created Gmail to Slack notification workflow
- Added Notion to Google Sheets backup workflow
- Implemented error handling template with retry logic
- Created webhook trigger workflow template
- Configured proper JSON structure for n8n import

## Files Changed
- `n8n_workflows/gmail_to_slack.json`
- `n8n_workflows/notion_to_sheets.json`
- `n8n_workflows/error_handling_template.json`
- `n8n_workflows/webhook_trigger.json`

## Status
✅ Completed''',
        'labels': ['completed', 'automation'],
        'state': 'closed'
    },
    {
        'title': 'Implement Workflow Execution Mock',
        'body': '''## Description
Added mock workflow execution logic for testing and demonstration.

## Implementation Details
- Created Execution record with running status
- Added initial log entry for execution tracking
- Implemented execution ID return for monitoring
- Set up database transaction for execution creation

## Files Changed
- `backend/app/api/workflows.py`

## Status
✅ Completed''',
        'labels': ['completed', 'feature'],
        'state': 'closed'
    },
    {
        'title': 'Add API Router Integration',
        'body': '''## Description
Integrated all API routers with proper prefixes and tags in main FastAPI app.

## Implementation Details
- Included auth router with /api/v1/auth prefix
- Added workflows router with /api/v1/workflows prefix
- Configured analytics router with /api/v1/analytics prefix
- Included webhooks router with /webhooks prefix
- Added proper tags for API documentation organization

## Files Changed
- `backend/app/main.py`

## Status
✅ Completed''',
        'labels': ['completed', 'infrastructure'],
        'state': 'closed'
    },
    {
        'title': 'Implement Database Table Auto-Creation',
        'body': '''## Description
Added automatic table creation on application startup using SQLAlchemy metadata.

## Implementation Details
- Configured Base.metadata.create_all with engine binding
- Ensures all models are created as database tables
- Added to application startup sequence
- Supports development and testing workflows

## Files Changed
- `backend/app/main.py`

## Status
✅ Completed''',
        'labels': ['completed', 'database'],
        'state': 'closed'
    },
    {
        'title': 'Create Environment Configuration Template',
        'body': '''## Description
Implemented .env.example file with all required environment variables documented.

## Implementation Details
- Added database connection parameters
- Included JWT secret key configuration
- Added application settings
- Documented all environment variables with comments
- Provided example values for development

## Files Changed
- `.env.example`

## Status
✅ Completed''',
        'labels': ['completed', 'configuration'],
        'state': 'closed'
    },
    {
        'title': 'Implement User Workflow Isolation',
        'body': '''## Description
Added user ownership filtering to ensure users can only access their own workflows.

## Implementation Details
- Added owner_id field to Workflow model
- Implemented user filtering in workflow listing
- Added ownership check in single workflow retrieval
- Integrated get_current_user dependency for authentication
- Ensured data isolation between users

## Files Changed
- `backend/app/models.py`, `backend/app/api/workflows.py`

## Status
✅ Completed''',
        'labels': ['completed', 'security'],
        'state': 'closed'
    },
    {
        'title': 'Add Workflow Configuration JSON Storage',
        'body': '''## Description
Implemented JSON column for storing flexible workflow configurations.

## Implementation Details
- Added config column with JSON type to Workflow model
- Supports complex nested workflow structures
- Enables storage of n8n workflow definitions
- Provides flexibility for different workflow types

## Files Changed
- `backend/app/models.py`

## Status
✅ Completed''',
        'labels': ['completed', 'database'],
        'state': 'closed'
    },
    {
        'title': 'Implement Execution Logging',
        'body': '''## Description
Added JSON logging field for storing detailed execution logs and metadata.

## Implementation Details
- Added logs column with JSON type to Execution model
- Supports structured log data storage
- Enables detailed execution tracking
- Provides flexibility for different log formats

## Files Changed
- `backend/app/models.py`

## Status
✅ Completed''',
        'labels': ['completed', 'logging'],
        'state': 'closed'
    },
    {
        'title': 'Create Webhook Retry Counter',
        'body': '''## Description
Implemented retry counter field for tracking webhook delivery attempts.

## Implementation Details
- Added retry_count column to Webhook model
- Supports tracking failed webhook deliveries
- Enables retry logic implementation
- Provides visibility into webhook reliability

## Files Changed
- `backend/app/models.py`

## Status
✅ Completed''',
        'labels': ['completed', 'feature'],
        'state': 'closed'
    },
    {
        'title': 'Add Timestamp Auto-Generation',
        'body': '''## Description
Implemented automatic timestamp generation for workflow and execution records.

## Implementation Details
- Added server_default=func.now() for created_at fields
- Configured timezone-aware datetime handling
- Ensures consistent timestamp creation
- Supports audit trails and time-based queries

## Files Changed
- `backend/app/models.py`

## Status
✅ Completed''',
        'labels': ['completed', 'database'],
        'state': 'closed'
    },
    {
        'title': 'Implement Pydantic Response Models',
        'body': '''## Description
Created Pydantic models for request/response validation and serialization.

## Implementation Details
- Created WorkflowBase with common fields
- Implemented WorkflowCreate for input validation
- Added WorkflowRead for response serialization
- Configured from_attributes for ORM mode
- Ensured type safety and validation

## Files Changed
- `backend/app/api/workflows.py`

## Status
✅ Completed''',
        'labels': ['completed', 'validation'],
        'state': 'closed'
    },
    {
        'title': 'Add Pagination Support',
        'body': '''## Description
Implemented pagination parameters for workflow listing endpoint.

## Implementation Details
- Added skip and limit parameters to read_workflows
- Configured default values for pagination
- Supports efficient data retrieval for large datasets
- Enables frontend pagination implementation

## Files Changed
- `backend/app/api/workflows.py`

## Status
✅ Completed''',
        'labels': ['completed', 'feature'],
        'state': 'closed'
    },
    {
        'title': 'Create Project Documentation',
        'body': '''## Description
Implemented comprehensive README with architecture, setup instructions, and API documentation.

## Implementation Details
- Added project overview and key features
- Included system architecture diagram with Mermaid
- Documented tech stack and project structure
- Provided detailed setup instructions for Docker and manual deployment
- Added API endpoint documentation with examples
- Included n8n workflow descriptions and integration details
- Documented error handling and performance metrics
- Added future enhancement roadmap

## Files Changed
- `README.md`

## Status
✅ Completed''',
        'labels': ['completed', 'documentation'],
        'state': 'closed'
    },
    {
        'title': 'Implement Git Configuration',
        'body': '''## Description
Added .gitattributes and .gitignore for proper version control configuration.

## Implementation Details
- Configured .gitattributes for line ending handling
- Added comprehensive .gitignore for Python, Docker, and IDE files
- Excluded sensitive files and build artifacts
- Configured proper file encoding settings

## Files Changed
- `.gitattributes`, `.gitignore`

## Status
✅ Completed''',
        'labels': ['completed', 'infrastructure'],
        'state': 'closed'
    },
    {
        'title': 'Add License File',
        'body': '''## Description
Implemented MIT License file for open-source distribution.

## Implementation Details
- Added standard MIT License text
- Configured for free use and modification
- Included copyright and permission notice
- Supports commercial and educational use

## Files Changed
- `LICENSE`

## Status
✅ Completed''',
        'labels': ['completed', 'legal'],
        'state': 'closed'
    },
    {
        'title': 'Create Backend Requirements File',
        'body': '''## Description
Implemented requirements.txt with all necessary Python dependencies.

## Implementation Details
- Added FastAPI and Uvicorn for web server
- Included SQLAlchemy for database ORM
- Added Pydantic and pydantic-settings for configuration
- Configured database drivers (psycopg2-binary)
- Included authentication libraries (python-jose, passlib)
- Added security dependencies (python-multipart, bcrypt)

## Files Changed
- `backend/requirements.txt`

## Status
✅ Completed''',
        'labels': ['completed', 'dependencies'],
        'state': 'closed'
    },
    {
        'title': 'Implement Mock Authentication System',
        'body': '''## Description
Created placeholder authentication system for development and testing.

## Implementation Details
- Implemented hardcoded admin/password authentication
- Added dummy token generation
- Created mock user object for dependency injection
- Supports development without full user management
- Provides foundation for real authentication implementation

## Files Changed
- `backend/app/api/auth.py`

## Status
✅ Completed''',
        'labels': ['completed', 'authentication'],
        'state': 'closed'
    },
    {
        'title': 'Add Webhook Payload Logging',
        'body': '''## Description
Implemented webhook payload storage for debugging and audit purposes.

## Implementation Details
- Added payload field to Webhook model
- Stores incoming webhook data as JSON
- Enables webhook replay and debugging
- Supports audit trail requirements

## Files Changed
- `backend/app/models.py`, `backend/app/api/webhooks.py`

## Status
✅ Completed''',
        'labels': ['completed', 'logging'],
        'state': 'closed'
    },
    {
        'title': 'Create Health Check Endpoint',
        'body': '''## Description
Implemented basic health check through MonitorService for service monitoring.

## Implementation Details
- Added check_health method returning service status
- Included database connectivity check
- Provides simple health monitoring
- Supports load balancer health checks

## Files Changed
- `backend/app/services/monitor_service.py`

## Status
✅ Completed''',
        'labels': ['completed', 'monitoring'],
        'state': 'closed'
    },
    {
        'title': 'Implement Success Rate Calculation',
        'body': '''## Description
Added success rate calculation in monitoring service for workflow analytics.

## Implementation Details
- Calculated success rate from total vs failed executions
- Handled division by zero for empty datasets
- Provides key performance metric
- Supports dashboard analytics

## Files Changed
- `backend/app/services/monitor_service.py`

## Status
✅ Completed''',
        'labels': ['completed', 'monitoring'],
        'state': 'closed'
    },
    {
        'title': 'Add Execution History Query',
        'body': '''## Description
Implemented execution history endpoint with database querying and limit.

## Implementation Details
- Added database query for Execution records
- Configured limit parameter for result size
- Supports recent execution retrieval
- Enables execution timeline visualization

## Files Changed
- `backend/app/api/analytics.py`

## Status
✅ Completed''',
        'labels': ['completed', 'api'],
        'state': 'closed'
    },
    {
        'title': 'Implement Sync Service Status Reporting',
        'body': '''## Description
Added status reporting for data synchronization operations.

## Implementation Details
- Returns sync status with source and destination
- Provides operation confirmation
- Supports sync monitoring
- Enables integration testing

## Files Changed
- `backend/app/services/sync_service.py`

## Status
✅ Completed''',
        'labels': ['completed', 'integration'],
        'state': 'closed'
    },
    {
        'title': 'Create Project Structure',
        'body': '''## Description
Implemented proper project structure with organized directories and modules.

## Implementation Details
- Created backend/app directory structure
- Organized API routes in separate modules
- Separated core configuration and database logic
- Organized services in dedicated directory
- Added proper __init__.py files for Python packages
- Structured n8n workflows directory
- Organized documentation in docs folder

## Files Changed
- (entire project structure)

## Status
✅ Completed''',
        'labels': ['completed', 'infrastructure'],
        'state': 'closed'
    },
    
    # UNCOMPLETED ISSUES (7)
    {
        'title': 'Implement Real JWT Authentication with User Management',
        'body': '''## Description
Replace mock authentication with real JWT token generation, user registration, and proper password hashing.

## Requirements
- Implement user registration endpoint with email validation
- Add proper password hashing with bcrypt
- Implement real JWT token generation and validation
- Add token refresh mechanism
- Implement user profile management
- Add password reset functionality
- Replace mock authentication in all endpoints

## Priority
High

## Labels
authentication, security, feature''',
        'labels': ['authentication', 'security', 'feature'],
        'state': 'open'
    },
    {
        'title': 'Add Redis Integration for Caching and Queues',
        'body': '''## Description
Integrate Redis for workflow result caching, session storage, and background job queues.

## Requirements
- Add Redis connection configuration
- Implement workflow execution result caching
- Add session storage for JWT tokens
- Integrate Redis Queue for background jobs
- Implement cache invalidation strategies
- Add Redis health monitoring

## Priority
High

## Labels
caching, performance, feature''',
        'labels': ['caching', 'performance', 'feature'],
        'state': 'open'
    },
    {
        'title': 'Implement Real n8n Integration',
        'body': '''## Description
Add real n8n API integration for workflow execution, status monitoring, and webhook management.

## Requirements
- Integrate n8n REST API client
- Implement workflow execution trigger
- Add execution status polling
- Implement webhook registration with n8n
- Add workflow import/export functionality
- Implement n8n credential management

## Priority
High

## Labels
integration, automation, feature''',
        'labels': ['integration', 'automation', 'feature'],
        'state': 'open'
    },
    {
        'title': 'Add Real Workflow Execution Engine',
        'body': '''## Description
Replace mock workflow execution with real execution engine that processes workflow configurations.

## Requirements
- Implement workflow configuration parser
- Add step-by-step execution engine
- Implement conditional logic and branching
- Add error handling and retry logic
- Implement execution timeout management
- Add real execution logging

## Priority
High

## Labels
automation, feature, enhancement''',
        'labels': ['automation', 'feature', 'enhancement'],
        'state': 'open'
    },
    {
        'title': 'Implement Multi-Service Integration Layer',
        'body': '''## Description
Add integration layer for connecting to external services like Gmail, Slack, Notion, Google Sheets.

## Requirements
- Implement service authentication handlers
- Add API client abstractions for each service
- Implement rate limiting and quota management
- Add service-specific data transformers
- Implement webhook signature verification
- Add service health monitoring

## Priority
Medium

## Labels
integration, feature, enhancement''',
        'labels': ['integration', 'feature', 'enhancement'],
        'state': 'open'
    },
    {
        'title': 'Add Visual Workflow Builder Frontend',
        'body': '''## Description
Create React-based drag-and-drop interface for visually building and editing workflows.

## Requirements
- Implement React frontend with drag-and-drop library
- Create visual node editor for workflow design
- Add workflow canvas with connection lines
- Implement property editor for node configuration
- Add workflow validation and testing
- Integrate with backend API

## Priority
Medium

## Labels
frontend, ux, feature''',
        'labels': ['frontend', 'ux', 'feature'],
        'state': 'open'
    },
    {
        'title': 'Implement Advanced Error Handling and Retry Logic',
        'body': '''## Description
Add sophisticated error handling with exponential backoff, circuit breakers, and dead letter queues.

## Requirements
- Implement exponential backoff retry strategy
- Add circuit breaker pattern for failing services
- Implement dead letter queue for failed executions
- Add error classification (transient vs permanent)
- Implement alert notifications for failures
- Add automatic recovery mechanisms

## Priority
Medium

## Labels
error-handling, reliability, feature''',
        'labels': ['error-handling', 'reliability', 'feature'],
        'state': 'open'
    },
    
    # OPEN ISSUES (21) - Mix of bugs and features
    {
        'title': 'Fix Missing User Registration Endpoint',
        'body': '''## Bug Description
No user registration endpoint exists. Users cannot create accounts.

## Current Behavior
Only mock admin user is available through hardcoded credentials:
```python
if form_data.username != "admin" or form_data.password != "password":
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
```

## Expected Behavior
- Add POST /api/v1/auth/register endpoint
- Implement email validation and uniqueness check
- Add password strength validation
- Send confirmation email (optional)
- Return user data and authentication token

## Proposed Implementation
```python
@router.post("/register")
async def register_user(user_data: UserCreate, db: Session = Depends(get_db)):
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user with hashed password
    hashed_password = get_password_hash(user_data.password)
    new_user = User(email=user_data.email, hashed_password=hashed_password)
    db.add(new_user)
    db.commit()
    
    return {"message": "User registered successfully", "user_id": new_user.id}
```

## Files Affected
- `backend/app/api/auth.py`
- `backend/app/models.py`

## Priority
High

## Labels
bug, authentication, feature''',
        'labels': ['bug', 'authentication', 'feature'],
        'state': 'open'
    },
    {
        'title': 'Add Missing Password Hashing',
        'body': '''## Bug Description
Passwords are stored in plain text without hashing. Major security vulnerability.

## Current Behavior
User model has hashed_password field but no hashing implementation in auth endpoints.

## Expected Behavior
- Implement bcrypt password hashing
- Add password hashing before storage
- Implement password verification during login
- Add password strength validation
- Implement password salt management

## Proposed Implementation
```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

# In registration endpoint
hashed_password = get_password_hash(user_data.password)
new_user = User(email=user_data.email, hashed_password=hashed_password)

# In login endpoint
if not verify_password(form_data.password, user.hashed_password):
    raise HTTPException(status_code=401, detail="Incorrect password")
```

## Files Affected
- `backend/app/api/auth.py`
- `backend/app/models.py`

## Priority
High

## Labels
bug, security''',
        'labels': ['bug', 'security'],
        'state': 'open'
    },
    {
        'title': 'Fix Missing Token Expiration',
        'body': '''## Bug Description
JWT tokens have no expiration time. Tokens remain valid indefinitely.

## Current Behavior
Tokens are generated without expiration claims:
```python
return {"access_token": "dummy_token", "token_type": "bearer"}
```

## Expected Behavior
- Add expiration time to JWT tokens
- Implement token refresh mechanism
- Add token blacklist for logout
- Implement sliding session expiration
- Add token validation middleware

## Proposed Implementation
```python
from datetime import timedelta, datetime
from jose import JWTError, jwt

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=30)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# In login endpoint
access_token_expires = timedelta(minutes=30)
access_token = create_access_token(
    data={"sub": user.email}, expires_delta=access_token_expires
)
```

## Files Affected
- `backend/app/api/auth.py`
- `backend/app/core/config.py`

## Priority
High

## Labels
bug, security''',
        'labels': ['bug', 'security'],
        'state': 'open'
    },
    {
        'title': 'Add Missing Workflow Validation',
        'body': '''## Bug Description
No validation for workflow configuration JSON. Invalid configurations can be stored.

## Current Behavior
Any JSON is accepted without schema validation:
```python
@router.post("/", response_model=WorkflowRead)
def create_workflow(workflow: WorkflowCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_workflow = Workflow(name=workflow.name, config=workflow.config, owner_id=current_user["id"])
    db.add(db_workflow)
    db.commit()
    db.refresh(db_workflow)
    return db_workflow
```

## Expected Behavior
- Implement JSON schema validation for workflow configs
- Add required field validation
- Implement data type validation
- Add custom business rule validation
- Return detailed validation errors

## Proposed Implementation
```python
from pydantic import validator
from typing import Dict, Any

class WorkflowCreate(BaseModel):
    name: str
    config: Dict[str, Any]
    
    @validator('name')
    def name_must_not_be_empty(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError('Workflow name cannot be empty')
        return v
    
    @validator('config')
    def config_must_have_required_fields(cls, v):
        required_fields = ['trigger', 'actions']
        for field in required_fields:
            if field not in v:
                raise ValueError(f'Workflow config must contain {field}')
        return v
```

## Files Affected
- `backend/app/api/workflows.py`

## Priority
High

## Labels
bug, validation''',
        'labels': ['bug', 'validation'],
        'state': 'open'
    },
    {
        'title': 'Fix Missing Workflow Delete Endpoint',
        'body': '''## Bug Description
No DELETE endpoint exists for workflows. Users cannot remove workflows.

## Current Behavior
Workflows can only be created and read, not deleted:
```python
@router.get("/{workflow_id}", response_model=WorkflowRead)
def read_workflow(workflow_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id, Workflow.owner_id == current_user["id"]).first()
    if workflow is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return workflow
```

## Expected Behavior
- Add DELETE /api/v1/workflows/{id} endpoint
- Implement ownership verification before deletion
- Add soft delete option (archive instead of delete)
- Implement cascade delete for executions
- Add confirmation prompt

## Proposed Implementation
```python
@router.delete("/{workflow_id}")
def delete_workflow(workflow_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    workflow = db.query(Workflow).filter(
        Workflow.id == workflow_id,
        Workflow.owner_id == current_user["id"]
    ).first()
    
    if workflow is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    # Cascade delete executions
    db.query(Execution).filter(Execution.workflow_id == workflow_id).delete()
    
    db.delete(workflow)
    db.commit()
    
    return {"message": "Workflow deleted successfully"}
```

## Files Affected
- `backend/app/api/workflows.py`

## Priority
Medium

## Labels
bug, crud, feature''',
        'labels': ['bug', 'crud', 'feature'],
        'state': 'open'
    },
    {
        'title': 'Add Missing Workflow Update Endpoint',
        'body': '''## Bug Description
No PUT/PATCH endpoint exists for updating workflows.

## Current Behavior
Workflows cannot be modified after creation:
```python
@router.post("/", response_model=WorkflowRead)
def create_workflow(workflow: WorkflowCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_workflow = Workflow(name=workflow.name, config=workflow.config, owner_id=current_user["id"])
    db.add(db_workflow)
    db.commit()
    db.refresh(db_workflow)
    return db_workflow
```

## Expected Behavior
- Add PUT /api/v1/workflows/{id} endpoint
- Implement partial update support with PATCH
- Add configuration validation on update
- Implement version history tracking
- Add optimistic locking for concurrent updates

## Proposed Implementation
```python
from typing import Optional

class WorkflowUpdate(BaseModel):
    name: Optional[str] = None
    config: Optional[dict] = None

@router.put("/{workflow_id}", response_model=WorkflowRead)
def update_workflow(
    workflow_id: int,
    workflow_update: WorkflowUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    workflow = db.query(Workflow).filter(
        Workflow.id == workflow_id,
        Workflow.owner_id == current_user["id"]
    ).first()
    
    if workflow is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    # Update only provided fields
    if workflow_update.name is not None:
        workflow.name = workflow_update.name
    if workflow_update.config is not None:
        workflow.config = workflow_update.config
    
    db.commit()
    db.refresh(workflow)
    return workflow
```

## Files Affected
- `backend/app/api/workflows.py`

## Priority
Medium

## Labels
bug, crud, feature''',
        'labels': ['bug', 'crud', 'feature'],
        'state': 'open'
    },
    {
        'title': 'Fix Missing Input Validation on Webhooks',
        'body': '''## Bug Description
No validation on webhook payloads. Malformed or malicious data can be stored.

## Current Behavior
Any payload is accepted without validation or size limits:
```python
@router.post("/incoming/{token}")
def trigger_webhook(token: str, payload: dict, db: Session = Depends(get_db)):
    webhook = Webhook(endpoint=token, payload=payload, status_code=200)
    db.add(webhook)
    db.commit()
    return {"status": "received"}
```

## Expected Behavior
- Add payload size validation
- Implement JSON schema validation
- Add content-type validation
- Implement signature verification
- Add rate limiting per endpoint

## Proposed Implementation
```python
from fastapi import Request, HTTPException
from pydantic import BaseModel, validator

class WebhookPayload(BaseModel):
    data: dict
    
    @validator('data')
    def payload_size_limit(cls, v):
        if len(str(v)) > 1000000:  # 1MB limit
            raise ValueError('Payload too large')
        return v

@router.post("/incoming/{token}")
async def trigger_webhook(token: str, request: Request, db: Session = Depends(get_db)):
    # Validate content type
    content_type = request.headers.get('content-type')
    if content_type != 'application/json':
        raise HTTPException(status_code=415, detail='Unsupported Media Type')
    
    # Validate payload size
    payload = await request.json()
    if len(str(payload)) > 1000000:
        raise HTTPException(status_code=413, detail='Payload too large')
    
    webhook = Webhook(endpoint=token, payload=payload, status_code=200)
    db.add(webhook)
    db.commit()
    return {"status": "received"}
```

## Files Affected
- `backend/app/api/webhooks.py`

## Priority
High

## Labels
bug, security, validation''',
        'labels': ['bug', 'security', 'validation'],
        'state': 'open'
    },
    {
        'title': 'Add Missing Webhook Signature Verification',
        'body': '''## Bug Description
No webhook signature verification. Webhooks can be forged.

## Current Behavior
Any POST request to webhook endpoint is accepted:
```python
@router.post("/incoming/{token}")
def trigger_webhook(token: str, payload: dict, db: Session = Depends(get_db)):
    webhook = Webhook(endpoint=token, payload=payload, status_code=200)
    db.add(webhook)
    db.commit()
    return {"status": "received"}
```

## Expected Behavior
- Implement HMAC signature verification
- Add signature header validation
- Implement timestamp validation to prevent replay attacks
- Add per-endpoint secret management
- Log signature verification failures

## Proposed Implementation
```python
import hmac
import hashlib
from fastapi import Header, HTTPException

def verify_webhook_signature(payload: str, signature: str, secret: str) -> bool:
    expected_signature = hmac.new(
        secret.encode(),
        payload.encode(),
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(f"sha256={expected_signature}", signature)

@router.post("/incoming/{token}")
async def trigger_webhook(
    token: str,
    payload: dict,
    x_hub_signature: str = Header(None),
    db: Session = Depends(get_db)
):
    # Get secret for this endpoint
    webhook_secret = get_webhook_secret(token)
    
    # Verify signature
    if not verify_webhook_signature(str(payload), x_hub_signature, webhook_secret):
        raise HTTPException(status_code=401, detail="Invalid signature")
    
    webhook = Webhook(endpoint=token, payload=payload, status_code=200)
    db.add(webhook)
    db.commit()
    return {"status": "received"}
```

## Files Affected
- `backend/app/api/webhooks.py`
- `backend/app/core/config.py`

## Priority
High

## Labels
bug, security''',
        'labels': ['bug', 'security'],
        'state': 'open'
    },
    {
        'title': 'Fix Missing Database Connection Pooling',
        'body': '''## Bug Description
No connection pooling configured. May cause connection exhaustion under load.

## Current Behavior
SQLAlchemy engine uses default connection settings:
```python
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
```

## Expected Behavior
- Configure connection pool size
- Add pool overflow settings
- Implement connection recycling
- Add pool pre-ping for health checks
- Configure pool timeout settings

## Proposed Implementation
```python
engine = create_engine(
    settings.DATABASE_URL,
    pool_size=10,           # Number of connections to maintain
    max_overflow=20,        # Additional connections beyond pool_size
    pool_recycle=3600,      # Recycle connections after 1 hour
    pool_pre_ping=True,      # Check connection health before use
    pool_timeout=30,         # Timeout for getting connection from pool
    echo=False               # Set True for SQL query logging
)
```

## Files Affected
- `backend/app/core/database.py`

## Priority
Medium

## Labels
bug, performance, database''',
        'labels': ['bug', 'performance', 'database'],
        'state': 'open'
    },
    {
        'title': 'Add Missing Database Migration System',
        'body': '''## Bug Description
No migration system for schema changes. Manual intervention required for updates.

## Current Behavior
Tables are created automatically but schema changes require manual SQL.

## Expected Behavior
- Integrate Alembic for database migrations
- Add migration version control
- Implement automatic migration application
- Add rollback capabilities
- Document migration procedures

## Files Affected
- (new migration system needed)

## Priority
Medium

## Labels
bug, database, infrastructure''',
        'labels': ['bug', 'database', 'infrastructure'],
        'state': 'open'
    },
    {
        'title': 'Fix Missing Error Response Standardization',
        'body': '''## Bug Description
Error responses are inconsistent. No standard error format across endpoints.

## Current Behavior
Different endpoints return different error formats and status codes.

## Expected Behavior
- Implement standard error response schema
- Add consistent error codes and messages
- Implement proper HTTP status codes
- Add request ID to error responses
- Add error severity levels

## Files Affected
- (all API endpoints)

## Priority
Medium

## Labels
bug, ux, validation''',
        'labels': ['bug', 'ux', 'validation'],
        'state': 'open'
    },
    {
        'title': 'Add Missing Request ID Tracking',
        'body': '''## Bug Description
No request correlation IDs. Difficult to trace requests across logs.

## Current Behavior
No way to correlate log entries with specific requests.

## Expected Behavior
- Generate unique request ID per request
- Add request ID to all log entries
- Return request ID in response headers
- Add request ID to error messages
- Implement distributed tracing support

## Proposed Implementation
```python
import uuid
from fastapi import Request

@app.middleware("http")
async def add_request_id(request: Request, call_next):
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response

# In endpoints
@router.get("/")
def read_workflows(request: Request, db: Session = Depends(get_db)):
    request_id = request.state.request_id
    logger.info("Fetching workflows", request_id=request_id)
    # ... existing code
```

## Files Affected
- `backend/app/main.py`
- (all endpoints)

## Priority
Medium

## Labels
bug, logging, monitoring''',
        'labels': ['bug', 'logging', 'monitoring'],
        'state': 'open'
    },
    {
        'title': 'Fix Missing Rate Limiting',
        'body': '''## Bug Description
No rate limiting on API endpoints. Vulnerable to abuse and DoS attacks.

## Current Behavior
No limits on request frequency per user or IP.

## Expected Behavior
- Implement rate limiting per user/IP
- Add different limits for different endpoints
- Implement Redis-backed rate limiting
- Add rate limit headers in responses
- Implement rate limit exceeded handling

## Proposed Implementation
```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Apply rate limiting to specific endpoints
@router.post("/", response_model=WorkflowRead)
@limiter.limit("10/minute")  # 10 requests per minute
def create_workflow(workflow: WorkflowCreate, db: Session = Depends(get_db)):
    # ... existing code

# Add rate limit headers
@app.middleware("http")
async def add_rate_limit_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-RateLimit-Limit"] = "100"
    response.headers["X-RateLimit-Remaining"] = "95"
    return response
```

## Files Affected
- `backend/app/main.py`
- `backend/app/api/workflows.py`

## Priority
High

## Labels
bug, security, performance''',
        'labels': ['bug', 'security', 'performance'],
        'state': 'open'
    },
    {
        'title': 'Add Missing CORS Origin Whitelist',
        'body': '''## Bug Description
CORS configured with wildcard origins. Security risk for production.

## Current Behavior
allow_origins=["*"] allows any origin:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Expected Behavior
- Implement origin whitelist configuration
- Add environment-specific CORS settings
- Implement credential support properly
- Add pre-flight request caching
- Configure allowed headers explicitly

## Proposed Implementation
```python
import os
from app.core.config import settings

allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    max_age=600,  # Cache pre-flight requests for 10 minutes
)
```

## Files Affected
- `backend/app/main.py`
- `.env.example`

## Priority
High

## Labels
bug, security''',
        'labels': ['bug', 'security'],
        'state': 'open'
    },
    {
        'title': 'Fix Missing SSL/TLS Configuration',
        'body': '''## Bug Description
No SSL/TLS configuration. Data transmitted in plain text.

## Current Behavior
HTTP only, no HTTPS support configured.

## Expected Behavior
- Add HTTPS configuration
- Implement SSL certificate management
- Force HTTPS redirects
- Add HSTS headers
- Configure secure cookie settings

## Files Affected
- `backend/app/main.py`, deployment configuration

## Priority
High

## Labels
bug, security''',
        'labels': ['bug', 'security'],
        'state': 'open'
    },
    {
        'title': 'Add Missing Structured Logging',
        'body': '''## Bug Description
No structured logging. Difficult to parse and analyze logs.

## Current Behavior
Basic print statements and standard logging:
```python
logger.info(f"Starting sync from {source} to {destination}")
```

## Expected Behavior
- Implement structured logging (JSON format)
- Add log levels and severity
- Add request context to logs
- Implement log rotation
- Add centralized log aggregation

## Proposed Implementation
```python
import structlog
from structlog.types import EventDict

def add_request_id(logger: logging.Logger, method_name: str, event_dict: EventDict) -> EventDict:
    event_dict["request_id"] = getattr(logger, "request_id", "unknown")
    return event_dict

structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        add_request_id,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()
logger.info("workflow_execution", workflow_id=123, status="started", user_id=456)
```

## Files Affected
- (entire application)

## Priority
Medium

## Labels
bug, logging, monitoring''',
        'labels': ['bug', 'logging', 'monitoring'],
        'state': 'open'
    },
    {
        'title': 'Fix Missing Health Check Endpoint',
        'body': '''## Bug Description
No dedicated health check endpoint for load balancers and monitoring.

## Current Behavior
Only root endpoint exists, not proper health check:
```python
@app.get("/")
def read_root():
    return {"message": "Welcome to AI Workflow Automation Platform API"}
```

## Expected Behavior
- Add GET /health endpoint
- Check database connectivity
- Check Redis connectivity
- Check external service dependencies
- Return detailed health status
- Implement graceful degradation

## Proposed Implementation
```python
from sqlalchemy import text
from app.services.monitor_service import MonitorService

@app.get("/health")
async def health_check():
    health_status = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "services": {}
    }
    
    # Check database
    try:
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        health_status["services"]["database"] = "healthy"
        db.close()
    except Exception as e:
        health_status["services"]["database"] = f"unhealthy: {str(e)}"
        health_status["status"] = "degraded"
    
    # Check monitor service
    monitor_service = MonitorService()
    health_status["services"]["monitor"] = monitor_service.check_health()
    
    return health_status
```

## Files Affected
- `backend/app/main.py`
- `backend/app/services/monitor_service.py`

## Priority
Medium

## Labels
bug, monitoring, infrastructure''',
        'labels': ['bug', 'monitoring', 'infrastructure'],
        'state': 'open'
    },
    {
        'title': 'Add Missing Metrics Collection',
        'body': '''## Bug Description
No comprehensive metrics collection. Limited observability.

## Current Behavior
Basic execution count and success rate only:
```python
def get_stats(self):
    db: Session = SessionLocal()
    try:
        total_executions = db.query(Execution).count()
        failed_executions = db.query(Execution).filter(Execution.status == "failed").count()
        return {
            "total_executions": total_executions,
            "failed_executions": failed_executions,
            "success_rate": 1.0 - (failed_executions / total_executions) if total_executions > 0 else 0
        }
    finally:
        db.close()
```

## Expected Behavior
- Add request/response time metrics
- Implement error rate tracking
- Add active user count
- Implement workflow execution duration metrics
- Add resource usage monitoring
- Integrate with monitoring system (Prometheus/DataDog)

## Proposed Implementation
```python
from prometheus_client import Counter, Histogram, Gauge
import time

# Define metrics
workflow_executions_total = Counter('workflow_executions_total', 'Total workflow executions')
workflow_execution_duration = Histogram('workflow_execution_duration_seconds', 'Workflow execution duration')
active_users = Gauge('active_users', 'Number of active users')

@router.post("/{workflow_id}/execute")
def execute_workflow(workflow_id: int, db: Session = Depends(get_db)):
    start_time = time.time()
    workflow_executions_total.inc()
    
    try:
        # ... execution logic
        workflow_execution_duration.observe(time.time() - start_time)
        return {"message": "Workflow execution started"}
    except Exception as e:
        workflow_execution_duration.observe(time.time() - start_time)
        raise
```

## Files Affected
- `backend/app/api/analytics.py`
- `backend/app/services/monitor_service.py`

## Priority
Medium

## Labels
bug, monitoring, feature''',
        'labels': ['bug', 'monitoring', 'feature'],
        'state': 'open'
    },
    {
        'title': 'Fix Missing Unit Tests',
        'body': '''## Bug Description
Zero test coverage. High risk of regressions.

## Current Behavior
No test files exist in the project.

## Expected Behavior
- Add pytest configuration
- Write unit tests for all services
- Add integration tests for API endpoints
- Implement test coverage reporting
- Add CI/CD test automation
- Target minimum 80% code coverage

## Proposed Implementation
```python
# tests/test_workflows.py
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_create_workflow():
    response = client.post(
        "/api/v1/workflows",
        json={"name": "Test Workflow", "config": {"trigger": "webhook", "actions": []}},
        headers={"Authorization": "Bearer dummy_token"}
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Test Workflow"

def test_read_workflows():
    response = client.get(
        "/api/v1/workflows",
        headers={"Authorization": "Bearer dummy_token"}
    )
    assert response.status_code == 200
    assert isinstance(response.json(), list)

# tests/conftest.py
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.database import Base, get_db

TEST_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture
def db_session():
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    yield session
    session.close()
    Base.metadata.drop_all(bind=engine)
```

## Files Affected
- (entire codebase)
- `tests/` directory (new)

## Priority
High

## Labels
bug, testing, quality''',
        'labels': ['bug', 'testing', 'quality'],
        'state': 'open'
    },
    {
        'title': 'Add Missing API Documentation',
        'body': '''## Bug Description
Limited API documentation. Difficult for external developers to integrate.

## Current Behavior
Only auto-generated Swagger docs from FastAPI.

## Expected Behavior
- Add detailed API documentation
- Include request/response examples
- Add authentication documentation
- Add error response documentation
- Include integration guides
- Add SDK documentation

## Files Affected
- `docs/` directory

## Priority
Medium

##Labels
bug, documentation, feature''',
        'labels': ['bug', 'documentation', 'feature'],
        'state': 'open'
    },
    {
        'title': 'Fix Missing Environment-Specific Configurations',
        'body': '''## Bug Description
No separation between development, staging, and production configurations.

## Current Behavior
Single configuration for all environments.

## Expected Behavior
- Add environment-specific config files
- Implement configuration validation
- Add secrets management integration
- Separate development and production settings
- Add configuration documentation

## Files Affected
- `backend/app/core/config.py`

## Priority
Medium

## Labels
bug, configuration, infrastructure''',
        'labels': ['bug', 'configuration', 'infrastructure'],
        'state': 'open'
    },
    {
        'title': 'Add Missing Backup and Recovery System',
        'body': '''## Bug Description
No automated backup system. Risk of data loss.

## Current Behavior
No database backup or recovery mechanisms.

## Expected Behavior
- Implement automated database backups
- Add backup scheduling
- Implement backup retention policies
- Add disaster recovery procedures
- Implement backup verification
- Add restore testing

## Files Affected
- (infrastructure level)

## Priority
Medium

## Labels
bug, reliability, infrastructure''',
        'labels': ['bug', 'reliability', 'infrastructure'],
        'state': 'open'
    }
]

def check_network_connection():
    """Check if network connection is available"""
    try:
        # Try to connect to GitHub
        response = requests.get('https://api.github.com', timeout=5)
        return response.status_code == 200
    except:
        return False

def wait_for_network():
    """Wait for network connection to be restored"""
    print(f"🌐 Network connection lost. Waiting for connection to be restored...")
    print(f"   Checking every {NETWORK_CHECK_INTERVAL} seconds...")
    
    while not check_network_connection():
        time.sleep(NETWORK_CHECK_INTERVAL)
    
    print(f"✅ Network connection restored! Resuming...")

def save_progress(completed_indices, current_index):
    """Save progress to file for resuming after interruption"""
    progress = {
        'completed_indices': completed_indices,
        'current_index': current_index,
        'timestamp': datetime.now().isoformat()
    }
    with open(PROGRESS_FILE, 'w') as f:
        json.dump(progress, f)

def load_progress():
    """Load progress from file if it exists"""
    if os.path.exists(PROGRESS_FILE):
        try:
            with open(PROGRESS_FILE, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️  Error loading progress file: {e}")
            return None
    return None

def clear_progress():
    """Clear progress file after successful completion"""
    if os.path.exists(PROGRESS_FILE):
        os.remove(PROGRESS_FILE)

def create_labels(repo):
    """Create all required labels in the repository (optional - continues if fails)"""
    print("🏷️  Creating labels (optional - will continue if this fails)...")
    
    labels = {
        'completed': ('0E8A16', 'Completed features'),
        'open': ('B60205', 'Open issues'),
        'bug': ('D73A4A', 'Bug reports'),
        'feature': ('0075CA', 'New features'),
        'security': ('D73A4A', 'Security issues'),
        'enhancement': ('0075CA', 'Enhancements'),
        'authentication': ('5319E7', 'Authentication related'),
        'caching': ('D4A517', 'Caching features'),
        'performance': ('D4A517', 'Performance issues'),
        'integration': ('0075CA', 'Third-party integrations'),
        'automation': ('6E7781', 'Automation'),
        'frontend': ('5319E7', 'Frontend related'),
        'ux': ('0E8A16', 'User experience'),
        'error-handling': ('D4A517', 'Error handling'),
        'reliability': ('D4A517', 'Reliability features'),
        'validation': ('FBF403', 'Input validation'),
        'logging': ('FBF403', 'Logging related'),
        'monitoring': ('D4A517', 'Monitoring features'),
        'crud': ('0075CA', 'CRUD operations'),
        'database': ('5319E7', 'Database related'),
        'infrastructure': ('6E7781', 'Infrastructure'),
        'configuration': ('6E7781', 'Configuration'),
        'documentation': ('6E7781', 'Documentation'),
        'legal': ('6E7781', 'Legal'),
        'dependencies': ('FBF403', 'Dependency issues'),
        'api': ('0075CA', 'API endpoints'),
        'quality': ('FBF403', 'Quality assurance'),
    }
    
    created_count = 0
    permission_error = False
    
    for name, (color, description) in labels.items():
        try:
            repo.create_label(name, color, description)
            print(f"  ✓ Created label: {name}")
            created_count += 1
        except Exception as e:
            error_str = str(e).lower()
            if 'already exists' in error_str:
                print(f"  ⊙ Label already exists: {name}")
                created_count += 1
            elif '403' in error_str or 'forbidden' in error_str or 'permission' in error_str:
                permission_error = True
                print(f"  ✗ Permission denied for label: {name}")
            else:
                print(f"  ✗ Error creating label {name}: {e}")
    
    if permission_error:
        print(f"\n⚠️  Label creation failed due to permissions.")
        print(f"   This is usually because your GitHub token lacks 'repo' scope.")
        print(f"   Issues will still be created without custom labels.")
        print(f"   To fix this: Generate a new token with 'repo' scope at:")
        print(f"   https://github.com/settings/tokens\n")
    else:
        print(f"🏷️  Created {created_count} labels\n")

def create_issues_with_delay(repo):
    """Create issues one by one with random delays with resume capability and network waiting"""
    # Check for existing progress
    progress = load_progress()
    completed_indices = []
    start_index = 0
    
    if progress:
        completed_indices = progress.get('completed_indices', [])
        start_index = progress.get('current_index', 0)
        print(f"📋 Found saved progress. Resuming from issue {start_index + 1}")
        print(f"   Already completed: {len(completed_indices)} issues\n")
    else:
        print(f"🚀 Starting fresh issue creation process...")
    
    print(f"📊 Total issues to create: {len(ISSUES_DATA)}")
    print(f"⏱️  Random delay between issues: {MIN_DELAY/60}-{MAX_DELAY/60} minutes")
    print(f"🌐 Network check interval: {NETWORK_CHECK_INTERVAL} seconds\n")
    
    success_count = len(completed_indices)
    error_count = 0
    
    for idx, issue_data in enumerate(ISSUES_DATA):
        # Skip already completed issues
        if idx in completed_indices:
            continue
        
        # Check network connection before creating issue
        if not check_network_connection():
            wait_for_network()
            
        try:
            print(f"[{idx + 1}/{len(ISSUES_DATA)}] Creating issue: {issue_data['title']}")
            
            # Create the issue
            issue = repo.create_issue(
                title=issue_data['title'],
                body=issue_data['body'],
                labels=issue_data['labels']
            )
            
            # Close the issue if it's marked as completed
            if issue_data.get('state') == 'closed':
                issue.edit(state='closed')
                print(f"  ✓ Issue created and closed: #{issue.number}")
            else:
                print(f"  ✓ Issue created: #{issue.number}")
            
            success_count += 1
            completed_indices.append(idx)
            
            # Save progress after each successful creation
            save_progress(completed_indices, idx)
            
            # Add random delay between issues (except for the last one)
            if idx < len(ISSUES_DATA) - 1:
                delay = random.uniform(MIN_DELAY, MAX_DELAY)
                delay_minutes = delay / 60
                print(f"  ⏳ Waiting {delay_minutes:.1f} minutes before next issue...")
                time.sleep(delay)
            
        except Exception as e:
            print(f"  ✗ Error creating issue: {e}")
            print(f"  💡 Progress saved. You can resume by running the script again.")
            error_count += 1
            
            # Check if it's a network error
            error_str = str(e).lower()
            if 'network' in error_str or 'connection' in error_str or 'timeout' in error_str:
                print(f"  ⚠️  Network error detected. Waiting for connection to be restored...")
                wait_for_network()
                # Retry the same issue after network is restored
                continue
            
            # Still add delay even on error to avoid rate limiting
            if idx < len(ISSUES_DATA) - 1:
                delay = random.uniform(MIN_DELAY, MAX_DELAY)
                time.sleep(delay)
    
    # Clear progress file if all issues completed successfully
    if success_count == len(ISSUES_DATA):
        clear_progress()
        print(f"🧹 Cleared progress file (all issues completed)")
    
    print(f"\n{'='*60}")
    print(f"✅ Issue creation completed!")
    print(f"📊 Summary:")
    print(f"  - Successfully created: {success_count}")
    print(f"  - Failed: {error_count}")
    print(f"  - Remaining: {len(ISSUES_DATA) - success_count}")
    if success_count < len(ISSUES_DATA):
        print(f"  💡 Run the script again to resume from where you left off")
    print(f"{'='*60}")

def main():
    """Main function to execute the issue creation process"""
    print("="*60)
    print("🔧 GitHub Issue Creator")
    print("="*60)
    print()
    
    # Validate GitHub token
    if not GITHUB_TOKEN:
        print("❌ Error: GITHUB_TOKEN environment variable not set")
        print("Please set it using: export GITHUB_TOKEN=your_token_here")
        return
    
    # Validate repository name
    if 'YOUR_USERNAME' in REPO_NAME:
        print("❌ Error: Please update REPO_NAME with your actual GitHub username")
        print("Current value:", REPO_NAME)
        return
    
    try:
        # Initialize GitHub client
        print("🔐 Connecting to GitHub...")
        g = Github(GITHUB_TOKEN)
        
        # Test authentication
        user = g.get_user()
        print(f"👤 Authenticated as: {user.login}")
        
        # Get repository
        print(f"📂 Accessing repository: {REPO_NAME}")
        repo = g.get_repo(REPO_NAME)
        print(f"✅ Repository found: {repo.name}")
        print()
        
        # Create labels first
        create_labels(repo)
        
        # Create issues with delays
        create_issues_with_delay(repo)
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("Please check your GitHub token and repository name")

if __name__ == "__main__":
    main()
