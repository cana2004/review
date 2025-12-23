# Product Review Moderation Platform

## Description
A full-stack web application for submitting product reviews with automated AI moderation using OpenAI Moderation API.

## Features
- User authentication with JWT
- Submit reviews with real-time AI moderation
- Immediate feedback: appropriate/inappropriate + spam detection
- Admin panel to view flagged reviews
- Rate limiting and cooldown to prevent abuse
- Error logging and graceful handling of AI service issues

## Technologies
- Backend: Django + Django REST Framework + SimpleJWT
- Frontend: Vue.js 3
- AI: OpenAI Moderation API
- Database: SQLite (development)

## Setup Instructions
1. Create virtual environment and activate it
2. Install dependencies: `pip install -r requirements.txt`
3. Create `.env` file with `OPENAI_API_KEY=your_key`
4. Run migrations: `python manage.py migrate`
5. Create superuser: `python manage.py createsuperuser`
6. Start backend: `python manage.py runserver`
7. In `/frontend`: `npm install` then `npm run serve`

## Security & Architecture Choices
- JWT for stateless authentication
- API key stored in .env (never committed)
- CORS restricted to localhost:8080
- User-specific cooldown to protect against rate limits
- All endpoints require authentication
- Comprehensive error handling and logging

## Test Report
- Critical points: Dependency on external OpenAI service (rate limits, cost)
- Suggestions: Add Celery for async moderation, caching, unit tests, Docker deployment