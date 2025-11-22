#!/usr/bin/env python
"""Main entry point for AI Admin Support Assistant CLI"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from crew import SupportAgentCrew
from memory.memory_handler import MemoryHandler
from database import init_db, SessionLocal, Customer

# Load environment variables
load_dotenv()


def check_database():
    """Check if database exists and is populated."""
    db_path = Path("shop.db")
    
    if not db_path.exists():
        print("Database not found!")
        print("\nPlease run the following command to initialize the database:")
        print("  python src/support_agent/database.py")
        print("\nThis will create and populate the database with mock data.")
        return False
    
    # Check if database has data
    session = SessionLocal()
    customer_count = session.query(Customer).count()
    session.close()
    
    if customer_count == 0:
        print("Database is empty!")
        print("\nPlease run the following command to populate the database:")
        print("  python src/support_agent/database.py")
        return False
    
    return True


def check_api_keys():
    """Check if API keys are configured."""
    gemini_key = os.getenv("GEMINI_API_KEY")
    perplexity_key = os.getenv("PERPLEXITY_API_KEY")
    
    warnings = []
    
    if not gemini_key or gemini_key == "your_gemini_api_key_here":
        warnings.append("GEMINI_API_KEY not configured - Agent will not work without this!")
        warnings.append("   Get your key at: https://ai.google.dev/")
    
    if not perplexity_key or perplexity_key == "your_perplexity_api_key_here":
        warnings.append("PERPLEXITY_API_KEY not configured - External search will use mock responses")
        warnings.append("   Get your key at: https://www.perplexity.ai/settings/api")
    
    if warnings:
        print("\n".join(warnings))
        print()
        
        if not gemini_key or gemini_key == "your_gemini_api_key_here":
            print("Cannot proceed without GEMINI_API_KEY. Please add it to .env file.")
            return False
    
    return True


def print_welcome():
    """Print welcome message."""
    print("=" * 60)
    print(" AI ADMIN SUPPORT ASSISTANT")
    print("=" * 60)
    print("\nWelcome, Admin! I'm here to help you respond to customer queries about:")
    print("  • Customer information and order history")
    print("  • Product details and availability")
    print("  • Order status and tracking")
    print("  • Payment information")
    print("  • Delivery updates")
    print("  • General inquiries and complaints")
    print("\nType 'exit' or 'quit' to end the session.")
    print("=" * 60)
    print()


def main():
    """Main CLI interface."""
    
    # Check database
    if not check_database():
        sys.exit(1)
    
    # Check API keys
    if not check_api_keys():
        sys.exit(1)
    
    # Print welcome message
    print_welcome()
    
    # Initialize memory handler
    memory_handler = MemoryHandler()
    
    # Create a new support ticket for this session
    ticket_id = memory_handler.create_ticket(
        issue_description="New admin support session"
    )
    
    print(f"📋 Support Ticket #{ticket_id} created\n")
    
    # Initialize crew
    try:
        print("Initializing AI Agent...", end=" ", flush=True)
        support_crew = SupportAgentCrew()
        crew = support_crew.crew()
        print("✓ Ready!\n")
    except Exception as e:
        print(f"\n Error initializing agent: {str(e)}")
        memory_handler.close()
        sys.exit(1)
    
    # Main interaction loop
    while True:
        try:
            # Get admin input
            user_input = input("Admin: ").strip()
            
            if not user_input:
                continue
            
            # Check for exit commands
            if user_input.lower() in ['exit', 'quit', 'bye', 'goodbye']:
                print("\n👋 Admin session ended. All interactions have been logged.")
                print(f"📋 Support Ticket #{ticket_id} closed.")
                
                # Update ticket status
                memory_handler.update_ticket(
                    ticket_id,
                    status="Closed"
                )
                
                break
            
            # Log admin query
            memory_handler.log_message(ticket_id, "admin", user_input)
            
            # Get conversation context
            context = memory_handler.format_conversation_context(ticket_id, limit=5)
            
            # Prepare inputs for the crew
            inputs = {
                "query": user_input,
                "context": context,
                "update_request": user_input,
                "ticket_info": f"Ticket #{ticket_id}: {user_input}"
            }
            
            # Execute crew
            print("\nAgent: ", end="", flush=True)
            
            try:
                result = crew.kickoff(inputs=inputs)
                
                # Extract the response
                if hasattr(result, 'raw'):
                    response = result.raw
                elif hasattr(result, 'output'):
                    response = result.output
                else:
                    response = str(result)
                
                print(response)
                print()
                
                # Log agent response
                memory_handler.log_message(ticket_id, "assistant", response)
                
                # Update ticket with latest response
                memory_handler.update_ticket(
                    ticket_id,
                    agent_response=response[:500],  # Store first 500 chars
                    status="In Progress"
                )
                
            except Exception as e:
                error_msg = f"I apologize, but I encountered an error: {str(e)}"
                print(error_msg)
                print()
                
                # Log error
                memory_handler.log_message(ticket_id, "assistant", error_msg)
        
        except KeyboardInterrupt:
            print("\n\n👋 Session interrupted. Goodbye!")
            memory_handler.update_ticket(ticket_id, status="Closed")
            break
        
        except Exception as e:
            print(f"\n❌ Unexpected error: {str(e)}")
            print("Please try again or type 'exit' to quit.\n")
    
    # Close memory handler
    memory_handler.close()
    
    print(f"\n📊 Session Summary:")
    summary = memory_handler.get_ticket_summary(ticket_id)
    print(f"   Ticket ID: {summary.get('ticket_id')}")
    print(f"   Messages: {summary.get('message_count')}")
    print(f"   Status: {summary.get('status')}")
    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
