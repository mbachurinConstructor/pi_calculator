# Pi Calculator API

Distributed system for computing arbitrarily many digits of pi using the Chudnovsky algorithm. 

FastAPI, Celery, Redis, and PostgreSQL.

Ran using docker.

## Features

- **High-precision calculation**: Compute up to 1 billion digits of pi (even though it takes hours to compute, but very fast for smaller nubmer of digits)
- **Asynchronous processing**: Background task execution with Celery
- **Progress tracking**: Real-time progress updates via database
- **Distributed architecture**: API server + worker nodes
- **Docker deployment**: Deployment in one line 

## Architecture

```
┌─────────────┐      ┌──────────┐      ┌──────────────┐
│   Client    │─────▶│  FastAPI │─────▶│  PostgreSQL  │
└─────────────┘      │   API    │      │   Database   │
                     └──────────┘      └──────────────┘
                          │                     ▲
                          ▼                     │
                     ┌──────────┐               │
                     │  Redis   │               │
                     │  Broker  │               │
                     └──────────┘               │
                          │                     │
                          ▼                     │
                     ┌──────────┐               │
                     │  Celery  │───────────────┘
                     │  Worker  │
                     └──────────┘
```

## Project Structure

```
.
├── app/
│   ├── api/
│   │   ├── main.py          
│   │   ├── db.py           
│   │   ├── crud.py          
│   │   ├── models.py        
│   │   └── schemas.py       
│   ├── worker/
│   │   ├── celery_app.py   
│   │   └── tasks.py        
│   └── algorithms/
│       └── chudnovsky.py   
├── docker/
│   ├── Dockerfile.api       # API container
│   └── Dockerfile.worker    # Worker container
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Quick Start

### Prerequisites

- Docker
- Docker Compose

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/mbachurinConstructor/pi_calculator.git
   cd task1/app
   ```

2. **Start all services**
   ```bash
   docker-compose up --build
   ```

   This will start:
   - API at http://localhost:8000
   - Redis at port 6379
   - PostgreSQL at port 5432
   - Celery worker running in background

3. **Verify services are running**
   ```bash
   docker-compose ps
   ```

## API Usage

### Interactive Documentation

Visit http://localhost:8000/docs.

### Calculate Pi

**Request:**
```bash
curl -X POST "http://localhost:8000/calculate_pi?n=1000"
```

**Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "n": 1000,
  "terms_needed": 71,
  "state": "Pending"
}
```

### Check Progress

**Request:**
```bash
curl "http://localhost:8000/check_progress?task_id=550e8400-e29b-41d4-a716-446655440000"
```

**Response (in progress):**
```json
{
  "state": "PROGRESS",
  "progress": 0.45,
  "result": null
}
```

**Response (completed):**
```json
{
  "state": "FINISHED",
  "progress": 1.0,
  "result": "3.1415926535897932384626433832795028841971..."
}
```

## Database Management

### Access PostgreSQL

Open a PostgreSQL in a separate terminal:
```bash
docker exec -it pi_db psql -U postgres -d pi
```

### Common SQL Commands

List all tables:
```sql
\dt
```

View all tasks:
```sql
SELECT * FROM pi_tasks;
```

View recent tasks:
```sql
SELECT id, n, state, progress, created_at 
FROM pi_tasks 
ORDER BY created_at DESC 
LIMIT 10;
```

View task by ID:
```sql
SELECT * FROM pi_tasks WHERE id = 'task-id';
```

Exit PostgreSQL:
```sql
\q
exit
```

## Monitoring

### View API Logs
```bash
docker logs -f pi_api
```

### View Worker Logs
```bash
docker logs -f pi_worker
```

### View All Logs
```bash
docker-compose logs -f
```

## Development

### Stop Services
```bash
docker-compose down
```

### Rebuild After Code Changes
```bash
docker-compose up -d --build
```

## Algorithm Details

The project uses the **Chudnovsky algorithm**

## Configuration

Environment variables (set in `docker-compose.yml`):

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql://postgres:password@db:5432/pi` | PostgreSQL connection string |
| `CELERY_BROKER_URL` | `redis://redis:6379/0` | Redis broker for Celery |
| `CELERY_RESULT_BACKEND` | `redis://redis:6379/0` | Redis backend for results |
| `MAX_DIGITS` | `1000000000` | Maximum digits allowed (1 billion) |

## Limitations

- **Maximum digits**: 1,000,000,000 (1 billion), (it takes hours to calculate for 1 billion, let alone bigger numbers)
- **Result preview**: First n + 2 characters stored in database
- **Concurrency**: 2 worker processes by default

## Troubleshooting

### Port Already in Use
If ports 8000, 5432, or 6379 are already in use, modify the port mappings in `docker-compose.yml`.


### Database Connection Issues
Verify PostgreSQL is running:
```bash
docker exec -it pi_db psql -U postgres -d pi -c "SELECT 1;"
```

## Tech Stack

- **FastAPI**: Python web framework
- **Celery**: Distributed task queue
- **Redis**: Message broker
- **PostgreSQL**: Relational database
- **SQLAlchemy**: ORM
- **gmpy2**: High-performance arithmetic library
- **Docker**: Containerization
