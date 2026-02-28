"""One-time setup script to create InsForge database tables and storage bucket.

Usage:
    INSFORGE_BASE_URL=https://your-app.insforge.app \
    INSFORGE_API_KEY=your-admin-key \
    python setup_insforge.py
"""

import os
import httpx

BASE_URL = os.environ.get("INSFORGE_BASE_URL", "").rstrip("/")
API_KEY = os.environ.get("INSFORGE_API_KEY", "")

if not BASE_URL or not API_KEY:
    print("Error: Set INSFORGE_BASE_URL and INSFORGE_API_KEY environment variables")
    exit(1)

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}

TABLES = [
    {
        "tableName": "projects",
        "columns": [
            {"columnName": "name", "type": "string", "isNullable": False, "isUnique": False, "defaultValue": "'Untitled Project'"},
            {"columnName": "url", "type": "string", "isNullable": True, "isUnique": False},
            {"columnName": "status", "type": "string", "isNullable": False, "isUnique": False, "defaultValue": "'pending'"},
            {"columnName": "progress", "type": "integer", "isNullable": False, "isUnique": False, "defaultValue": "0"},
            {"columnName": "raw_video_url", "type": "string", "isNullable": True, "isUnique": False},
            {"columnName": "final_video_url", "type": "string", "isNullable": True, "isUnique": False},
        ],
        "rlsEnabled": False,
    },
    {
        "tableName": "assets",
        "columns": [
            {"columnName": "project_id", "type": "uuid", "isNullable": False, "isUnique": False},
            {"columnName": "type", "type": "string", "isNullable": False, "isUnique": False},
            {"columnName": "url", "type": "string", "isNullable": False, "isUnique": False},
            {"columnName": "metadata", "type": "json", "isNullable": True, "isUnique": False},
        ],
        "rlsEnabled": False,
    },
    {
        "tableName": "storyboards",
        "columns": [
            {"columnName": "project_id", "type": "uuid", "isNullable": False, "isUnique": False},
            {"columnName": "timeline_json", "type": "json", "isNullable": False, "isUnique": False},
        ],
        "rlsEnabled": False,
    },
]


def create_tables():
    client = httpx.Client(base_url=BASE_URL, headers=HEADERS, timeout=30.0)

    for table in TABLES:
        name = table["tableName"]
        print(f"Creating table '{name}'...", end=" ")
        try:
            resp = client.post("/api/database/tables", json=table)
            if resp.status_code in (200, 201):
                print("OK")
            elif resp.status_code == 409:
                print("already exists")
            else:
                print(f"HTTP {resp.status_code}: {resp.text}")
        except Exception as e:
            print(f"Error: {e}")

    client.close()


def create_bucket():
    client = httpx.Client(base_url=BASE_URL, headers=HEADERS, timeout=30.0)

    print("Creating storage bucket 'agent_forge'...", end=" ")
    try:
        resp = client.post(
            "/api/storage/buckets",
            json={"bucketName": "agent_forge", "isPublic": True},
        )
        if resp.status_code in (200, 201):
            print("OK")
        elif resp.status_code == 409:
            print("already exists")
        else:
            print(f"HTTP {resp.status_code}: {resp.text}")
    except Exception as e:
        print(f"Error: {e}")

    client.close()


if __name__ == "__main__":
    print(f"Setting up InsForge at {BASE_URL}\n")
    create_tables()
    print()
    create_bucket()
    print("\nDone! Your InsForge backend is ready.")
