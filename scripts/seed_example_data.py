#!/usr/bin/env python3
"""
Seed script to add example Q&A pairs to the database.
This script adds example data and generates embeddings for them.
"""

import os
import sys
import requests
import time
from dotenv import load_dotenv

# Add parent directory to path to import app modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

load_dotenv()

# Configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/company_discovery?sslmode=disable")
FLASK_SERVICE_URL = os.getenv("FLASK_SERVICE_URL", "http://localhost:5000")
FASTAPI_SERVICE_URL = os.getenv("FASTAPI_SERVICE_URL", "http://localhost:8080")

# Example Q&A pairs
EXAMPLE_QAS = [
    {
        "question": "What is your refund policy?",
        "answer": "We offer a 30-day money-back guarantee. Refunds are processed within 5-7 business days after we receive the returned item. To request a refund, please contact our customer support team with your order number."
    },
    {
        "question": "How long does shipping take?",
        "answer": "Standard shipping takes 5-10 business days. Express shipping is available for 2-3 business day delivery. International shipping may take 10-20 business days depending on the destination country."
    },
    {
        "question": "Do you offer free shipping?",
        "answer": "Yes, we offer free standard shipping on orders over $50. For orders under $50, standard shipping costs $5.99. Express and international shipping options are available at additional costs."
    },
    {
        "question": "What payment methods do you accept?",
        "answer": "We accept all major credit cards (Visa, Mastercard, American Express), PayPal, Apple Pay, Google Pay, and bank transfers. All payments are processed securely through encrypted channels."
    },
    {
        "question": "How can I track my order?",
        "answer": "Once your order ships, you'll receive a tracking number via email. You can use this tracking number on our website's 'Track Order' page or on the carrier's website. You can also log into your account to view order status."
    },
    {
        "question": "Can I cancel my order?",
        "answer": "Yes, you can cancel your order within 24 hours of placement if it hasn't shipped yet. After that, you'll need to wait for the order to arrive and then return it using our standard return process. Contact customer support for assistance."
    },
    {
        "question": "What is your return policy?",
        "answer": "Items can be returned within 30 days of purchase in their original condition with tags attached. Items must be unworn, unused, and in original packaging. Some items like electronics may have different return windows. Please check product pages for specific return policies."
    },
    {
        "question": "How do I contact customer support?",
        "answer": "You can reach our customer support team via email at support@company.com, phone at 1-800-COMPANY (available Monday-Friday 9am-6pm EST), or through the live chat on our website. We typically respond within 24 hours."
    },
    {
        "question": "Do you ship internationally?",
        "answer": "Yes, we ship to over 50 countries worldwide. International shipping rates and delivery times vary by destination. Please note that customers are responsible for any customs duties or import taxes. Check our shipping page for specific country rates."
    },
    {
        "question": "What is your warranty policy?",
        "answer": "Most products come with a 1-year manufacturer's warranty covering defects in materials and workmanship. Extended warranties are available for purchase on select items. Warranty claims should be submitted through our customer support portal with proof of purchase."
    },
    {
        "question": "How do I create an account?",
        "answer": "Click the 'Sign Up' button in the top right corner of our website. Enter your email address, create a password, and verify your email. You can also sign up using your Google or Facebook account for faster registration."
    },
    {
        "question": "What if I receive a damaged item?",
        "answer": "If you receive a damaged or defective item, please contact us immediately with photos of the damage. We'll send a replacement item at no cost to you, or process a full refund if you prefer. You may need to return the damaged item in some cases."
    },
    {
        "question": "Do you offer student discounts?",
        "answer": "Yes, we offer a 10% student discount for verified students. To qualify, sign up with your student email address or verify your student status through our partner verification service. The discount applies to most items, excluding sale items."
    },
    {
        "question": "How secure is my personal information?",
        "answer": "We take data security seriously. All personal and payment information is encrypted using industry-standard SSL encryption. We never share your personal information with third parties except as necessary to process your order. You can review our privacy policy for full details."
    },
    {
        "question": "Can I change my order after placing it?",
        "answer": "If your order hasn't shipped yet, you may be able to modify it (change size, color, quantity, or shipping address) by contacting customer support within 24 hours. Once an order ships, you'll need to return it and place a new order if you want different items."
    },
    {
        "question": "What are your business hours?",
        "answer": "Our customer support team is available Monday through Friday, 9:00 AM to 6:00 PM Eastern Standard Time. Our online store is open 24/7. Orders placed outside business hours will be processed the next business day."
    },
    {
        "question": "Do you have a loyalty program?",
        "answer": "Yes, we have a rewards program where you earn points for every purchase. Points can be redeemed for discounts on future orders. You'll automatically be enrolled when you create an account. Check your account dashboard to see your points balance and available rewards."
    },
    {
        "question": "What sizes are available?",
        "answer": "Size availability varies by product. Most clothing items are available in sizes XS through XXL. Some items may have extended sizing options. Check the product page for specific size charts and availability. If a size is out of stock, you can sign up for restock notifications."
    },
    {
        "question": "How do I update my account information?",
        "answer": "Log into your account and click on 'Account Settings' in the top menu. From there, you can update your email, password, shipping addresses, payment methods, and communication preferences. Changes are saved immediately."
    },
    {
        "question": "What is your price match policy?",
        "answer": "We offer price matching on identical items found at lower prices from authorized retailers within 30 days of purchase. Submit a price match request with proof of the lower price, and if approved, we'll refund the difference. Some exclusions apply, such as clearance items or flash sales."
    }
]

