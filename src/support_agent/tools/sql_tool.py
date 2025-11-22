"""SQL Tool for safe database operations"""

from crewai.tools import BaseTool
from typing import Type, Optional
from pydantic import BaseModel, Field
import sys
import os
import json

# Add parent directory to path to import database module
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import SessionLocal, Customer, Product, Order, Payment, Delivery, SupportTicket
from sqlalchemy import text


class SQLInput(BaseModel):
    """Input schema for SQL operations."""
    operation: str = Field(
        ...,
        description="Operation to perform: 'query_customers', 'query_products', 'query_orders', 'query_payments', 'query_deliveries', 'update_order_status', 'update_delivery_status', 'search'"
    )
    filters: Optional[dict] = Field(None, description="Filters for the query (e.g., {'id': 5, 'email': 'user@example.com'})")
    order_id: Optional[int] = Field(None, description="Order ID for update operations")
    delivery_id: Optional[int] = Field(None, description="Delivery ID for update operations")
    new_status: Optional[str] = Field(None, description="New status value for update operations")
    search_term: Optional[str] = Field(None, description="Search term for general search")
    limit: Optional[int] = Field(10, description="Maximum number of results to return")


class SQLTool(BaseTool):
    name: str = "Database Query Tool"
    description: str = """Safely query and update the shop database. Available operations:
    
    QUERY OPERATIONS:
    - query_customers: Get customer information (filters: id, name, email, phone)
    - query_products: Get product details (filters: id, name, price, stock)
    - query_orders: Get order information (filters: id, customer_id, status, product_id)
    - query_payments: Get payment details (filters: id, order_id, payment_method, payment_status)
    - query_deliveries: Get delivery tracking (filters: id, order_id, tracking_number, carrier, delivery_status)
    
    UPDATE OPERATIONS:
    - update_order_status: Update order status (requires: order_id, new_status)
    - update_delivery_status: Update delivery status (requires: delivery_id, new_status)
    
    SEARCH:
    - search: General search across customers, products, and orders (requires: search_term)
    
    NOTE: DELETE operations are strictly prohibited for data safety.
    """
    args_schema: Type[BaseModel] = SQLInput

    def _run(self, operation: str, filters: Optional[dict] = None, order_id: Optional[int] = None,
             delivery_id: Optional[int] = None, new_status: Optional[str] = None, 
             search_term: Optional[str] = None, limit: int = 10) -> str:
        """Execute SQL operations safely."""
        
        session = SessionLocal()
        
        try:
            # Check for DELETE operations (prohibited)
            if 'delete' in operation.lower():
                raise PermissionError("DELETE operations are strictly prohibited. Please contact system administrator for data deletion requests.")
            
            # Query operations
            if operation == "query_customers":
                return self._query_customers(session, filters, limit)
            
            elif operation == "query_products":
                return self._query_products(session, filters, limit)
            
            elif operation == "query_orders":
                return self._query_orders(session, filters, limit)
            
            elif operation == "query_payments":
                return self._query_payments(session, filters, limit)
            
            elif operation == "query_deliveries":
                return self._query_deliveries(session, filters, limit)
            
            # Update operations
            elif operation == "update_order_status":
                if not order_id or not new_status:
                    return "Error: order_id and new_status are required for update_order_status"
                return self._update_order_status(session, order_id, new_status)
            
            elif operation == "update_delivery_status":
                if not delivery_id or not new_status:
                    return "Error: delivery_id and new_status are required for update_delivery_status"
                return self._update_delivery_status(session, delivery_id, new_status)
            
            # Search operation
            elif operation == "search":
                if not search_term:
                    return "Error: search_term is required for search operation"
                return self._search(session, search_term, limit)
            
            else:
                return f"Error: Unknown operation '{operation}'"
        
        except PermissionError as e:
            return f"Permission Error: {str(e)}"
        except Exception as e:
            session.rollback()
            return f"Error executing SQL operation: {str(e)}"
        finally:
            session.close()

    def _query_customers(self, session, filters: Optional[dict], limit: int) -> str:
        """Query customers with optional filters."""
        query = session.query(Customer)
        
        if filters:
            if 'id' in filters:
                query = query.filter(Customer.id == filters['id'])
            if 'name' in filters:
                query = query.filter(Customer.name.ilike(f"%{filters['name']}%"))
            if 'email' in filters:
                query = query.filter(Customer.email.ilike(f"%{filters['email']}%"))
            if 'phone' in filters:
                query = query.filter(Customer.phone.ilike(f"%{filters['phone']}%"))
        
        results = query.limit(limit).all()
        
        customers = [{
            "id": c.id,
            "name": c.name,
            "email": c.email,
            "phone": c.phone,
            "address": c.address,
            "created_at": c.created_at.isoformat() if c.created_at else None
        } for c in results]
        
        return json.dumps({"count": len(customers), "customers": customers}, indent=2)

    def _query_products(self, session, filters: Optional[dict], limit: int) -> str:
        """Query products with optional filters."""
        query = session.query(Product)
        
        if filters:
            if 'id' in filters:
                query = query.filter(Product.id == filters['id'])
            if 'name' in filters:
                query = query.filter(Product.name.ilike(f"%{filters['name']}%"))
            if 'price' in filters:
                query = query.filter(Product.price == filters['price'])
            if 'stock' in filters:
                query = query.filter(Product.stock >= filters['stock'])
        
        results = query.limit(limit).all()
        
        products = [{
            "id": p.id,
            "name": p.name,
            "description": p.description,
            "price": p.price,
            "stock": p.stock
        } for p in results]
        
        return json.dumps({"count": len(products), "products": products}, indent=2)

    def _query_orders(self, session, filters: Optional[dict], limit: int) -> str:
        """Query orders with optional filters."""
        query = session.query(Order)
        
        if filters:
            if 'id' in filters:
                query = query.filter(Order.id == filters['id'])
            if 'customer_id' in filters:
                query = query.filter(Order.customer_id == filters['customer_id'])
            if 'product_id' in filters:
                query = query.filter(Order.product_id == filters['product_id'])
            if 'status' in filters:
                query = query.filter(Order.status.ilike(f"%{filters['status']}%"))
        
        results = query.limit(limit).all()
        
        orders = [{
            "id": o.id,
            "customer_id": o.customer_id,
            "customer_name": o.customer.name if o.customer else None,
            "product_id": o.product_id,
            "product_name": o.product.name if o.product else None,
            "quantity": o.quantity,
            "total_amount": o.total_amount,
            "order_date": o.order_date.isoformat() if o.order_date else None,
            "status": o.status
        } for o in results]
        
        return json.dumps({"count": len(orders), "orders": orders}, indent=2)

    def _query_payments(self, session, filters: Optional[dict], limit: int) -> str:
        """Query payments with optional filters."""
        query = session.query(Payment)
        
        if filters:
            if 'id' in filters:
                query = query.filter(Payment.id == filters['id'])
            if 'order_id' in filters:
                query = query.filter(Payment.order_id == filters['order_id'])
            if 'payment_method' in filters:
                query = query.filter(Payment.payment_method.ilike(f"%{filters['payment_method']}%"))
            if 'payment_status' in filters:
                query = query.filter(Payment.payment_status.ilike(f"%{filters['payment_status']}%"))
        
        results = query.limit(limit).all()
        
        payments = [{
            "id": p.id,
            "order_id": p.order_id,
            "payment_method": p.payment_method,
            "transaction_id": p.transaction_id,
            "amount": p.amount,
            "payment_status": p.payment_status,
            "payment_date": p.payment_date.isoformat() if p.payment_date else None
        } for p in results]
        
        return json.dumps({"count": len(payments), "payments": payments}, indent=2)

    def _query_deliveries(self, session, filters: Optional[dict], limit: int) -> str:
        """Query deliveries with optional filters."""
        query = session.query(Delivery)
        
        if filters:
            if 'id' in filters:
                query = query.filter(Delivery.id == filters['id'])
            if 'order_id' in filters:
                query = query.filter(Delivery.order_id == filters['order_id'])
            if 'tracking_number' in filters:
                query = query.filter(Delivery.tracking_number.ilike(f"%{filters['tracking_number']}%"))
            if 'carrier' in filters:
                query = query.filter(Delivery.carrier.ilike(f"%{filters['carrier']}%"))
            if 'delivery_status' in filters:
                query = query.filter(Delivery.delivery_status.ilike(f"%{filters['delivery_status']}%"))
        
        results = query.limit(limit).all()
        
        deliveries = [{
            "id": d.id,
            "order_id": d.order_id,
            "tracking_number": d.tracking_number,
            "carrier": d.carrier,
            "delivery_status": d.delivery_status,
            "estimated_delivery": d.estimated_delivery.isoformat() if d.estimated_delivery else None,
            "actual_delivery": d.actual_delivery.isoformat() if d.actual_delivery else None,
            "shipping_address": d.shipping_address
        } for d in results]
        
        return json.dumps({"count": len(deliveries), "deliveries": deliveries}, indent=2)

    def _update_order_status(self, session, order_id: int, new_status: str) -> str:
        """Update order status."""
        order = session.query(Order).filter(Order.id == order_id).first()
        
        if not order:
            return f"Error: Order with ID {order_id} not found"
        
        old_status = order.status
        order.status = new_status
        session.commit()
        
        return json.dumps({
            "success": True,
            "order_id": order_id,
            "old_status": old_status,
            "new_status": new_status,
            "message": f"Order #{order_id} status updated from '{old_status}' to '{new_status}'"
        }, indent=2)

    def _update_delivery_status(self, session, delivery_id: int, new_status: str) -> str:
        """Update delivery status."""
        delivery = session.query(Delivery).filter(Delivery.id == delivery_id).first()
        
        if not delivery:
            return f"Error: Delivery with ID {delivery_id} not found"
        
        old_status = delivery.delivery_status
        delivery.delivery_status = new_status
        
        # If status is "Delivered", set actual delivery date
        if new_status.lower() == "delivered" and not delivery.actual_delivery:
            from datetime import datetime
            delivery.actual_delivery = datetime.now()
        
        session.commit()
        
        return json.dumps({
            "success": True,
            "delivery_id": delivery_id,
            "tracking_number": delivery.tracking_number,
            "old_status": old_status,
            "new_status": new_status,
            "actual_delivery": delivery.actual_delivery.isoformat() if delivery.actual_delivery else None,
            "message": f"Delivery #{delivery_id} status updated from '{old_status}' to '{new_status}'"
        }, indent=2)

    def _search(self, session, search_term: str, limit: int) -> str:
        """General search across multiple tables."""
        results = {
            "search_term": search_term,
            "customers": [],
            "products": [],
            "orders": []
        }
        
        # Search customers
        customers = session.query(Customer).filter(
            (Customer.name.ilike(f"%{search_term}%")) |
            (Customer.email.ilike(f"%{search_term}%"))
        ).limit(limit).all()
        
        results["customers"] = [{
            "id": c.id,
            "name": c.name,
            "email": c.email
        } for c in customers]
        
        # Search products
        products = session.query(Product).filter(
            (Product.name.ilike(f"%{search_term}%")) |
            (Product.description.ilike(f"%{search_term}%"))
        ).limit(limit).all()
        
        results["products"] = [{
            "id": p.id,
            "name": p.name,
            "price": p.price
        } for p in products]
        
        # Search orders by ID if search term is numeric
        try:
            order_id = int(search_term)
            order = session.query(Order).filter(Order.id == order_id).first()
            if order:
                results["orders"].append({
                    "id": order.id,
                    "customer_name": order.customer.name if order.customer else None,
                    "status": order.status,
                    "total_amount": order.total_amount
                })
        except ValueError:
            pass
        
        return json.dumps(results, indent=2)
