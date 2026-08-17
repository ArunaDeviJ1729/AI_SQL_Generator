# System Architecture Documentation

## Architecture Overview

The **AI SQL Assistant** is a three-tier full-stack application architected with safety, scalability, and developer clarity in mind.

```
┌─────────────────────────────────────────────────────────────┐
│                 React + TypeScript Frontend                 │
│              (Vite + Tailwind CSS + Lucide)                 │
└──────────────────────────────┬──────────────────────────────┘
                               │  JSON over REST API
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                 FastAPI Backend Application                 │
│                                                             │
│  ┌────────────────────────┐     ┌────────────────────────┐  │
│  │   AI SQL Engine        │     │  SQL Safety Validator  │  │
│  │  (OpenAI gpt-4o-mini)  │ ──► │  (Read-Only AST Rules) │  │
│  └────────────────────────┘     └───────────┬────────────┘  │
│                                             │               │
│  ┌────────────────────────┐                 ▼               │
│  │  Pydantic Core Config  │     ┌────────────────────────┐  │
│  │  & Structured Logging  │     │   SQLAlchemy Engine    │  │
│  └────────────────────────┘     └───────────┬────────────┘  │
└─────────────────────────────────────────────┼───────────────┘
                                              │  PostgreSQL Driver
                                              ▼
┌─────────────────────────────────────────────────────────────┐
│                PostgreSQL 16 Database                       │

│     (Employees, Address, Salary, Projects, Allocations)     │
└─────────────────────────────────────────────────────────────┘
```

---

## Security & Guardrail Architecture

1. **Backend-Enforced LLM Secrets**:
   The `OPENAI_API_KEY` is loaded exclusively into backend server environment memory and is never transmitted to or accessed by the frontend client.

2. **Query Safety Validator**:
   - Only `SELECT` statements are parsed and permitted.
   - Mutation and DDL operations (`DROP`, `DELETE`, `UPDATE`, `INSERT`, `ALTER`, `TRUNCATE`, `GRANT`, `REVOKE`, etc.) will be strictly rejected.
   - Query execution timeouts prevent runaway queries.
   - Result pagination / row limits prevent excessive data transfers.

3. **Type-Safe Interfaces**:
   - Pydantic models validate all incoming payloads and outgoing responses on the Python backend.
   - TypeScript interfaces mirror API contracts across the React frontend.
