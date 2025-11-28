import os
import random
import pytest
import requests


SERVICE_HOST = os.environ.get('SERVICE_HOST', '193.108.113.4:84')
SELLER_SERVICE_HOST = f"http://{SERVICE_HOST}"

# Версии с исправленными багами
BUG_FIX_VERSIONS = [
    "5b1bde6b-d9a2-4e74-80e4-bce55e92437b",  # Баг 1: get_seller seller_id
    "e6d2faa0-fb99-432d-8b88-8a8c4032ec5f",  # Баг 2: create_seller company_name
    "ae680347-e61f-4e35-a016-e7894f3152e5",  # Баг 3: create_seller bik
    "29c6946a-9981-4fac-94db-35147e1444d5",  # Баг 4: create_seller bik
    "fb8fd2d4-7f86-4891-bdc2-bf70999ce9ec",  # Баг 5: create_seller phone
    "525f1656-f5b6-4fe5-9d11-e2ec43565c5c"   # Баг 6: block_seller is_blocked
]


@pytest.fixture(scope="session")
def api_session():
    """Создаем сессию для API запросов с нужными заголовками."""
    session = requests.Session()
    # Устанавливаем заголовки для всех запросов в сессии
    session.headers.update({
        "versions": ",".join(BUG_FIX_VERSIONS),
        "Content-Type": "application/json",
        "accept": "application/json"
    })
    return session


@pytest.fixture
def generate_seller_data():
    """Генерируем тестовые данные для продавца."""
    random_id = random.randint(1000, 9999)
    return {
        "company_name": f"TestCompany_{random_id}",
        "phone": f"+79{random.randint(100000000, 999999999):09d}",
        "email": f"test{random_id}@example.com",
        "account_number": random.randint(10000000000000000000, 99999999999999999999),
        "inn": random.randint(1000000000, 9999999999),
        "bik": random.randint(100000000, 999999999)
    }


def create_seller_payload(company=None, phone=None, email=None,
                          account_num=None, inn_val=None, bik_val=None):
    """Создаем payload для запроса создания продавца."""
    random_id = random.randint(1000, 9999)
    return {
        "company_name": company or f"Company_{random_id}",
        "phone": phone or f"+79{random.randint(100000000, 999999999):09d}",
        "email": email or f"test{random_id}@example.com",
        "account_number": account_num or random.randint(10000000000000000000, 99999999999999999999),
        "inn": inn_val or random.randint(1000000000, 9999999999),
        "bik": bik_val or random.randint(100000000, 999999999)
    }


def create_seller(session, seller_data=None):
    """Создаем нового продавца и возвращаем его ID."""
    data = seller_data or create_seller_payload()

    response = session.post(
        f"{SELLER_SERVICE_HOST}/create_seller",
        json=data
    )

    # Проверяем успешность запроса
    assert response.status_code == 200, f"Ошибка создания продавца: {response.text}"
    assert "seller_id" in response.json(), "В ответе отсутствует seller_id"

    return response.json()["seller_id"]


def remove_seller(session, seller_id):
    """Удаляем продавца по ID."""
    response = session.delete(
        f"{SELLER_SERVICE_HOST}/delete/{seller_id}"
    )
    # Проверяем успешность удаления (200 OK или 204 No Content)
    assert response.status_code in [200, 204], f"Ошибка удаления продавца: {response.text}"


def fetch_seller(session, seller_id):
    """Получаем информацию о продавце по ID."""
    response = session.get(
        f"{SELLER_SERVICE_HOST}/get_seller",
        params={"seller_id": seller_id}
    )
    # Проверяем успешность запроса
    assert response.status_code == 200, f"Ошибка получения данных продавца: {response.text}"
    return response.json()


def toggle_seller_block(session, seller_id, is_blocked):
    """Блокируем или разблокируем продавца."""
    block_data = {"seller_id": seller_id, "is_blocked": is_blocked}

    response = session.patch(
        f"{SELLER_SERVICE_HOST}/block_seller",
        json=block_data
    )
    # Проверяем успешность изменения статуса блокировки
    assert response.status_code in [200, 204], f"Ошибка изменения статуса блокировки: {response.text}"


@pytest.fixture
def test_seller(api_session, generate_seller_data):
    """Фикстура для создания тестового продавца."""
    seller_id = create_seller(api_session, generate_seller_data)
    yield seller_id  # Возвращаем ID продавца для использования в тестах
    # После завершения теста пытаемся удалить продавца
    try:
        remove_seller(api_session, seller_id)
    except Exception:
        pass  # Игнорируем ошибки при удалении


