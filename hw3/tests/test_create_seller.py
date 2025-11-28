import pytest
import allure
import requests
from helpers.utils import (
    create_seller_payload,
    generate_invalid_phone,
    generate_invalid_email,
    generate_invalid_inn,
    generate_invalid_bik
)


@allure.feature("Создание продавца")
class TestSellerCreation:
    """Тестирование создания продавцов."""

    @allure.story("Успешное создание продавца")
    def test_successful_creation(self, seller_client, generate_seller_data):
        """Успешное создание продавца."""
        with allure.step("Создаем продавца"):
            response = seller_client.create_seller(generate_seller_data)

            assert response.status_code == 200
            assert "seller_id" in response.json()

            seller_id = response.json()["seller_id"]

        with allure.step("Получаем информацию о созданном продавце"):
            seller_info = seller_client.get_seller(seller_id).json()

        with allure.step("Проверяем, что данные сохранились корректно"):
            assert seller_info["id"] == seller_id
            assert seller_info["company_name"] == generate_seller_data["company_name"]
            assert seller_info["phone"] == generate_seller_data["phone"]
            assert seller_info["email"] == generate_seller_data["email"]
            assert str(seller_info["account_number"]) == str(generate_seller_data["account_number"])
            assert seller_info["inn"] == generate_seller_data["inn"]
            assert seller_info["bik"] == generate_seller_data["bik"]
            assert seller_info["is_blocked"] is False

        with allure.step("Удаляем созданного продавца"):
            seller_client.delete_seller(seller_id)

    @allure.story("Попытка создания с дубликатом ИНН")
    def test_duplicate_inn_creation(self, seller_client, generate_seller_data):
        """Попытка создания с дубликатом ИНН."""
        with allure.step("Создаем первого продавца"):
            response = seller_client.create_seller(generate_seller_data)

            if response.status_code != 200 or "seller_id" not in response.json():
                pytest.skip(f"Не удалось создать первого продавца: {response.text}")

            seller_id = response.json()["seller_id"]

        with allure.step("Пытаемся создать второго продавца с тем же ИНН"):
            duplicate_data = generate_seller_data.copy()
            duplicate_data["company_name"] = "Другая компания"

            try:
                response = seller_client.create_seller(duplicate_data)
                assert response.status_code in [400, 409]
                assert "seller with same inn already exists" in response.json()["detail"].lower()
            except requests.exceptions.HTTPError as e:
                assert e.response.status_code in [400, 409]
                assert "seller with same inn already exists" in e.response.json()["detail"].lower()

        with allure.step("Удаляем первого продавца"):
            seller_client.delete_seller(seller_id)

    @allure.story("Создание без обязательного поле company_name")
    def test_missing_company_name(self, seller_client, generate_seller_data):
        """Создание без обязательного поля company_name."""
        with allure.step("Подготавливаем данные без company_name"):
            incomplete_data = generate_seller_data.copy()
            del incomplete_data["company_name"]

        with allure.step("Пытаемся создать продавца без company_name"):
            try:
                response = seller_client.create_seller(incomplete_data)
                assert response.status_code in [400, 422]
            except requests.exceptions.HTTPError as e:
                response = e.response
                assert response.status_code in [400, 422]

            detail = response.json().get("detail", "")
            if isinstance(detail, list):
                assert any(error.get("type") == "missing" for error in detail)
            else:
                assert any(keyword in detail.lower() for keyword in ["company", "missing", "required"])

    @allure.story("Невалидный email")
    def test_invalid_email_format(self, seller_client, generate_seller_data):
        """Невалидный email."""
        with allure.step("Подготавливаем данные с невалидным email"):
            invalid_email_data = generate_seller_data.copy()
            invalid_email_data["email"] = generate_invalid_email()

        with allure.step("Пытаемся создать продавца с невалидным email"):
            try:
                response = seller_client.create_seller(invalid_email_data)
                assert response.status_code == 400
            except requests.exceptions.HTTPError as e:
                response = e.response
                assert response.status_code == 400

            detail = response.json().get("detail", "").lower()
            assert any(keyword in detail for keyword in ["email", "invalid", "validation"])

    @allure.story("Пустое название компании")
    def test_empty_company_name(self, seller_client, generate_seller_data):
        """Пустое название компании."""
        with allure.step("Подготавливаем данные с пустым company_name"):
            empty_company_data = generate_seller_data.copy()
            empty_company_data["company_name"] = ""

        with allure.step("Пытаемся создать продавца с пустым company_name"):
            try:
                response = seller_client.create_seller(empty_company_data)
                assert response.status_code == 400
            except requests.exceptions.HTTPError as e:
                response = e.response
                assert response.status_code == 400

            detail = response.json().get("detail", "").lower()
            assert any(keyword in detail for keyword in ["company", "empty", "name"])

    @allure.story("Пустой email")
    def test_empty_email(self, seller_client, generate_seller_data):
        """Пустой email."""
        with allure.step("Подготавливаем данные с пустым email"):
            empty_email_data = generate_seller_data.copy()
            empty_email_data["email"] = ""

        with allure.step("Пытаемся создать продавца с пустым email"):
            try:
                response = seller_client.create_seller(empty_email_data)
                assert response.status_code == 400
            except requests.exceptions.HTTPError as e:
                response = e.response
                assert response.status_code == 400

            detail = response.json().get("detail", "").lower()
            assert any(keyword in detail for keyword in ["email", "empty", "invalid"])

    @allure.story("Спецсимволы в названии компании")
    def test_special_chars_in_company_name(self, seller_client):
        """Спецсимволы в названии компании."""
        with allure.step("Подготавливаем данные со спецсимволами в названии компании"):
            test_data = create_seller_payload(company_name="ООО «Рога & Копыта» ©")

        with allure.step("Пытаемся создать продавца со спецсимволами в названии"):
            try:
                response = seller_client.create_seller(test_data)
                assert response.status_code == 200
                assert "seller_id" in response.json()

                seller_id = response.json()["seller_id"]
                seller_client.delete_seller(seller_id)
            except requests.exceptions.HTTPError as e:
                response = e.response
                assert response.status_code == 400
                assert any(keyword in response.json().get("detail", "").lower()
                           for keyword in ["company", "name", "invalid"])

    @allure.story("Повторное создание после удаления")
    def test_recreate_after_deletion(self, seller_client, generate_seller_data):
        """Повторное создание после удаления."""
        with allure.step("Создаем первого продавца"):
            response = seller_client.create_seller(generate_seller_data)

            if response.status_code != 200 or "seller_id" not in response.json():
                pytest.skip(f"Не удалось создать первого продавца: {response.text}")

            seller_id = response.json()["seller_id"]

        with allure.step("Удаляем первого продавца"):
            seller_client.delete_seller(seller_id)

        with allure.step("Создаем продавца с теми же данными повторно"):
            response = seller_client.create_seller(generate_seller_data)

            assert response.status_code == 200
            assert "seller_id" in response.json()

        with allure.step("Удаляем второго продавца"):
            seller_client.delete_seller(response.json()["seller_id"])

    @allure.story("Отрицательное значение номера счета")
    def test_negative_account_number_value(self, seller_client, generate_seller_data):
        """Отрицательное значение номера счета."""
        with allure.step("Подготавливаем данные с отрицательным номером счета"):
            negative_data = generate_seller_data.copy()
            negative_data["account_number"] = -4070281000000000000

        with allure.step("Пытаемся создать продавца с отрицательным номером счета"):
            try:
                response = seller_client.create_seller(negative_data)
                assert response.status_code == 400
            except requests.exceptions.HTTPError as e:
                response = e.response
                assert response.status_code == 400

            detail = response.json().get("detail", "").lower()
            assert any(keyword in detail for keyword in ["account", "number", "invalid", "negative"])

    @allure.story("Неправильный формат телефона")
    @pytest.mark.parametrize("invalid_phone", generate_invalid_phone(return_all=True))
    def test_invalid_phone_format(self, seller_client, generate_seller_data, invalid_phone):
        """Неправильный формат телефона."""
        with allure.step("Подготавливаем данные с невалидным телефоном"):
            invalid_phone_data = generate_seller_data.copy()
            invalid_phone_data["phone"] = invalid_phone

        with allure.step("Пытаемся создать продавца с невалидным телефоном"):
            try:
                response = seller_client.create_seller(invalid_phone_data)
                assert response.status_code == 400
            except requests.exceptions.HTTPError as e:
                response = e.response
                assert response.status_code == 400

            detail = response.json().get("detail", "").lower()
            assert any(keyword in detail for keyword in ["phone", "invalid", "format"])

    @allure.story("Неправильная длина номера счета")
    @pytest.mark.parametrize("invalid_account", [1234567890123456789, 123456789012345678901])
    def test_invalid_account_length(self, seller_client, generate_seller_data, invalid_account):
        """Неправильная длина номера счета."""
        with allure.step("Подготавливаем данные с невалидной длиной номера счета"):
            invalid_account_data = generate_seller_data.copy()
            invalid_account_data["account_number"] = invalid_account

        with allure.step("Пытаемся создать продавца с невалидной длиной номера счета"):
            try:
                response = seller_client.create_seller(invalid_account_data)
                assert response.status_code == 400
            except requests.exceptions.HTTPError as e:
                response = e.response
                assert response.status_code == 400

            detail = response.json().get("detail", "").lower()
            assert any(keyword in detail for keyword in ["account", "number", "invalid", "length"])

    @allure.story("Отсутствие обязательных полей")
    @pytest.mark.parametrize("missing_field", [
        "company_name", "phone", "email", "account_number", "inn", "bik"
    ])
    def test_missing_required_fields(self, seller_client, generate_seller_data, missing_field):
        """Отсутствие обязательных полей."""
        with allure.step(f"Подготавливаем данные без поля {missing_field}"):
            incomplete_data = generate_seller_data.copy()
            del incomplete_data[missing_field]

        with allure.step(f"Пытаемся создать продавца без поля {missing_field}"):
            try:
                response = seller_client.create_seller(incomplete_data)
                assert response.status_code in [400, 422]
            except requests.exceptions.HTTPError as e:
                response = e.response
                assert response.status_code in [400, 422]

            detail = response.json().get("detail", "")
            if isinstance(detail, list):
                assert any(error.get("type") == "missing" for error in detail)
            else:
                assert any(keyword in detail.lower() for keyword in [missing_field, "missing", "required"])

    @allure.story("Нулевой номер счета")
    def test_zero_account_number(self, seller_client, generate_seller_data):
        """Нулевой номер счета."""
        with allure.step("Подготавливаем данные с нулевым номером счета"):
            zero_account_data = generate_seller_data.copy()
            zero_account_data["account_number"] = "00000000000000000000"

        with allure.step("Пытаемся создать продавца с нулевым номером счета"):
            try:
                response = seller_client.create_seller(zero_account_data)
                assert response.status_code in [200, 422]
            except requests.exceptions.HTTPError as e:
                response = e.response
                assert response.status_code in [200, 422]

            if response.status_code == 422:
                detail = response.json().get("detail", [])
                assert any("invalid" in error.get("msg", "").lower() or
                           "zero" in error.get("msg", "").lower()
                           for error in detail)

    @allure.story("Невалидный ИНН (разные варианты)")
    def test_invalid_inn_various(self, seller_client, generate_seller_data):
        """Тестирование с различными невалидными ИНН."""
        with allure.step("Подготавливаем данные с невалидным ИНН"):
            invalid_inn_data = generate_seller_data.copy()
            invalid_inn_data["inn"] = generate_invalid_inn()

        with allure.step("Пытаемся создать продавца с невалидным ИНН"):
            try:
                response = seller_client.create_seller(invalid_inn_data)
                assert response.status_code == 400
            except requests.exceptions.HTTPError as e:
                response = e.response
                assert response.status_code == 400

            detail = response.json().get("detail", "").lower()
            assert any(keyword in detail for keyword in ["inn", "invalid"])

    @allure.story("Невалидный БИК (разные варианты)")
    def test_invalid_bik_various(self, seller_client, generate_seller_data):
        """Тестирование с различными невалидными БИК."""
        with allure.step("Подготавливаем данные с невалидным БИК"):
            invalid_bik_data = generate_seller_data.copy()
            invalid_bik_data["bik"] = generate_invalid_bik()

        with allure.step("Пытаемся создать продавца с невалидным БИК"):
            try:
                response = seller_client.create_seller(invalid_bik_data)
                assert response.status_code == 400
            except requests.exceptions.HTTPError as e:
                response = e.response
                assert response.status_code == 400

            detail = response.json().get("detail", "").lower()
            assert any(keyword in detail for keyword in ["bik", "invalid"])
