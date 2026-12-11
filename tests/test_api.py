
def test_home_endpoint(client):
    response = client.get("/")
    assert response.status_code == 200


def test_account_without_token(client):
    response = client.get("/auth/me")
    assert response.status_code in (401, 403)


def test_successful_login(client):
    response = client.post(
        "/auth/login",
        json={
            "employee_id": 103,
            "password": "TestPassword123"
        }
    )
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_authenticated_account(client):
    login_response = client.post(
        "/auth/login",
        json={
            "employee_id": 103,
            "password": "TestPassword123"
        }
    )
    token = login_response.json()["access_token"]

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200


def test_employee_cannot_access_employee_list(client):
    login_response = client.post(
        "/auth/login",
        json={
            "employee_id": 103,
            "password": "TestPassword123"
        }
    )
    token = login_response.json()["access_token"]

    response = client.get(
        "/employees/",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403


def test_hr_can_access_employee_list(hr_client):
    login_response = hr_client.post(
        "/auth/login",
        json={
            "employee_id": 6,
            "password": "TestHRPassword123"
        }
    )
    token = login_response.json()["access_token"]

    response = hr_client.get(
        "/employees/",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200


def test_employee_cannot_view_team_leaves(client):
    login_response = client.post(
        "/auth/login",
        json={
            "employee_id": 103,
            "password": "TestPassword123"
        }
    )
    token = login_response.json()["access_token"]

    response = client.get(
        "/leaves/team",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403


def test_employee_cannot_review_leave(client):
    login_response = client.post(
        "/auth/login",
        json={
            "employee_id": 103,
            "password": "TestPassword123"
        }
    )
    token = login_response.json()["access_token"]

    response = client.put(
        "/leaves/1/review",
        headers={"Authorization": f"Bearer {token}"},
        json={"status": "Approved"}
    )

    assert response.status_code == 403


def test_employee_cannot_view_all_leave_requests(client):
    login_response = client.post(
        "/auth/login",
        json={
            "employee_id": 103,
            "password": "TestPassword123"
        }
    )
    token = login_response.json()["access_token"]

    response = client.get(
        "/leaves/hr/all",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403


def test_employee_cannot_view_all_leave_balances(client):
    login_response = client.post(
        "/auth/login",
        json={
            "employee_id": 103,
            "password": "TestPassword123"
        }
    )
    token = login_response.json()["access_token"]

    response = client.get(
        "/leaves/hr/balances",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403


def test_hr_can_view_all_leave_requests(hr_client):
    login_response = hr_client.post(
        "/auth/login",
        json={
            "employee_id": 6,
            "password": "TestHRPassword123"
        }
    )
    token = login_response.json()["access_token"]

    response = hr_client.get(
        "/leaves/hr/all",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200


def test_hr_can_view_all_leave_balances(hr_client):
    login_response = hr_client.post(
        "/auth/login",
        json={
            "employee_id": 6,
            "password": "TestHRPassword123"
        }
    )
    token = login_response.json()["access_token"]

    response = hr_client.get(
        "/leaves/hr/balances",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200


def test_hr_cannot_view_team_leaves(hr_client):
    login_response = hr_client.post(
        "/auth/login",
        json={
            "employee_id": 6,
            "password": "TestHRPassword123"
        }
    )
    token = login_response.json()["access_token"]

    response = hr_client.get(
        "/leaves/team",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403


def test_manager_can_view_team_leaves(manager_client):
    login_response = manager_client.post(
        "/auth/login",
        json={
            "employee_id": 1,
            "password": "TestManagerPassword123"
        }
    )
    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    response = manager_client.get(
        "/leaves/team",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200


def test_manager_cannot_view_all_leave_requests(manager_client):
    login_response = manager_client.post(
        "/auth/login",
        json={
            "employee_id": 1,
            "password": "TestManagerPassword123"
        }
    )
    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    response = manager_client.get(
        "/leaves/hr/all",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403


def test_manager_cannot_access_employee_list(manager_client):
    login_response = manager_client.post(
        "/auth/login",
        json={
            "employee_id": 1,
            "password": "TestManagerPassword123"
        }
    )
    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    response = manager_client.get(
        "/employees/",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403
