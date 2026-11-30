# Project Brief: AI Operations & Decision Intelligence Platform
 
**Author:** D Dhanush Naik
**Start date:** 2026-11-30 (Day 1)
**Status:** Day 1, project definition
 
> **Rule:** If something takes too long, cut scope, but protect the demo path.
 
## 1. Problem
 
Managers can see that sales dropped, but not why. The answers are scattered across spreadsheets, emails, and reports. Finding the cause is slow, and acting on a guess is risky.
 
## 2. Goal
 
A working portfolio app that investigates a business question using data and documents, presents evidence-backed recommendations with stated uncertainty, and waits for human approval before taking any action.
 
## 3. User Story
 
**As a** regional sales manager at BrightCart,
**I want to** ask why sales dropped in a region or category,
**so that** I get findings backed by data and documents, a recommended action with stated uncertainty, and the ability to approve or reject that action before anything happens.
 
## 4. Business Domain: BrightCart
 
BrightCart is a fictional online home-goods retailer.
 
**Data:** a sales CSV with these columns:
 
| Column | Example |
|---|---|
| date | 2026-10-14 |
| product | Ceramic Planter Set |
| category | Home Decor |
| region | South |
| units | 120 |
| revenue | 3600.00 |
 
**Documents (to be written later, 4 to 5 short fake ones):**
 
- Supplier delay email
- Marketing campaign report
- Pricing change memo
- Regional shipping notice
**Planted problem:** Revenue in one region and category (for example, South / Home Decor) drops about 20% in one month. The data shows *what* dropped. The documents explain *why* (for example, a supplier stockout plus a paused campaign).
 
**Proposed demo action:** Create a follow-up task such as "Restock Product X in the South region."
 
## 5. Core Demo Path
 
Ask about a sales decline → see data and document evidence → receive a recommendation → approve or reject the proposed action.
 
Example question: *"Why did South sales drop in October?"*
 
## 6. Scope
 
| In scope | Out of scope |
|---|---|
| One business domain (sales) | Multiple companies or domains |
| CSV data plus 4 to 5 documents | Live data connectors |
| One user role (the manager) | Complex roles and permissions |
| One action tool, gated by approval | Many tools or autonomous actions |
| Local Docker setup, optional deploy | Production scaling |
 
## 7. Workflow
 
```
Upload data/docs
      ↓
Ask a question ("Why did South sales drop in October?")
      ↓
Analyst step: finds the numbers (what changed, by how much, when)
      ↓
Investigator step: tests explanations against data and documents
      ↓
Evidence check: flags any claim with no support
      ↓
Recommendation: action + confidence + uncertainty
      ↓
Human review: Approve / Reject
      ↓
Approved → tool runs (create task)    Rejected → logged, nothing runs
```
 
Each box later becomes a LangGraph step. Workflow image: `docs/workflow.png` (add after sketching in Excalidraw or on paper).
 
## 8. Planned Stack
 
FastAPI, Pydantic, PostgreSQL (pgvector), SQLAlchemy, Redis, LangGraph, MCP, React, Docker.
 
## 9. Success Criteria
 
- A user can sign in, start an investigation, and view findings with evidence references.
- Every important claim cites either data (values and date ranges) or a document.
- Unsupported claims are flagged, not presented as facts.
- No tool action runs until a person approves, and the approval records who and when.
- The project starts locally with one documented command.
## 10. 30-Day Roadmap
 
| Week | Theme |
|---|---|
| 1 | Backend foundation: FastAPI, Pydantic, PostgreSQL, SQLAlchemy, data analysis |
| 2 | Usable application: Redis, auth, Docker, LangGraph agents |
| 3 | Evidence, memory, and review: documents, RAG, validation, memory, MCP, approval |
| 4 | Demonstrable: guardrails, evaluation, React UI, polish, deploy, demo |
 
Detailed daily plan: see the original 30-day plan.
 
## 11. Open Questions
 
- Which LLM provider will the agents use?
- Which task system will the MCP tool create tasks in (or a simple local one)?
 