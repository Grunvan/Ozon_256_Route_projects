import pytest
import allure
import requests


@allure.feature("Блокировка продавца")
class TestSellerBlocking:
    """Тестирование блокировки продавцов."""

    @allure.story("Блокировка продавца")
    def test_block_seller(self, seller_client, test_seller):
        """Блокировка продавца."""
        response = seller_client.get_seller(test_seller)
        if response.status_code != 200:
            pytest.skip(f"Продавец {test_seller} не создан")

        response = seller_client.block_seller(test_seller, True)
        assert response.status_code in [200, 204]

        seller_info = seller_client.get_seller(test_seller).json()
        assert seller_info["is_blocked"] is True

    @allure.story("Блокировка несуществующего продавца")
    def test_block_nonexistent_seller(self, seller_client):
        """Блокировка несуществующего продавца."""
        try:
            response = seller_client.block_seller(999999, True)
            assert response.status_code == 404
        except requests.exceptions.HTTPError as e:
            response = e.response
            assert response.status_code == 404

        assert "not found" in response.json()["detail"].lower()

    @allure.story("Разблокировка продавца")
    def test_unblock_seller(self, seller_client, test_seller):
        """Разблокировка продавца."""
        seller_client.block_seller(test_seller, True)

        response = seller_client.block_seller(test_seller, False)
        assert response.status_code in [200, 204]

        seller_info = seller_client.get_seller(test_seller).json()
        assert seller_info["is_blocked"] is False

    @allure.story("Запрос блокировки без поля is_blocked")
    def test_block_missing_is_blocked(self, seller_client, test_seller):
        """Запрос блокировки без поле is_blocked."""
        invalid_data = {"seller_id": test_seller}

        try:
            response = seller_client.session.patch(
                f"{seller_client.base_url}/block_seller",
                json=invalid_data
            )
            response.raise_for_status()
        except requests.exceptions.HTTPError as e:
            response = e.response
            assert response.status_code in [400, 422]
            detail = response.json().get("detail", [])
            assert len(detail) > 0

            if isinstance(detail, list):
                error_messages = [error.get("msg", "").lower() for error in detail]
            else:
                error_messages = [detail.lower()]

            keywords = ["missing", "required", "field", "is_blocked"]
            assert any(keyword in msg for msg in error_messages for keyword in keywords)

    @allure.story("Невалидное значение is_blocked")
    def test_block_invalid_is_blocked(self, seller_client, test_seller):
        """Невалидное значение is_blocked."""
        invalid_data = {"seller_id": test_seller, "is_blocked": "invalid_value"}

        try:
            response = seller_client.session.patch(
                f"{seller_client.base_url}/block_seller",
                json=invalid_data
            )
            response.raise_for_status()
        except requests.exceptions.HTTPError as e:
            response = e.response
            assert response.status_code in [400, 422]
            detail = response.json().get("detail", [])
            assert len(detail) > 0

            if isinstance(detail, list):
                error_messages = [error.get("msg", "").lower() for error in detail]
            else:
                error_messages = [detail.lower()]

            keywords = ["invalid", "value", "type", "boolean", "interpret"]
            assert any(keyword in msg for msg in error_messages for keyword in keywords)

    @allure.story("Нечисловой seller_id")
    def test_block_non_integer_id(self, seller_client):
        """Нечисловой seller_id."""
        invalid_data = {"seller_id": "not_a_number", "is_blocked": True}

        try:
            response = seller_client.session.patch(
                f"{seller_client.base_url}/block_seller",
                json=invalid_data
            )
            response.raise_for_status()
        except requests.exceptions.HTTPError as e:
            response = e.response
            assert response.status_code in [400, 422]
            detail = response.json().get("detail", [])
            is_list = isinstance(detail, list)
            if is_list:
                assert any("type" in error.get("msg", "").lower() or
                           "integer" in error.get("msg", "").lower()
                           for error in detail)
            else:
                assert any(keyword in detail.lower() for keyword in ["type", "integer"])

    @allure.story("Двойная блокировка/разблокировка")
    def test_double_block_unblock(self, seller_client, test_seller):
        """Двойная блокировка/разблокировка."""
        response1 = seller_client.block_seller(test_seller, True)
        response2 = seller_client.block_seller(test_seller, True)
        assert response1.status_code in [200, 204]
        assert response2.status_code in [200, 204]

        response3 = seller_client.block_seller(test_seller, False)
        response4 = seller_client.block_seller(test_seller, False)
        assert response3.status_code in [200, 204]
        assert response4.status_code in [200, 204]

    @allure.story("Неправильные типы для is_blocked")
    @pytest.mark.parametrize("invalid_value", [10, "abc", 1.1])
    def test_invalid_is_blocked_types(self, seller_client, test_seller, invalid_value):
        """Неправильные типы для is_blocked."""
        invalid_data = {"seller_id": test_seller, "is_blocked": invalid_value}

        try:
            response = seller_client.session.patch(
                f"{seller_client.base_url}/block_seller",
                json=invalid_data
            )
            response.raise_for_status()
        except requests.exceptions.HTTPError as e:
            response = e.response
            assert response.status_code in [400, 422]
            detail = response.json().get("detail", [])
            is_list = isinstance(detail, list)
            if is_list:
                assert any("type" in error.get("msg", "").lower() or
                           "boolean" in error.get("msg", "").lower()
                           for error in detail)
            else:
                assert any(keyword in detail.lower() for keyword in ["type", "boolean"])

    @allure.story("Неправильные типы для seller_id")
    @pytest.mark.parametrize("invalid_id", [18.1, "abc"])
    def test_invalid_seller_id_types(self, seller_client, invalid_id):
        """Неправильные типы для seller_id."""
        invalid_data = {"seller_id": invalid_id, "is_blocked": True}

        try:
            response = seller_client.session.patch(
                f"{seller_client.base_url}/block_seller",
                json=invalid_data
            )
            response.raise_for_status()
        except requests.exceptions.HTTPError as e:
            response = e.response
            assert response.status_code in [400, 422]
            detail = response.json().get("detail", [])
            is_list = isinstance(detail, list)
            if is_list:
                assert any("type" in error.get("msg", "").lower() or
                           "integer" in error.get("msg", "").lower()
                           for error in detail)
            else:
                assert any(keyword in detail.lower() for keyword in ["type", "integer"])
