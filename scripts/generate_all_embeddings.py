#!/usr/bin/env python3
"""
Script to generate embeddings for all Q&A pairs that don't have embeddings yet.
This is useful after seeding data or if embeddings failed to generate initially.
"""

import os
import sys
import requests
import time
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # Environment variables may be set directly

# Configuration
FASTAPI_SERVICE_URL = os.getenv("FASTAPI_SERVICE_URL", "http://localhost:8080")
FLASK_SERVICE_URL = os.getenv("FLASK_SERVICE_URL", "http://localhost:5000")

def get_all_qa_pairs():
    """Get all Q&A pairs from the API."""
    try:
        # Use the API endpoint for JSON responses
        response = requests.get(
            f"{FASTAPI_SERVICE_URL}/qa/api/list",
            params={"limit": 1000},  # Get all
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            return data.get("qa_pairs", [])
        else:
            print(f"Failed to get Q&A pairs: {response.status_code} - {response.text}")
            return []
    except Exception as e:
        print(f"Error getting Q&A pairs: {str(e)}")
        return []

def generate_embedding(qa_id, question):
    """Generate embedding for a Q&A pair."""
    try:
        response = requests.post(
            f"{FLASK_SERVICE_URL}/generate-embedding",
            json={"id": qa_id, "question": question},
            timeout=60
        )
        if response.status_code == 200:
            return True
        else:
            print(f"  ✗ Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"  ✗ Error: {str(e)}")
        return False

def main():
    """Main function to generate embeddings for all Q&A pairs."""
    print("=" * 60)
    print("Generating Embeddings for All Q&A Pairs")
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
    
    try:
        response = requests.get(f"{FLASK_SERVICE_URL}/health", timeout=5)
        if response.status_code not in [200, 403]:  # 403 might be from CORS but service is up
            print(f"✗ Flask service is not responding properly (status: {response.status_code}).")
            print(f"  Response: {response.text}")
            sys.exit(1)
        else:
            print(f"✓ Flask service is accessible (status: {response.status_code})")
    except requests.exceptions.ConnectionError:
        print("✗ Cannot connect to Flask service.")
        print(f"  Please make sure it's running at {FLASK_SERVICE_URL}")
        sys.exit(1)
    
    print("Fetching all Q&A pairs...")
    qa_pairs = get_all_qa_pairs()
    
    if not qa_pairs:
        print("No Q&A pairs found.")
        sys.exit(0)
    
    print(f"Found {len(qa_pairs)} Q&A pairs.")
    print()
    print("Generating embeddings...")
    print()
    
    success_count = 0
    failed_count = 0
    
    for i, qa in enumerate(qa_pairs, 1):
        print(f"[{i}/{len(qa_pairs)}] ID {qa['id']}: {qa['question'][:50]}...", end=" ")
        if generate_embedding(qa['id'], qa['question']):
            print("✓")
            success_count += 1
            # Small delay to avoid overwhelming the services
            time.sleep(0.3)
        else:
            failed_count += 1
    
    print()
    print("=" * 60)
    print(f"Embedding generation complete!")
    print(f"  ✓ Successfully generated: {success_count}")
    if failed_count > 0:
        print(f"  ✗ Failed: {failed_count}")
    print("=" * 60)

if __name__ == "__main__":
    main()