class TestSellerCreation:
    """Тестирование создания продавцов."""

    def test_successful_creation(self, api_session, generate_seller_data):
        """Тест 1: Успешное создание продавца."""
        response = api_session.post(
            f"{SELLER_SERVICE_HOST}/create_seller",
            json=generate_seller_data
        )

        # Проверяем успешный ответ
        assert response.status_code == 200
        assert "seller_id" in response.json()

        seller_id = response.json()["seller_id"]
        seller_info = fetch_seller(api_session, seller_id)

        # Проверяем, что данные сохранились корректно
        assert seller_info["id"] == seller_id
        assert seller_info["company_name"] == generate_seller_data["company_name"]
        assert seller_info["phone"] == generate_seller_data["phone"]
        assert seller_info["email"] == generate_seller_data["email"]
        assert str(seller_info["account_number"]) == str(generate_seller_data["account_number"])
        assert seller_info["inn"] == generate_seller_data["inn"]
        assert seller_info["bik"] == generate_seller_data["bik"]
        assert seller_info["is_blocked"] is False  # По умолчанию продавец не заблокирован

        # Удаляем созданного продавца
        remove_seller(api_session, seller_id)

    def test_duplicate_inn_creation(self, api_session, generate_seller_data):
        """Тест 2: Попытка создания с дубликатом ИНН."""
        # Сначала создаем продавца
        seller_id = create_seller(api_session, generate_seller_data)

        # Пытаемся создать второго с тем же ИНН, но с другими данными
        duplicate_data = generate_seller_data.copy()
        duplicate_data["company_name"] = "Другая компания"

        response = api_session.post(
            f"{SELLER_SERVICE_HOST}/create_seller",
            json=duplicate_data
        )

        # Должна быть ошибка о дубликате ИНН
        assert response.status_code == 400
        assert "detail" in response.json()
        assert "already exists" in response.json()["detail"].lower()

        # Удаляем первого продавца
        remove_seller(api_session, seller_id)

    def test_missing_company_name(self, api_session, generate_seller_data):
        """Тест 3: Создание без обязательного поля company_name."""
        incomplete_data = generate_seller_data.copy()
        del incomplete_data["company_name"]  # Удаляем обязательное поле

        response = api_session.post(
            f"{SELLER_SERVICE_HOST}/create_seller",
            json=incomplete_data
        )

        # Должна быть ошибка валидации
        assert response.status_code == 422
        # Проверяем, что ошибка связана с отсутствующим полем
        assert any(error["type"] == "missing" for error in response.json().get("detail", []))

    def test_invalid_email_format(self, api_session, generate_seller_data):
        """Тест 11: Невалидный email."""
        invalid_email_data = generate_seller_data.copy()
        invalid_email_data["email"] = "invalid-email-format"

        response = api_session.post(
            f"{SELLER_SERVICE_HOST}/create_seller",
            json=invalid_email_data
        )

        assert response.status_code == 400

    def test_empty_company_name(self, api_session, generate_seller_data):
        """Тест 12: Пустое название компании."""
        empty_company_data = generate_seller_data.copy()
        empty_company_data["company_name"] = ""

        response = api_session.post(
            f"{SELLER_SERVICE_HOST}/create_seller",
            json=empty_company_data
        )

        assert response.status_code == 422

    def test_empty_email(self, api_session, generate_seller_data):
        """Тест 16: Пустой email."""
        empty_email_data = generate_seller_data.copy()
        empty_email_data["email"] = ""

        response = api_session.post(
            f"{SELLER_SERVICE_HOST}/create_seller",
            json=empty_email_data
        )

        assert response.status_code == 400

    def test_special_chars_in_company_name(self, api_session):
        """Тест 15: Спецсимволы в названии компании."""
        test_data = create_seller_payload(company="ООО «Рога & Копыта» ©")

        response = api_session.post(
            f"{SELLER_SERVICE_HOST}/create_seller",
            json=test_data
        )

        assert response.status_code == 200
        assert "seller_id" in response.json()

        remove_seller(api_session, response.json()["seller_id"])

    def test_recreate_after_deletion(self, api_session, generate_seller_data):
        """Тест 14: Повторное создание после удаления."""
        seller_id = create_seller(api_session, generate_seller_data)
        remove_seller(api_session, seller_id)

        response = api_session.post(
            f"{SELLER_SERVICE_HOST}/create_seller",
            json=generate_seller_data
        )

        assert response.status_code == 200
        assert "seller_id" in response.json()

        remove_seller(api_session, response.json()["seller_id"])

    @pytest.mark.parametrize("field,value", [
        ("bik", -123456789),
        ("inn", -1234567890),
        ("account_number", -4070281000000000000)
    ])
    def test_negative_values(self, api_session, generate_seller_data, field, value):
        """Тесты 18-20: Отрицательные значения в числовых полях."""
        negative_data = generate_seller_data.copy()
        negative_data[field] = value

        response = api_session.post(
            f"{SELLER_SERVICE_HOST}/create_seller",
            json=negative_data
        )

        assert response.status_code == 422

    @pytest.mark.parametrize("invalid_bik", [12345678, 1234567890])
    def test_invalid_bik_length(self, api_session, generate_seller_data, invalid_bik):
        """Тест 21: Неправильная длина БИК."""
        invalid_bik_data = generate_seller_data.copy()
        invalid_bik_data["bik"] = invalid_bik

        response = api_session.post(
            f"{SELLER_SERVICE_HOST}/create_seller",
            json=invalid_bik_data
        )

        assert response.status_code == 422

    @pytest.mark.parametrize("invalid_phone", [
        "+84951234567",      # Не начинается с +7
        "+749512345678",     # Слишком длинный
        "74951234567",       # Без +
        "+74951234",         # Слишком короткий
        "+7495abc1234"       # С буквами
    ])
    def test_invalid_phone_format(self, api_session, generate_seller_data, invalid_phone):
        """Тесты 24-25: Неправильный формат телефона."""
        invalid_phone_data = generate_seller_data.copy()
        invalid_phone_data["phone"] = invalid_phone

        response = api_session.post(
            f"{SELLER_SERVICE_HOST}/create_seller",
            json=invalid_phone_data
        )

        assert response.status_code == 400

    @pytest.mark.parametrize("invalid_inn", [123456789, 12345678901])
    def test_invalid_inn_length(self, api_session, generate_seller_data, invalid_inn):
        """Тест 22: Неправильная длина ИНН."""
        invalid_inn_data = generate_seller_data.copy()
        invalid_inn_data["inn"] = invalid_inn

        response = api_session.post(
            f"{SELLER_SERVICE_HOST}/create_seller",
            json=invalid_inn_data
        )

        assert response.status_code == 422

    @pytest.mark.parametrize("invalid_account", [1234567890123456789, 123456789012345678901])
    def test_invalid_account_length(self, api_session, generate_seller_data, invalid_account):
        """Тест 23: Неправильная длина номера счета."""
        invalid_account_data = generate_seller_data.copy()
        invalid_account_data["account_number"] = invalid_account

        response = api_session.post(
            f"{SELLER_SERVICE_HOST}/create_seller",
            json=invalid_account_data
        )

        assert response.status_code == 422

    @pytest.mark.parametrize("missing_field", [
        "company_name", "phone", "email", "account_number", "inn", "bik"
    ])
    def test_missing_required_fields(self, api_session, generate_seller_data, missing_field):
        """Тесты 27-31: Отсутствие обязательных полей."""
        incomplete_data = generate_seller_data.copy()
        del incomplete_data[missing_field]

        response = api_session.post(
            f"{SELLER_SERVICE_HOST}/create_seller",
            json=incomplete_data
        )

        assert response.status_code == 422

    def test_zero_account_number(self, api_session, generate_seller_data):
        """Тест 36: Нулевой номер счета."""
        zero_account_data = generate_seller_data.copy()
        zero_account_data["account_number"] = "00000000000000000000"

        response = api_session.post(
            f"{SELLER_SERVICE_HOST}/create_seller",
            json=zero_account_data
        )

        assert response.status_code in [200, 422]


