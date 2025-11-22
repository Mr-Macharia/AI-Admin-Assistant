# Quick Start Guide

## 🚀 Setup Instructions

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Configure API Keys

Edit the `.env` file in the root directory and add your API keys:

```bash
GEMINI_API_KEY=your_actual_gemini_api_key_here
PERPLEXITY_API_KEY=your_actual_perplexity_api_key_here
```

**Get API Keys:**
- **Gemini API**: https://ai.google.dev/
- **Perplexity API**: https://www.perplexity.ai/settings/api

### Step 3: Initialize Database

```bash
python src/support_agent/database.py
```

This will create `shop.db` with:
- 100 customers
- 50 products (across 5 categories: Electronics, Clothing, Home & Garden, Books, Sports & Outdoors)
- 200 orders with payment information
- 100 deliveries with realistic tracking numbers (FedEx, UPS, DHL, USPS)
- All data from the last 1-3 months

### Step 4: Run the Agent

```bash
python src/support_agent/main.py
```

## 💬 Example Conversations

Once running, try these queries:

```
> What's the status of order #42?

> Show me all orders for customer with email john.doe@example.com

> Update delivery status for tracking number FDX123456789012 to "Delivered"

> Search for information about our return policy

> Generate a report for this ticket

> What products do we have in the Electronics category?

> Show me payment details for order #15
```

## 🛠️ Features

✅ **Customer Information Retrieval** - Access customer details, order history  
✅ **Product Management** - Query products by category, name, price  
✅ **Order Tracking** - Full order lifecycle management  
✅ **Payment Processing** - Track payments by method, status, transaction ID  
✅ **Delivery Tracking** - Real carrier tracking (FedEx, UPS, DHL, USPS)  
✅ **DateTime Operations** - Delivery estimates, date calculations  
✅ **External Search** - Perplexity API integration for policies/procedures  
✅ **Report Generation** - Automated 100-word summaries  
✅ **Database Memory System** - Persistent conversation storage in SQLite  
✅ **Support Tickets** - Full conversation logging and tracking  

## 🔒 Safety Features

- ❌ DELETE operations are **restricted**
- ✅ Parameterized SQL queries prevent injection
- ✅ API error handling with fallbacks
- ✅ Graceful degradation when API keys missing

## 📁 Project Structure

```
AI Support Agent/
├── .env                          # API configuration
├── requirements.txt              # Dependencies
├── README.md                     # Full documentation
├── QUICKSTART.md                 # This file
└── src/support_agent/
    ├── main.py                   # CLI entry point
    ├── crew.py                   # Crew orchestration
    ├── database.py               # Database & mock data
    ├── config/
    │   ├── agents.yaml           # Agent configuration
    │   └── tasks.yaml            # Task definitions
    ├── tools/
    │   ├── datetime_tool.py      # Date/time operations
    │   ├── sql_tool.py           # Database queries
    │   ├── perplexity_tool.py    # External search
    │   └── report_tool.py        # Report generation
    └── memory/
        └── memory_handler.py     # Conversation persistence
```

## 🐛 Troubleshooting

**Database not found:**
```bash
python src/support_agent/database.py
```

**API key errors:**
- Check `.env` file exists in root directory
- Verify API keys are not placeholder values
- Gemini API key is **required**

**Import errors:**
```bash
pip install -r requirements.txt --upgrade
```

## 📊 Database Schema

**Main Tables:**
- `customers` - Customer profiles
- `products` - Product catalog with categories
- `orders` - Order records with quantities
- `payments` - Payment details (60% CC, 25% PayPal, 10% Debit, 5% Bank)
- `deliveries` - Shipment tracking with carriers

**Support Tables:**
- `support_tickets` - Issue tracking with resolution
- `conversation_memory` - Full conversation history
- `support_logs` - Legacy logging (retained for compatibility)

## 🎯 Next Steps

1. ✅ Install dependencies
2. ✅ Add API keys to `.env`
3. ✅ Run `database.py` to create mock data
4. ✅ Run `main.py` to start chatting
5. 🚀 Test different queries and scenarios!

---

**Need Help?** Check the full `README.md` for detailed documentation.
