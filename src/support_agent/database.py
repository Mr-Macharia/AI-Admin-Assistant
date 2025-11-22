import os
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from sqlalchemy.sql import func
from faker import Faker
import random
from datetime import datetime, timedelta
import json

Base = declarative_base()

class Customer(Base):
    __tablename__ = 'customers'
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    phone = Column(String)
    address = Column(String)
    created_at = Column(DateTime, default=func.now())

    orders = relationship("Order", back_populates="customer")

class Product(Base):
    __tablename__ = 'products'
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(Text)
    price = Column(Float, nullable=False)
    stock = Column(Integer, default=0)

class Order(Base):
    __tablename__ = 'orders'
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey('customers.id'))
    product_id = Column(Integer, ForeignKey('products.id'))
    order_date = Column(DateTime, default=func.now())
    quantity = Column(Integer, default=1)
    total_amount = Column(Float, nullable=False)
    status = Column(String, default="Pending") # Pending, Processing, Shipped, Delivered, Cancelled
    
    customer = relationship("Customer", back_populates="orders")
    product = relationship("Product")
    payment = relationship("Payment", back_populates="order", uselist=False)
    delivery = relationship("Delivery", back_populates="order", uselist=False)

class Payment(Base):
    __tablename__ = 'payments'
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey('orders.id'), unique=True)
    payment_method = Column(String, nullable=False)  # Credit Card, PayPal, Debit Card, Bank Transfer
    transaction_id = Column(String, unique=True, nullable=False)
    amount = Column(Float, nullable=False)
    payment_status = Column(String, default="Completed")  # Pending, Completed, Failed, Refunded
    payment_date = Column(DateTime, default=func.now())
    
    order = relationship("Order", back_populates="payment")

class Delivery(Base):
    __tablename__ = 'deliveries'
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey('orders.id'), unique=True)
    tracking_number = Column(String, unique=True, nullable=False)
    carrier = Column(String, nullable=False)  # FedEx, UPS, DHL, USPS
    delivery_status = Column(String, default="Processing")  # Processing, In Transit, Out for Delivery, Delivered, Failed
    estimated_delivery = Column(DateTime)
    actual_delivery = Column(DateTime, nullable=True)
    shipping_address = Column(Text)
    
    order = relationship("Order", back_populates="delivery")

class SupportTicket(Base):
    __tablename__ = 'support_tickets'
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey('customers.id'))
    issue_description = Column(Text, nullable=False)
    agent_response = Column(Text)
    conversation_history = Column(Text)  # JSON stored as text
    status = Column(String, default="Open")  # Open, In Progress, Resolved, Closed
    created_at = Column(DateTime, default=func.now())
    resolved_at = Column(DateTime, nullable=True)
    
    customer = relationship("Customer")
    conversations = relationship("ConversationMemory", back_populates="ticket")

class ConversationMemory(Base):
    __tablename__ = 'conversation_memory'
    id = Column(Integer, primary_key=True)
    ticket_id = Column(Integer, ForeignKey('support_tickets.id'))
    message_role = Column(String, nullable=False)  # 'user' or 'assistant'
    message_content = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=func.now())
    
    ticket = relationship("SupportTicket", back_populates="conversations")

class SupportLog(Base):
    __tablename__ = 'support_logs'
    id = Column(Integer, primary_key=True)
    query = Column(Text, nullable=False)
    response = Column(Text)
    timestamp = Column(DateTime, default=func.now())

# Database Setup
DB_NAME = "shop.db"
engine = create_engine(f"sqlite:///{DB_NAME}")
SessionLocal = sessionmaker(bind=engine)

def init_db():
    Base.metadata.create_all(engine)
    print(f"Database {DB_NAME} initialized.")