class TestSellerRetrieval:
    """Тестирование получения информации о продавцах."""

    def test_get_existing_seller(self, api_session, test_seller):
        """Тест 4: Получение существующего продавца."""
        seller_info = fetch_seller(api_session, test_seller)

        # Проверяем, что получили корректные данные
        assert seller_info["id"] == test_seller
        assert seller_info["is_blocked"] is False  # По умолчанию не заблокирован

    def test_get_nonexistent_seller(self, api_session):
        """Тест 5: Получение несуществующего продавца."""
        response = api_session.get(
            f"{SELLER_SERVICE_HOST}/get_seller",
            params={"seller_id": 999999}  # Заведомо несуществующий ID
        )

        # Должна быть ошибка 404
        assert response.status_code == 404

    def test_get_seller_missing_param(self, api_session):
        """Тест 33: Запрос без параметра seller_id."""
        response = api_session.get(f"{SELLER_SERVICE_HOST}/get_seller")

        # Должна быть ошибка валидации
        assert response.status_code == 422


class TestSellerBlocking:
    """Тестирование блокировки продавцов."""

    def test_block_seller(self, api_session, test_seller):
        """Тест 6: Блокировка продавца."""
        toggle_seller_block(api_session, test_seller, True)

        # Проверяем, что продавец заблокирован
        seller_info = fetch_seller(api_session, test_seller)
        assert seller_info["is_blocked"] is True

    def test_block_nonexistent_seller(self, api_session):
        """Тест 7: Блокировка несуществующего продавца."""
        block_data = {"seller_id": 999999, "is_blocked": True}

        response = api_session.patch(
            f"{SELLER_SERVICE_HOST}/block_seller",
            json=block_data
        )

        assert response.status_code == 404

    def test_unblock_seller(self, api_session, test_seller):
        """Тест 32: Разблокировка продавца."""
        toggle_seller_block(api_session, test_seller, True)
        toggle_seller_block(api_session, test_seller, False)

        seller_info = fetch_seller(api_session, test_seller)
        assert seller_info["is_blocked"] is False

    def test_block_missing_is_blocked(self, api_session, test_seller):
        """Тест 17: Запрос блокировки без поля is_blocked."""
        invalid_data = {"seller_id": test_seller}

        response = api_session.patch(
            f"{SELLER_SERVICE_HOST}/block_seller",
            json=invalid_data
        )

        assert response.status_code == 422

    def test_block_invalid_is_blocked(self, api_session, test_seller):
        """Тест 34: Невалидное значение is_blocked."""
        invalid_data = {"seller_id": test_seller, "is_blocked": "invalid_value"}

        response = api_session.patch(
            f"{SELLER_SERVICE_HOST}/block_seller",
            json=invalid_data
        )

        assert response.status_code == 422

    def test_block_non_integer_id(self, api_session):
        """Тест 35: Нечисловой seller_id."""
        invalid_data = {"seller_id": "not_a_number", "is_blocked": True}

        response = api_session.patch(
            f"{SELLER_SERVICE_HOST}/block_seller",
            json=invalid_data
        )

        assert response.status_code == 422

    def test_double_block_unblock(self, api_session, test_seller):
        """Тест 6 (баг): Двойная блокировка/разблокировка."""
        toggle_seller_block(api_session, test_seller, True)
        api_session.patch(
            f"{SELLER_SERVICE_HOST}/block_seller",
            json={"seller_id": test_seller, "is_blocked": True}
        )

        toggle_seller_block(api_session, test_seller, False)
        api_session.patch(
            f"{SELLER_SERVICE_HOST}/block_seller",
            json={"seller_id": test_seller, "is_blocked": False}
        )

    @pytest.mark.parametrize("invalid_value", [1, 0, "true", "false", 1.0, 0.0])
    def test_invalid_is_blocked_types(self, api_session, test_seller, invalid_value):
        """Тест 37: Неправильные типы для is_blocked."""
        invalid_data = {"seller_id": test_seller, "is_blocked": invalid_value}

        response = api_session.patch(
            f"{SELLER_SERVICE_HOST}/block_seller",
            json=invalid_data
        )

        assert response.status_code == 422

    @pytest.mark.parametrize("invalid_id", [18.00, "18.00"])
    def test_invalid_seller_id_types(self, api_session, invalid_id):
        """Тест 38: Неправильные типы для seller_id."""
        invalid_data = {"seller_id": invalid_id, "is_blocked": True}

        response = api_session.patch(
            f"{SELLER_SERVICE_HOST}/block_seller",
            json=invalid_data
        )

        assert response.status_code == 422


