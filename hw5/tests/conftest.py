import pytest
import grpc
import allure
from helpers.utils import SellerServiceClient, TestDataGenerator, LoggingInterceptor


def pytest_addoption(parser):
    parser.addoption("--api_url", default="193.108.113.4:82")


@pytest.fixture(scope="session")
def grpc_channel(request):
    api_url = request.config.getoption("--api_url")
    channel = grpc.insecure_channel(api_url)
    intercepted_channel = grpc.intercept_channel(channel, LoggingInterceptor())
    yield intercepted_channel
    channel.close()


@pytest.fixture(scope="session")
def grpc_client(grpc_channel):
    return SellerServiceClient(grpc_channel)


@pytest.fixture
def seller_data():
    return TestDataGenerator.generate_seller_data()


@pytest.fixture
def created_seller(grpc_client, seller_data):
    """Фикстура создает продавца только для тестов, где нужен конкретный продавец"""
    with allure.step("Создание тестового продавца"):
        try:
            response = grpc_client.create_seller(seller_data)
            seller_id = response.seller_id
            print(f"Создан тестовый продавец с ID: {seller_id}")
        except Exception as e:
            pytest.skip(f"Не удалось создать тестового продавца: {str(e)}")

    yield seller_id

    with allure.step("Удаление тестового продавца"):
        try:
            grpc_client.delete_seller(seller_id)
            print(f"Удален тестовый продавец с ID: {seller_id}")
        except Exception as e:
            print(f"Предупреждение: не удалось удалить тестового продавца: {str(e)}")


@pytest.fixture
def any_existing_seller(grpc_client):
    """Фикстура возвращает ID любого существующего продавца"""
    try:
        all_sellers = grpc_client.get_all_sellers()
        if all_sellers:
            return all_sellers[0].id
        else:
            seller_data = TestDataGenerator.generate_seller_data()
            response = grpc_client.create_seller(seller_data)
            seller_id = response.seller_id

            pytest._temp_seller_id = seller_id
            return seller_id
    except Exception as e:
        pytest.skip(f"Не удалось получить существующего продавца: {str(e)}")


@pytest.fixture(autouse=True)
def cleanup_temp_seller(grpc_client):
    """Автоматически очищает временных продавцов после тестов"""
    yield
    if hasattr(pytest, '_temp_seller_id'):
        try:
            grpc_client.delete_seller(pytest._temp_seller_id)
            print(f"Удален временный продавец с ID: {pytest._temp_seller_id}")
            delattr(pytest, '_temp_seller_id')
        except Exception as e:
            print(f"Не удалось удалить временного продавца: {str(e)}")
