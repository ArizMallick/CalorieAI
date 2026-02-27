def register_user(client, email="user@example.com", password="StrongPass123"):
    return client.post(
        "/register",
        json={
            "email": email,
            "full_name": "Test User",
            "password": password,
        },
    )


def login_user(client, email="user@example.com", password="StrongPass123"):
    return client.post(
        "/login",
        json={
            "email": email,
            "password": password,
        },
    )


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


def test_register_and_login_success(client):
    register_response = register_user(client)
    assert register_response.status_code == 200
    assert register_response.json()["email"] == "user@example.com"

    login_response = login_user(client)
    assert login_response.status_code == 200
    payload = login_response.json()
    assert payload["token_type"] == "bearer"
    assert payload["access_token"]
    assert payload["user_id"]


def test_register_duplicate_email_returns_structured_error(client):
    register_user(client)
    duplicate_response = register_user(client)
    assert duplicate_response.status_code == 400
    assert duplicate_response.json()["detail"]["code"] == "EMAIL_EXISTS"


def test_login_invalid_credentials(client):
    register_user(client)
    response = login_user(client, password="wrong-pass")
    assert response.status_code == 401
    assert response.json()["detail"]["code"] == "INVALID_CREDENTIALS"


def test_protected_route_requires_token(client):
    response = client.get("/summary/me")
    assert response.status_code == 401


def test_me_route_with_token(client):
    register_user(client)
    token = login_user(client).json()["access_token"]
    response = client.get("/me", headers=auth_header(token))
    assert response.status_code == 200
    assert response.json()["email"] == "user@example.com"


def test_upload_rejects_invalid_file_type(client):
    register_user(client)
    token = login_user(client).json()["access_token"]

    response = client.post(
        "/estimate-and-log",
        headers=auth_header(token),
        files={"file": ("bad.txt", b"not-an-image", "text/plain")},
    )
    assert response.status_code == 415
    assert response.json()["detail"]["code"] == "INVALID_FILE_TYPE"


def test_upload_rejects_oversized_file(client):
    register_user(client)
    token = login_user(client).json()["access_token"]

    large_payload = b"x" * ((5 * 1024 * 1024) + 1)
    response = client.post(
        "/estimate-and-log",
        headers=auth_header(token),
        files={"file": ("big.jpg", large_payload, "image/jpeg")},
    )
    assert response.status_code == 413
    assert response.json()["detail"]["code"] == "FILE_TOO_LARGE"


def test_upload_and_summary_success(client):
    register_user(client)
    token = login_user(client).json()["access_token"]

    upload_response = client.post(
        "/estimate-and-log",
        headers=auth_header(token),
        files={"file": ("ok.jpg", b"fake-jpeg-bytes", "image/jpeg")},
    )
    assert upload_response.status_code == 200
    assert upload_response.json()["food_name"] == "Test Food"
    assert upload_response.json()["ai_confidence"] == 0.91

    summary_response = client.get("/summary/me", headers=auth_header(token))
    assert summary_response.status_code == 200
    summary = summary_response.json()
    assert summary["meal_count"] == 1
    assert summary["total_calories"] == 123


def test_health_db(client):
    response = client.get("/health/db")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
