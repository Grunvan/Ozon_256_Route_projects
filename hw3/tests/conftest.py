import pytest
import requests
import allure
from client.seller_client import SellerClient
from helpers.utils import create_seller_payload


BUG_FIX_VERSIONS = [
    "5b1bde6b-d9a2-4e74-80e4-bce55e92437b",
    "e6d2faa0-fb99-432d-8b88-8a8c4032ec5f",
    "ae680347-e61f-4e35-a016-e7894f3152e5",
    "29c6946a-9981-4fae-94db-35147e1444d5",
    "fb8fd2d4-7f86-4891-bdc2-bf70999ce9ec",
    "525f1656-f5b6-4fe5-9d11-e2ec43565c5c"
]


@pytest.fixture(scope="session")
def api_session():
    """Создаем сессию для API запросов с нужными заголовками."""
    session = requests.Session()
    session.headers.update({
        "versions": ",".join(BUG_FIX_VERSIONS),
        "Content-Type": "application/json",
        "accept": "application/json"
    })
    return session


@pytest.fixture(scope="session")
def seller_client(api_session):
    """Фикстура для клиента продавца."""
    return SellerClient(api_session)


@pytest.fixture
def generate_seller_data():
    """Фикстура для генерации тестовых данных продавца."""
    return create_seller_payload()


@pytest.fixture
def test_seller(seller_client, generate_seller_data):
    """Фикстура для создания тестового продавца."""
    with allure.step("Создание тестового продавца"):
        try:
            response = seller_client.create_seller(generate_seller_data)

            if response.status_code != 200 or "seller_id" not in response.json():
                pytest.skip(f"Не удалось создать тестового продавца: {response.text}")

            seller_id = response.json()["seller_id"]
        except Exception as e:
            pytest.skip(f"Не удалось создать тестового продавца: {str(e)}")

    yield seller_id

    with allure.step("Удаление тестового продавца"):
        try:
            seller_client.delete_seller(seller_id)
        except Exception:
            pass
