#!/usr/bin/env python3
"""
Script to generate embeddings for all Q&A pairs from the database.
This script connects directly to the database and Flask service.
"""

import asyncpg
import os
import asyncio
import sys
try:
    import httpx
    USE_HTTPX = True
except ImportError:
    import requests
    USE_HTTPX = False

# Configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/company_discovery")
FLASK_SERVICE_URL = os.getenv("FLASK_SERVICE_URL", "http://localhost:5000")

# Fix database URL for asyncpg
if DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgres://")

async def get_qa_pairs():
    """Get all Q&A pairs from the database."""
    conn = await asyncpg.connect(DATABASE_URL)
    try:
        rows = await conn.fetch("SELECT id, question FROM qa_pairs ORDER BY id")
        return [{"id": row["id"], "question": row["question"]} for row in rows]
    finally:
        await conn.close()

async def generate_embedding(qa_id, question):
    """Generate embedding for a Q&A pair via Flask service."""
    try:
        if USE_HTTPX:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{FLASK_SERVICE_URL}/generate-embedding",
                    json={"id": qa_id, "question": question}
                )
                if response.status_code == 200:
                    return True, None
                else:
                    return False, f"{response.status_code} - {response.text}"
        else:
            response = requests.post(
                f"{FLASK_SERVICE_URL}/generate-embedding",
                json={"id": qa_id, "question": question},
                timeout=60
            )
            if response.status_code == 200:
                return True, None
            else:
                return False, f"{response.status_code} - {response.text}"
    except Exception as e:
        return False, str(e)

async def main():
    """Main function."""
    print("=" * 60)
    print("Generating Embeddings for All Q&A Pairs")
    print("=" * 60)
    print(f"Database: {DATABASE_URL.split('@')[-1]}")
    print(f"Flask Service: {FLASK_SERVICE_URL}")
    print()
    
    # Check Flask service
    try:
        if USE_HTTPX:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{FLASK_SERVICE_URL}/health")
                if response.status_code not in [200, 403]:
                    print(f"✗ Flask service is not responding (status: {response.status_code})")
                    sys.exit(1)
                print("✓ Flask service is accessible")
        else:
            response = requests.get(f"{FLASK_SERVICE_URL}/health", timeout=5)
            if response.status_code not in [200, 403]:
                print(f"✗ Flask service is not responding (status: {response.status_code})")
                sys.exit(1)
            print("✓ Flask service is accessible")
    except Exception as e:
        print(f"✗ Cannot connect to Flask service: {e}")
        sys.exit(1)
    
    # Get Q&A pairs
    print("Fetching Q&A pairs from database...")
    qa_pairs = await get_qa_pairs()
    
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
        success, error = await generate_embedding(qa["id"], qa["question"])
        if success:
            print("✓")
            success_count += 1
        else:
            print(f"✗ ({error})")
            failed_count += 1
        # Small delay to avoid overwhelming the service
        await asyncio.sleep(0.2)
    
    print()
    print("=" * 60)
    print(f"Embedding generation complete!")
    print(f"  ✓ Successfully generated: {success_count}")
    if failed_count > 0:
        print(f"  ✗ Failed: {failed_count}")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())

