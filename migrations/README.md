# Alembic Migrations

This directory contains database migration scripts managed by Alembic.

## Commands

### Create a new migration
```bash
alembic revision --autogenerate -m "description"
```

### Apply migrations
```bash
alembic upgrade head
```

### Rollback migrations
```bash
alembic downgrade -1
```

### Check current version
```bash
alembic current
```

### View migration history
```bash
alembic history
```
