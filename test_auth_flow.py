import database
import pandas as pd

def test():
    print("Initializing Database...")
    database.init_db()

    print("\n1. Testing Registration...")
    ok, msg = database.register_user("alice", "SecurePass123!")
    print(f"Alice registration: {ok}, {msg}")
    
    # Try duplicate registration
    ok, msg = database.register_user("alice", "AnotherPass")
    print(f"Duplicate alice registration: {ok}, {msg}")
    assert not ok, "Duplicate registration should fail"

    # Register bob
    ok, msg = database.register_user("bob", "BobPassword456!")
    print(f"Bob registration: {ok}, {msg}")

    print("\n2. Testing Authentication...")
    user_alice, msg = database.authenticate_user("alice", "SecurePass123!")
    print(f"Alice login: {user_alice['username']}, msg={msg}")
    assert user_alice is not None

    user_fail, msg = database.authenticate_user("alice", "WrongPass")
    print(f"Wrong pass login: user={user_fail}, msg={msg}")
    assert user_fail is None

    print("\n3. Testing Saving Extractions...")
    sample_records = [
        {"Page": 1, "Certificate Number": "IN-UP54376915230361Y", "Confidence": 98.0, "Method": "label-near-value", "Status": "FOUND"},
        {"Page": 2, "Certificate Number": "", "Confidence": 0.0, "Method": "not-found", "Status": "NOT FOUND"},
        {"Page": 3, "Certificate Number": "IN-UP99988877711122Z", "Confidence": 94.0, "Method": "focused-pattern", "Status": "FOUND"}
    ]
    job_id = database.save_extraction_job(
        user_id=user_alice["id"],
        filename="batch_sample_01.pdf",
        total_pages=3,
        records=sample_records
    )
    print(f"Saved job #{job_id} for Alice")

    print("\n4. Testing Extraction History Querying...")
    alice_history = database.get_user_history(user_alice["id"])
    print(f"Alice history count: {len(alice_history)}, record: {alice_history[0]}")
    assert len(alice_history) >= 1

    user_bob, _ = database.authenticate_user("bob", "BobPassword456!")
    bob_history = database.get_user_history(user_bob["id"])
    print(f"Bob history count: {len(bob_history)} (Data isolation check)")
    assert len(bob_history) == 0, "Bob should not see Alice's history"

    print("\n5. Testing Detailed Job Extraction...")
    details = database.get_job_details(job_id, user_alice["id"])
    print(f"Job details count: {len(details)}")
    assert len(details) == 3
    print("First item:", details[0])

    print("\n All database & authentication tests passed successfully!")

if __name__ == "__main__":
    test()
