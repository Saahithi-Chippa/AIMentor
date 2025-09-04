# Overview

This is a Streamlit-based web application that serves as a project-based learning platform. The application integrates with Google's Gemini AI to provide intelligent project recommendations and step-by-step guidance across various technology domains. Users can authenticate, select development domains, browse projects, and receive AI-powered assistance for completing project steps.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
- **Framework**: Streamlit for rapid web application development
- **State Management**: Streamlit's session state for maintaining user sessions and application state
- **UI Components**: Native Streamlit widgets for forms, navigation, and interactive elements

## Backend Architecture
- **Application Structure**: Single-file Python application (app.py) following a functional programming approach
- **Session Management**: Session-based authentication using Streamlit's built-in session state
- **Data Persistence**: CSV-based user data storage for simplicity
- **AI Integration**: Google Gemini API client for generating project recommendations and guidance

## Authentication System
- **Method**: Simple hash-based authentication using SHA-256
- **Storage**: User credentials stored in CSV format (users.csv)
- **Session Handling**: Streamlit session state manages authentication status

## Data Storage
- **User Data**: CSV file storage for user credentials and basic information
- **Project Data**: In-memory storage using session state for project information and progress
- **Configuration**: Environment variables for API keys and configuration

## Navigation and State Management
- **Page Routing**: Session state-based page navigation system
- **State Variables**: Comprehensive session state management for:
  - User authentication status
  - Selected domains and projects
  - Project progress tracking
  - Current step completion status

# External Dependencies

## AI Services
- **Google Gemini API**: Primary AI service for generating project ideas, recommendations, and step-by-step guidance
- **API Authentication**: Requires GEMINI_API_KEY environment variable

## Python Libraries
- **streamlit**: Core web application framework
- **pandas**: Data manipulation and CSV file handling
- **hashlib**: Password hashing functionality
- **google.genai**: Google Gemini API client library

## Data Storage
- **File System**: Local CSV files for user data persistence
- **Environment Variables**: Configuration management for API keys

## Domain Coverage
The application supports 10 technology domains:
- Web Development
- Mobile App Development
- Data Science & Analytics
- Machine Learning & AI
- Game Development
- Desktop Applications
- DevOps & Cloud
- Cybersecurity
- Blockchain & Cryptocurrency
- IoT & Hardware