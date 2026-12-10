# AI Operations & Decision Intelligence Platform

An app that investigates a business question using data and documents,
presents evidence-backed recommendations, and waits for human approval
before taking any action.

## Status
Day 1 of 30: project definition.

## The Problem
Managers see that sales dropped but not why. Answers are scattered
across spreadsheets and documents.

## Core Demo
Ask about a sales decline → see data and document evidence →
receive a recommendation → approve or reject the proposed action.

## Planned Stack
FastAPI, PostgreSQL (pgvector), Redis, LangGraph, React, Docker

## Roadmap
See docs/project-brief.md

## Database setup
createdb brightcart
psql brightcart -f backend/sql/schema.sql
psql brightcart -f backend/sql/seed.sql

## Redis setup
brew install redis
brew services start redis
