"""API tests for User, Role, and Permission endpoints."""
import pytest


@pytest.mark.django_db
class TestUsersRolesAPI:
    def test_super_admin_lists_users_roles_and_permissions(self, auth_client_factory, super_admin_user):
        client = auth_client_factory(super_admin_user)
        assert client.get("/api/v1/auth/users/").status_code == 200
        assert client.get("/api/v1/auth/roles/").status_code == 200
        assert client.get("/api/v1/auth/permissions/").status_code == 200
