import pytest
import allure


@allure.feature("Комбинированные сценарии")
class TestCombinedScenarios:
    """Тестирование комбинированных сценариев."""

    @allure.story("Получение заблокированного продавца")
    def test_get_blocked_seller(self, seller_client, test_seller):
        """Получение заблокированного продавца."""
        with allure.step("Блокируем продавца"):
            response = seller_client.block_seller(test_seller, True)
            if response.status_code not in [200, 204]:
                pytest.skip(f"Не удалось заблокировать продавца: {response.text}")

        with allure.step("Проверяем, что продавец заблокирован"):
            seller_info = seller_client.get_seller(test_seller).json()
            assert seller_info["is_blocked"] is True