def populate_mock_data(num_customers=100, num_products=50, num_orders=200):
    session = SessionLocal()
    fake = Faker()

    # Check if data exists to avoid duplicates on re-run
    if session.query(Customer).count() > 0:
        print("Database already populated.")
        session.close()
        return

    print("Populating mock data...")

    # Define product categories with appropriate price ranges
    product_categories = {
        "Electronics": (100, 2000),
        "Clothing": (20, 200),
        "Home & Garden": (30, 500),
        "Books": (10, 50),
        "Sports & Outdoors": (25, 300)
    }
    
    # Payment method distribution
    payment_methods = ["Credit Card"] * 60 + ["PayPal"] * 25 + ["Debit Card"] * 10 + ["Bank Transfer"] * 5
    
    # Carrier options with tracking format
    carriers = {
        "FedEx": "FDX",
        "UPS": "1Z",
        "DHL": "DHL",
        "USPS": "9400"
    }

    # Create Customers
    customers = []
    for _ in range(num_customers):
        customer = Customer(
            name=fake.name(),
            email=fake.email(),
            phone=fake.phone_number(),
            address=fake.address()
        )
        customers.append(customer)
    session.add_all(customers)
    session.commit()
    print(f"Created {num_customers} customers")

    # Create Products with categories
    products = []
    for _ in range(num_products):
        category = random.choice(list(product_categories.keys()))
        price_range = product_categories[category]
        
        product = Product(
            name=f"{category} - {fake.word().capitalize()} {fake.word().capitalize()}",
            description=fake.text(max_nb_chars=200),
            price=round(random.uniform(price_range[0], price_range[1]), 2),
            stock=random.randint(0, 100)
        )
        products.append(product)
    session.add_all(products)
    session.commit()
    print(f"Created {num_products} products")

    # Create Orders with Payments (1-3 months ago)
    three_months_ago = datetime.now() - timedelta(days=90)
    one_month_ago = datetime.now() - timedelta(days=30)
    
    orders = []
    for i in range(num_orders):
        customer = random.choice(customers)
        product = random.choice(products)
        quantity = random.randint(1, 5)
        total_amount = round(product.price * quantity, 2)
        
        # Order date between 1-3 months ago
        order_date = fake.date_time_between(start_date=three_months_ago, end_date='now')
        
        # Determine status based on how old the order is
        days_since_order = (datetime.now() - order_date).days
        if days_since_order > 10:
            status = random.choice(["Delivered", "Delivered", "Delivered", "Cancelled"])
        elif days_since_order > 5:
            status = random.choice(["Shipped", "Delivered"])
        else:
            status = random.choice(["Processing", "Shipped", "Pending"])
        
        order = Order(
            customer_id=customer.id,
            product_id=product.id,
            order_date=order_date,
            quantity=quantity,
            total_amount=total_amount,
            status=status
        )
        session.add(order)
        session.flush()  # Get order ID
        
        # Create Payment for each order
        payment_method = random.choice(payment_methods)
        transaction_id = f"TXN-{fake.uuid4()[:12].upper()}"
        payment_status = "Failed" if status == "Cancelled" else random.choice(["Completed"] * 95 + ["Refunded"] * 5)
        
        payment = Payment(
            order_id=order.id,
            payment_method=payment_method,
            transaction_id=transaction_id,
            amount=total_amount,
            payment_status=payment_status,
            payment_date=order_date
        )
        session.add(payment)
        orders.append(order)
    
    session.commit()
    print(f"Created {num_orders} orders with payments")

    # Create Deliveries (only for non-cancelled orders, limiting to 100)
    deliverable_orders = [o for o in orders if o.status != "Cancelled"]
    selected_orders = random.sample(deliverable_orders, min(100, len(deliverable_orders)))
    
    for order in selected_orders:
        carrier_name = random.choice(list(carriers.keys()))
        tracking_prefix = carriers[carrier_name]
        tracking_number = f"{tracking_prefix}{fake.random_number(digits=12)}"
        
        # Determine delivery status based on order status
        if order.status == "Delivered":
            delivery_status = "Delivered"
            estimated_delivery = order.order_date + timedelta(days=random.randint(3, 7))
            actual_delivery = estimated_delivery + timedelta(days=random.randint(-1, 2))
        elif order.status == "Shipped":
            delivery_status = random.choice(["In Transit", "Out for Delivery"])
            estimated_delivery = datetime.now() + timedelta(days=random.randint(1, 3))
            actual_delivery = None
        else:
            delivery_status = "Processing"
            estimated_delivery = datetime.now() + timedelta(days=random.randint(2, 7))
            actual_delivery = None
        
        delivery = Delivery(
            order_id=order.id,
            tracking_number=tracking_number,
            carrier=carrier_name,
            delivery_status=delivery_status,
            estimated_delivery=estimated_delivery,
            actual_delivery=actual_delivery,
            shipping_address=order.customer.address
        )
        session.add(delivery)
    
    session.commit()
    print(f"Created {len(selected_orders)} deliveries")
    print("Mock data population complete.")
    session.close()

if __name__ == "__main__":
    init_db()
    populate_mock_data()