class TestSellerDeletion:
    """Тестирование удаления продавцов."""

    def test_delete_seller(self, api_session, generate_seller_data):
        """Тест 8: Удаление продавца."""
        seller_id = create_seller(api_session, generate_seller_data)

        response = api_session.delete(f"{SELLER_SERVICE_HOST}/delete/{seller_id}")

        # Проверяем успешность удаления
        assert response.status_code in [200, 204]

        # Проверяем, что продавец действительно удален
        response = api_session.get(
            f"{SELLER_SERVICE_HOST}/get_seller",
            params={"seller_id": seller_id}
        )
        assert response.status_code == 404  # Должен вернуть 404

    def test_delete_nonexistent_seller(self, api_session):
        """Тест 9: Удаление несуществующего продавца."""
        response = api_session.delete(f"{SELLER_SERVICE_HOST}/delete/999999")

        assert response.status_code == 404


class TestCombinedScenarios:
    """Тестирование комбинированных сценариев."""

    def test_get_blocked_seller(self, api_session, test_seller):
        """Тест 10: Получение заблокированного продавца."""
        # Сначала блокируем продавца
        toggle_seller_block(api_session, test_seller, True)

        # Получаем информацию о заблокированном продавце
        seller_info = fetch_seller(api_session, test_seller)

        # Проверяем, что флаг блокировки установлен
        assert seller_info["is_blocked"] is True
