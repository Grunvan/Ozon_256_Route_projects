import pytest
import allure
import requests


@allure.feature("Удаление продавца")
class TestSellerDeletion:
    """Тестирование удаления продавцов."""

    @allure.story("Удаление продавца")
    def test_delete_seller(self, seller_client, generate_seller_data):
        """Удаление продавца."""
        with allure.step("Создаем продавца для удаления"):
            response = seller_client.create_seller(generate_seller_data)
            if response.status_code != 200 or "seller_id" not in response.json():
                pytest.skip(f"Не удалось создать продавца для теста удаления: {response.text}")

            seller_id = response.json()["seller_id"]

        with allure.step("Удаляем продавца"):
            response = seller_client.delete_seller(seller_id)
            assert response.status_code in [200, 204]

        with allure.step("Проверяем, что продавец удален"):
            try:
                response = seller_client.get_seller(seller_id)
                assert response.status_code == 404
            except requests.exceptions.HTTPError as e:
                response = e.response
                assert response.status_code == 404

            assert "not found" in response.json()["detail"].lower()

    @allure.story("Удаление несуществующего продавца")
    def test_delete_nonexistent_seller(self, seller_client):
        """Удаление несуществующего продавца."""
        with allure.step("Пытаемся удалить несуществующего продавца"):
            try:
                response = seller_client.delete_seller(999999)
                assert response.status_code == 404
            except requests.exceptions.HTTPError as e:
                response = e.response
                assert response.status_code == 404

            assert "not found" in response.json()["detail"].lower()
