# Multi-Tenant Organization Manager API 🚀

A robust, multi-tenant backend API built with **FastAPI**, **PostgreSQL**, and **Docker**. This project implements Role-Based Access Control (RBAC), strict Data Isolation, automated Audit Logging, and an AI-powered Chatbot to query logs.

## 🛠️ Tech Stack
* **Framework:** FastAPI
* **Database:** PostgreSQL
* **ORM:** SQLAlchemy (Async) & Alembic (Migrations)
* **Authentication:** JWT (JSON Web Tokens)
* **AI Integration:** Groq API (Llama-3.1-8b) with Server-Sent Events (Streaming)
* **Containerization:** Docker & Docker Compose
* **Testing:** Pytest & Pytest-Asyncio

## ✨ Key Features
1. **Multi-Tenancy & Data Isolation:** Users only access items within their authorized organizations. Members can only see their own items, while Admins can view all items within the organization.
2. **RBAC (Role-Based Access Control):** Strict enforcement of `Admin` and `Member` roles. Only Admins can invite new users to an organization.
3. **Audit Logging:** Every critical action (creating orgs, inviting members, viewing/creating items) is automatically logged.
4. **AI-Powered Admin Chatbot:** Admins can ask an AI assistant about the organization's daily activities. The AI analyzes the database audit logs and answers via a real-time streamed response.
5. **Clean Architecture:** Modular routing and decoupled database models for maximum scalability.

## 🚀 How to Run the Project

1. **Clone the repository and navigate to the project directory.**
2. **Set up your environment variables:** Add your `GROQ_API_KEY` in the `.env` file or directly inside `app/routers/chatbot.py` for testing purposes.
3. **Build and start the Docker containers:**
```bash
docker compose up --build```


4. **Access the API Documentation (Swagger UI):**
   Open your browser and navigate to: [http://localhost:8000/docs](http://localhost:8000/docs)

## 🧪 Running Automated Tests

The project includes comprehensive asynchronous unit tests covering Authentication, RBAC enforcement, and Data Isolation.

*Note on Testing Strategy:* Due to known Docker-in-Docker networking limitations with `testcontainers` inside dockerized environments, the test suite is configured to use the isolated testing session on the primary PostgreSQL container. It dynamically drops and recreates all tables before and after each test to guarantee complete test isolation and data integrity.

To run the tests, execute the following command in a new terminal window while the containers are running:
```bash
docker compose exec web pytest -v```


## 🏗️ Project Structure
```text
├── alembic/                 # Database Migrations folder
├── app/
│   ├── models/              # Database Models
│   │   ├── __init__.py
│   │   ├── audit_log.py
│   │   ├── enums.py
│   │   ├── item.py
│   │   ├── organization.py
│   │   └── user.py
│   ├── routers/             # Modular API Endpoints
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── chatbot.py
│   │   ├── items.py
│   │   └── organizations.py
│   ├── tests/               # Pytest test suite
│   │   ├── __init__.py
│   │   ├── conftest.py
│   │   └── test_api.py
│   ├── __init__.py
│   ├── auth.py              # Auth utilities (hashing, JWT)
│   ├── database.py          # Async SQLAlchemy Engine setup
│   ├── dependencies.py      # RBAC & Auth dependencies
│   ├── main.py              # FastAPI application entry point
│   └── schemas.py           # Pydantic validation models
├── alembic.ini              # Alembic configuration
├── docker-compose.yml       # Docker orchestration
├── Dockerfile               # Docker image configuration
├── README.md                # Project documentation
└── requirements.txt         # Python dependencies
```
