import allure
import requests


@allure.feature("Получение информации о продавце")
class TestSellerRetrieval:
    """Тестирование получения информации о продавцах."""

    @allure.story("Получение существующего продавца")
    def test_get_existing_seller(self, seller_client, test_seller):
        """Получение существующего продавца."""
        with allure.step("Получаем информацию о продавце"):
            response = seller_client.get_seller(test_seller)
            seller_info = response.json()

        with allure.step("Проверяем данные продавца"):
            assert response.status_code == 200
            assert seller_info["id"] == test_seller
            assert seller_info["is_blocked"] is False

    @allure.story("Получение несуществующего продавца")
    def test_get_nonexistent_seller(self, seller_client):
        """Получение несуществующего продавца."""
        with allure.step("Пытаемся получить несуществующего продавца"):
            try:
                response = seller_client.get_seller(999999)
                assert response.status_code == 404
            except requests.exceptions.HTTPError as e:
                response = e.response
                assert response.status_code == 404

            assert "not found" in response.json()["detail"].lower()

    @allure.story("Запрос без параметра seller_id")
    def test_get_seller_missing_param(self, seller_client):
        """Запрос без параметра seller_id."""
        with allure.step("Делаем запрос без параметра seller_id"):
            try:
                response = seller_client.session.get(f"{seller_client.base_url}/get_seller")
                assert response.status_code in [400, 422]
            except requests.exceptions.HTTPError as e:
                response = e.response
                assert response.status_code in [400, 422]

            detail = response.json().get("detail", "")
            if isinstance(detail, list):
                assert any("missing" in error.get("msg", "").lower() or
                           "required" in error.get("msg", "").lower()
                           for error in detail)
            else:
                assert any(keyword in detail.lower() for keyword in ["seller_id", "missing", "required"])
