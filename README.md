# AI Admin Support Assistant

An intelligent admin support assistant for e-commerce customer service teams, built with CrewAI, LangChain, and Gemini 2.5 flash or OpenAI GPT-4o-mini.

## Overview

This AI assistant helps customer support admins efficiently respond to customer inquiries by:
- Quickly retrieving relevant data from the database
- Analyzing customer issues and gathering context
- Providing admins with clear, actionable information
- Maintaining detailed records of all interactions

**Target Users**: Customer support admins handling queries about orders, products, payments, and deliveries.

## Features

- **Quick Data Retrieval**: Instant access to customer details, order history, and contact information
- **Order & Product Intelligence**: Query and update product information, order status, and delivery tracking
- **Payment Analysis**: Track payment methods, transaction IDs, and payment status
- **Delivery Monitoring**: Real-time shipment status with carrier tracking numbers
- **Smart Admin Tools**:
  - DateTime operations for delivery estimates and business day calculations
  - Safe SQL operations with DELETE restrictions for data protection
  - Perplexity search integration for external knowledge and policies
  - Automated report generation for documentation and records
- **Session Tracking**: 
  - Persistent conversation storage in SQLite database
  - Support ticket management with full admin-customer interaction history
  - Context-aware responses across multi-turn conversations
- **Admin Workflow Support**: Automatic logging of all admin queries and responses

**Note**: CrewAI's built-in memory feature is disabled to avoid external API dependencies. All conversation persistence is handled through a custom database memory system.

## Project Structure

```
AI Support Agent/
├── .env                          # API keys and configuration
├── requirements.txt              # Python dependencies
├── README.md                     # This file
└── src/
    └── support_agent/
        ├── __init__.py
        ├── main.py               # CLI entry point
        ├── crew.py               # Crew orchestration
        ├── database.py           # Database models and mock data
        ├── config/
        │   ├── agents.yaml       # Agent definitions
        │   └── tasks.yaml        # Task definitions
        ├── tools/
        │   ├── __init__.py
        │   ├── datetime_tool.py  # DateTime operations
        │   ├── sql_tool.py       # Database queries (SELECT, INSERT, UPDATE only)
        │   ├── perplexity_tool.py# External search
        │   └── report_tool.py    # Report generation
        └── memory/
            ├── __init__.py
            └── memory_handler.py # Conversation persistence
```

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API Keys

Edit `.env` file and add your API keys:

```bash
GEMINI_API_KEY=your_actual_gemini_api_key
PERPLEXITY_API_KEY=your_actual_perplexity_api_key
OPENAI_API_KEY=your_actual_openai_api_key
```

To get API keys:
- **Gemini**: https://ai.google.dev/
- **Perplexity**: https://www.perplexity.ai/settings/api
- **OpenAI**: https://platform.openai.com/account/api-keys

### 3. Initialize Database

Run the database script to create and populate mock data:

```bash
python src/support_agent/database.py
```

This creates:
- 100 customers
- 50 products (across 5 categories)
- 200 orders with payment information
- 100 deliveries with tracking numbers
- All data from the last 1-3 months

### 4. Run the Agent

```bash
python src/support_agent/main.py
```

## Usage Examples

Once the CLI is running, you can interact with the agent naturally:

```
Customer Support Agent: How can I help you today?

> What's the status of order #42?

> Can you show me all delivered orders for customer john@example.com?

> Update the delivery status for tracking number FDX123456789012 to "Out for Delivery"

> Generate a report for ticket #5

> Search for information about shipping policies for electronics

> exit
```

## Database Schema

### Main Tables
- **customers**: Customer information (name, email, phone, address)
- **products**: Product catalog with categories and pricing
- **orders**: Order records with customer and product references
- **payments**: Payment details (method, transaction ID, status)
- **deliveries**: Shipment tracking (carrier, tracking number, status)

### Support Tables
- **support_tickets**: Issue tracking with resolution status
- **conversation_memory**: Complete conversation history for each ticket
- **support_logs**: Legacy logging (retained for compatibility)

## Tools Available to Agent

1. **DateTimeTool**: Current date/time, delivery estimates, business day calculations
2. **SQLTool**: Safe database queries (SELECT, INSERT, UPDATE - DELETE restricted)
3. **PerplexityTool**: External knowledge search for complex queries
4. **ReportTool**: Generates structured 100-word reports with template format

## Memory System

- **Database Persistence**: Complete conversation history stored in `conversation_memory` table
- **Support Tickets**: All interactions automatically logged with issue tracking and resolution status
- **Cross-Session Context**: Ticket-based system allows follow-up questions in future sessions
- **No External Dependencies**: Memory system uses SQLite - no additional API keys needed

## Safety Features

- DELETE operations are restricted to prevent accidental data loss
- All SQL queries use parameterized statements to prevent injection
- API rate limiting and error handling
- Graceful fallbacks for missing API keys

## Development

Built with:
- **CrewAI**: Multi-agent orchestration framework (memory feature disabled)
- **LangChain**: LLM integration and tooling
- **Gemini 1.5 Flash**: Fast, efficient language model from Google
- **SQLAlchemy**: Database ORM
- **Faker**: Realistic mock data generation

