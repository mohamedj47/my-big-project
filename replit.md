# Financial Markets Analyzer

## Overview

This is a Flask-based financial markets analysis application that provides real-time stock, currency, and cryptocurrency analysis with buy/sell recommendations. The application features bilingual support (English and Arabic), technical indicators analysis, AI-powered predictions, and market news integration. It serves as a comprehensive trading assistant that analyzes market data using multiple technical indicators and provides actionable investment recommendations.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Technology Stack**: HTML5, CSS3, Bootstrap 5 (dark theme), JavaScript (ES6+)
- **UI Framework**: Bootstrap with custom dark theme from Replit
- **Responsive Design**: Mobile-first approach with dedicated mobile CSS optimizations
- **Internationalization**: Bilingual support with separate template directories for English and Arabic
- **RTL Support**: Complete right-to-left layout support for Arabic interface

### Backend Architecture
- **Framework**: Flask (Python web framework)
- **Architecture Pattern**: Blueprint-based modular design
- **API Design**: RESTful API endpoints for stock analysis and news
- **Error Handling**: Centralized error handling with appropriate HTTP status codes
- **Logging**: Comprehensive logging system throughout the application

### Service Layer Architecture
- **Stock Service**: Handles multiple financial data providers with fallback mechanisms
- **Indicators Service**: Technical analysis calculations (RSI, MACD, Bollinger Bands, TSI)
- **AI Prediction Service**: Machine learning predictions with OpenAI integration and rule-based fallback
- **News Service**: Market news aggregation from multiple sources

### Technical Analysis Engine
- **Indicators**: RSI, MACD, Bollinger Bands, True Strength Index (TSI)
- **Signal Generation**: Combined scoring system from multiple indicators
- **Confidence Scoring**: Weighted confidence calculations based on indicator agreement
- **Multi-timeframe Support**: Various intervals from 1-minute to daily charts

### Data Processing Pipeline
- **Multi-provider Support**: TwelveData, Finnhub, FCSAPI with automatic fallback
- **Real-time Processing**: Live market data fetching and analysis
- **Cache Strategy**: No persistent caching implemented (real-time focus)
- **Data Validation**: Input sanitization and error handling for all API responses

## External Dependencies

### Financial Data APIs
- **TwelveData API**: Primary stock and forex data provider
- **Finnhub API**: Secondary financial data source with fallback support
- **FCSAPI**: Additional forex and cryptocurrency data provider
- **Fallback System**: Automatic provider switching on API failures

### News and Information APIs
- **NewsAPI**: Market news and financial headlines
- **Multi-language Support**: English and Arabic news content

### AI and Machine Learning
- **OpenAI API**: GPT-based market analysis and predictions
- **Fallback Logic**: Rule-based predictions when OpenAI quota is exceeded
- **Technical Analysis**: NumPy-based mathematical calculations for indicators

### Frontend Dependencies
- **Bootstrap 5**: UI framework with dark theme
- **Font Awesome**: Icon library for enhanced UI
- **Custom CSS**: Mobile optimizations and RTL support

### Configuration Management
- **Environment Variables**: Secure API key management
- **Multi-provider Configuration**: Centralized API endpoint and key management
- **Fallback Provider Logic**: Automatic switching between data providers

### Security and Deployment
- **Session Management**: Flask session handling with configurable secret keys
- **CORS Support**: Cross-origin resource sharing for API endpoints
- **Environment-based Configuration**: Development and production environment support