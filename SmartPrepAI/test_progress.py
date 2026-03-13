#!/usr/bin/env python3
"""Smoke tests for the new progress tracking endpoints."""

import sqlite3
from app import app


def reset_test_user(username="progress_user"):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    # ensure user exists and remove previous user data
    cursor.execute("DELETE FROM topic_progress WHERE user_id IN (SELECT id FROM users WHERE username=?)", (username,))
    cursor.execute("DELETE FROM notes_history WHERE user_id IN (SELECT id FROM users WHERE username=?)", (username,))
    cursor.execute("DELETE FROM users WHERE username=?", (username,))
    from werkzeug.security import generate_password_hash
    cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, generate_password_hash("nopass")))
    conn.commit()
    user_id = cursor.execute("SELECT id FROM users WHERE username=?", (username,)).fetchone()[0]
    conn.close()
    return user_id


def run():
    print("=== Progress endpoint smoke test ===")
    username = "progress_user"
    user_id = reset_test_user(username)

    client = app.test_client()
    # login by manually setting session; easier to use login route
    resp = client.post("/login", data={"username": username, "password": "nopass"}, follow_redirects=True)
    assert resp.status_code == 200, "login failed"
    assert b"Dashboard" in resp.data or b"Welcome" in resp.data

    # initial progress should be empty
    resp = client.get("/api/progress")
    print("/api/progress status", resp.status_code, "body", resp.data)
    assert resp.status_code == 200
    import json as _json
    try:
        data = resp.get_json()
    except Exception:
        data = None
    if data is None:
        data = _json.loads(resp.data.decode())
    print("Initial progress data", data)
    assert data is not None, "progress endpoint returned invalid json"
    assert data.get("total_notes", 0) == 0
    assert isinstance(data.get("progress", []), list)

    # mark a topic complete via the new endpoint
    resp = client.post("/mark-topic", data={"topic": "TestTopic"}, follow_redirects=True)
    assert resp.status_code == 200
    print("Marked topic status response length", len(resp.data))

    # verify progress now shows the topic with 100%
    resp = client.get("/api/progress")
    print("/api/progress after marking status", resp.status_code, resp.data)
    try:
        data = resp.get_json()
    except Exception:
        data = None
    if data is None:
        import json as _json
        data = _json.loads(resp.data.decode())
    print("Post-update progress data", data)
    assert data is not None, "no data returned after update"
    assert any(item["topic"] == "TestTopic" and item["percent"] == 100 for item in data["progress"]), "Topic not recorded"

    print("Progress smoke test completed successfully")


if __name__ == "__main__":
    run()