def add_qa_pair(qa_pair):
    """Add a Q&A pair to the database via FastAPI."""
    try:
        response = requests.post(
            f"{FASTAPI_SERVICE_URL}/qa",
            json=qa_pair,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Added Q&A pair ID {data['id']}: {qa_pair['question'][:50]}...")
            return data['id']
        else:
            print(f"✗ Failed to add Q&A pair: {response.status_code} - {response.text}")
            return None
    except requests.exceptions.ConnectionError:
        print(f"✗ Error: Could not connect to FastAPI service at {FASTAPI_SERVICE_URL}")
        print("  Make sure the FastAPI server is running.")
        return None
    except Exception as e:
        print(f"✗ Error adding Q&A pair: {str(e)}")
        return None

def main():
    """Main function to seed example data."""
    print("=" * 60)
    print("Seeding Example Q&A Pairs")
    print("=" * 60)
    print(f"FastAPI Service: {FASTAPI_SERVICE_URL}")
    print(f"Flask Service: {FLASK_SERVICE_URL}")
    print()
    
    # Check if services are running
    try:
        response = requests.get(f"{FASTAPI_SERVICE_URL}/health", timeout=5)
        if response.status_code != 200:
            print("✗ FastAPI service is not responding properly.")
            sys.exit(1)
    except requests.exceptions.ConnectionError:
        print("✗ Cannot connect to FastAPI service.")
        print(f"  Please make sure it's running at {FASTAPI_SERVICE_URL}")
        sys.exit(1)
    
    print(f"Adding {len(EXAMPLE_QAS)} example Q&A pairs...")
    print()
    
    added_count = 0
    failed_count = 0
    
    for i, qa_pair in enumerate(EXAMPLE_QAS, 1):
        print(f"[{i}/{len(EXAMPLE_QAS)}] ", end="")
        qa_id = add_qa_pair(qa_pair)
        
        if qa_id:
            added_count += 1
            # Small delay to avoid overwhelming the services
            time.sleep(0.5)
        else:
            failed_count += 1
    
    print()
    print("=" * 60)
    print(f"Seeding complete!")
    print(f"  ✓ Successfully added: {added_count}")
    if failed_count > 0:
        print(f"  ✗ Failed: {failed_count}")
    print()
    print("Note: Embeddings are generated automatically in the background.")
    print("      It may take a few moments for all embeddings to be ready.")
    print("=" * 60)

if __name__ == "__main__":
    main()

