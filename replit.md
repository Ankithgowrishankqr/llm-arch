# Vertiport Digital Twin MVP

## Project Overview
Building an AI-powered digital twin simulation platform for vertiport operations using LLM technology. This MVP focuses on creating a natural language interface for running "what-if" scenarios on vertiport operations.

## Architecture
- **LLM Strategy**: RAG (Retrieval-Augmented Generation) with Llama/Mistral foundation models
- **Data Pipeline**: Kafka-Spark-Delta Lake architecture for real-time data processing
- **Infrastructure**: AWS-based with containerization (Docker/EKS)
- **Simulation**: Agent-based modeling for aircraft and passenger flow

## Current Sprint: Sprint 1 - Environment Setup
Setting up core project structure, dependencies, and infrastructure configuration.

## Development Plan
Following 4-sprint agile approach:
1. Sprint 1: Environment Setup (current)
2. Sprint 2: Data Pipeline 
3. Sprint 3: Simulation Core
4. Sprint 4: LLM Integration

## Recent Changes
- 2025-09-26: Initial project setup and structure creation
- 2025-09-26: Completed Sprint 4 - LLM Integration with lightweight natural language processing
- 2025-09-26: Added PostgreSQL database integration using Neon with comprehensive data models for aircraft, passengers, facilities, and operational metrics