"""Memory Handler for persistent conversation storage"""

import json
from datetime import datetime
from typing import Optional, Dict, List
from database import SessionLocal, SupportTicket, ConversationMemory, Customer


class MemoryHandler:
    """Handles persistent storage of conversations and support tickets."""
    
    def __init__(self):
        """Initialize the memory handler."""
        self.session = SessionLocal()
        self.current_ticket_id = None
    
    def create_ticket(self, customer_id: Optional[int] = None, 
                     issue_description: str = "General inquiry") -> int:
        """Create a new support ticket.
        
        Args:
            customer_id: ID of the customer (optional)
            issue_description: Brief description of the issue
            
        Returns:
            The ID of the created ticket
        """
        try:
            ticket = SupportTicket(
                customer_id=customer_id,
                issue_description=issue_description,
                conversation_history="[]",
                status="Open",
                created_at=datetime.now()
            )
            
            self.session.add(ticket)
            self.session.commit()
            
            self.current_ticket_id = ticket.id
            return ticket.id
        
        except Exception as e:
            self.session.rollback()
            raise Exception(f"Error creating ticket: {str(e)}")
    
    def get_ticket(self, ticket_id: int) -> Optional[SupportTicket]:
        """Retrieve a support ticket by ID.
        
        Args:
            ticket_id: ID of the ticket to retrieve
            
        Returns:
            SupportTicket object or None if not found
        """
        return self.session.query(SupportTicket).filter(
            SupportTicket.id == ticket_id
        ).first()
    
    def log_message(self, ticket_id: int, role: str, content: str) -> None:
        """Log a message to the conversation memory.
        
        Args:
            ticket_id: ID of the support ticket
            role: 'user' or 'assistant'
            content: The message content
        """
        try:
            # Create conversation memory entry
            memory = ConversationMemory(
                ticket_id=ticket_id,
                message_role=role,
                message_content=content,
                timestamp=datetime.now()
            )
            
            self.session.add(memory)
            
            # Update ticket's conversation history
            ticket = self.get_ticket(ticket_id)
            if ticket:
                history = json.loads(ticket.conversation_history) if ticket.conversation_history else []
                history.append({
                    "role": role,
                    "content": content,
                    "timestamp": datetime.now().isoformat()
                })
                ticket.conversation_history = json.dumps(history)
            
            self.session.commit()
        
        except Exception as e:
            self.session.rollback()
            raise Exception(f"Error logging message: {str(e)}")
    
    def get_conversation_history(self, ticket_id: int, limit: Optional[int] = None) -> List[Dict]:
        """Retrieve conversation history for a ticket.
        
        Args:
            ticket_id: ID of the support ticket
            limit: Maximum number of messages to retrieve (most recent)
            
        Returns:
            List of conversation messages
        """
        query = self.session.query(ConversationMemory).filter(
            ConversationMemory.ticket_id == ticket_id
        ).order_by(ConversationMemory.timestamp)
        
        if limit:
            # Get most recent messages
            query = query.limit(limit)
        
        messages = query.all()
        
        return [{
            "role": msg.message_role,
            "content": msg.message_content,
            "timestamp": msg.timestamp.isoformat() if msg.timestamp else None
        } for msg in messages]
    
    def update_ticket(self, ticket_id: int, agent_response: Optional[str] = None,
                     status: Optional[str] = None) -> None:
        """Update a support ticket.
        
        Args:
            ticket_id: ID of the ticket to update
            agent_response: Summary of agent's response
            status: New status ('Open', 'In Progress', 'Resolved', 'Closed')
        """
        try:
            ticket = self.get_ticket(ticket_id)
            if not ticket:
                raise Exception(f"Ticket {ticket_id} not found")
            
            if agent_response:
                ticket.agent_response = agent_response
            
            if status:
                ticket.status = status
                
                # Set resolved_at timestamp if status is Resolved or Closed
                if status in ["Resolved", "Closed"] and not ticket.resolved_at:
                    ticket.resolved_at = datetime.now()
            
            self.session.commit()
        
        except Exception as e:
            self.session.rollback()
            raise Exception(f"Error updating ticket: {str(e)}")
    
    def get_customer_tickets(self, customer_id: int, limit: int = 10) -> List[Dict]:
        """Get all tickets for a specific customer.
        
        Args:
            customer_id: ID of the customer
            limit: Maximum number of tickets to retrieve
            
        Returns:
            List of ticket summaries
        """
        tickets = self.session.query(SupportTicket).filter(
            SupportTicket.customer_id == customer_id
        ).order_by(SupportTicket.created_at.desc()).limit(limit).all()
        
        return [{
            "id": t.id,
            "issue_description": t.issue_description,
            "status": t.status,
            "created_at": t.created_at.isoformat() if t.created_at else None,
            "resolved_at": t.resolved_at.isoformat() if t.resolved_at else None
        } for t in tickets]
    
    def search_customer_by_email(self, email: str) -> Optional[int]:
        """Find customer ID by email.
        
        Args:
            email: Customer's email address
            
        Returns:
            Customer ID or None if not found
        """
        customer = self.session.query(Customer).filter(
            Customer.email.ilike(f"%{email}%")
        ).first()
        
        return customer.id if customer else None
    
    def format_conversation_context(self, ticket_id: int, limit: int = 5) -> str:
        """Format recent conversation history as context string.
        
        Args:
            ticket_id: ID of the support ticket
            limit: Number of recent messages to include
            
        Returns:
            Formatted conversation context
        """
        history = self.get_conversation_history(ticket_id, limit)
        
        if not history:
            return "No previous conversation history."
        
        context_lines = []
        for msg in history:
            role_label = "Customer" if msg["role"] == "user" else "Agent"
            context_lines.append(f"{role_label}: {msg['content']}")
        
        return "\n".join(context_lines)
    
    def get_ticket_summary(self, ticket_id: int) -> Dict:
        """Get a summary of the ticket.
        
        Args:
            ticket_id: ID of the support ticket
            
        Returns:
            Dictionary with ticket summary
        """
        ticket = self.get_ticket(ticket_id)
        if not ticket:
            return {"error": f"Ticket {ticket_id} not found"}
        
        message_count = self.session.query(ConversationMemory).filter(
            ConversationMemory.ticket_id == ticket_id
        ).count()
        
        return {
            "ticket_id": ticket.id,
            "customer_id": ticket.customer_id,
            "issue_description": ticket.issue_description,
            "status": ticket.status,
            "created_at": ticket.created_at.isoformat() if ticket.created_at else None,
            "resolved_at": ticket.resolved_at.isoformat() if ticket.resolved_at else None,
            "message_count": message_count,
            "agent_response": ticket.agent_response
        }
    
    def close(self):
        """Close the database session."""
        self.session.close()
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
