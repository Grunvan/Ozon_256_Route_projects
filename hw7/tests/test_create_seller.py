import pytest
import grpc
import allure
from helpers.utils import TestDataGenerator


@allure.feature("Создание продавца")
class TestSellerCreation:
    @allure.title("Успешное создание продавца с валидными данными")
    def test_create_seller_success(self, grpc_client, seller_data):
        response = grpc_client.create_seller(seller_data)
        assert response.seller_id > 0
        seller_info = grpc_client.get_seller(response.seller_id)
        assert seller_info.company_name == seller_data["company_name"]
        assert seller_info.phone == seller_data["phone"]
        assert seller_info.email == seller_data["email"]
        assert seller_info.account_number == seller_data["account_number"]
        assert seller_info.inn == seller_data["inn"]
        assert seller_info.bik == seller_data["bik"]
        assert seller_info.is_blocked is False
        grpc_client.delete_seller(response.seller_id)

    @allure.title("Создание продавца с дублирующимся ИНН")
    def test_create_seller_duplicate_inn(self, grpc_client, seller_data):
        first_seller = grpc_client.create_seller(seller_data)
        duplicate_data = seller_data.copy()
        duplicate_data["company_name"] = "Другая компания ООО"
        with pytest.raises(grpc.RpcError) as error_info:
            grpc_client.create_seller(duplicate_data)
        assert error_info.value.code() == grpc.StatusCode.ALREADY_EXISTS
        grpc_client.delete_seller(first_seller.seller_id)

    @allure.title("Создание продавца без обязательных полей")
    @pytest.mark.parametrize("required_field", [
        "company_name", "phone", "email", "account_number", "inn", "bik"
    ])
    def test_create_seller_missing_required_field(self, grpc_client, seller_data, required_field):
        invalid_data = seller_data.copy()
        del invalid_data[required_field]
        with pytest.raises(grpc.RpcError) as error_info:
            grpc_client.create_seller(invalid_data)
        assert error_info.value.code() == grpc.StatusCode.INVALID_ARGUMENT

    @allure.title("Создание продавца с невалидным email")
    def test_create_seller_invalid_email(self, grpc_client, seller_data):
        invalid_emails = TestDataGenerator.get_invalid_emails()
        for invalid_email in invalid_emails:
            invalid_data = seller_data.copy()
            invalid_data["email"] = invalid_email
            with pytest.raises(grpc.RpcError) as error_info:
                grpc_client.create_seller(invalid_data)
            assert error_info.value.code() == grpc.StatusCode.INVALID_ARGUMENT

    @allure.title("Создание продавца с невалидным телефоном")
    def test_create_seller_invalid_phone(self, grpc_client, seller_data):
        invalid_phones = TestDataGenerator.get_invalid_phones()
        for invalid_phone in invalid_phones:
            invalid_data = seller_data.copy()
            invalid_data["phone"] = invalid_phone
            with pytest.raises(grpc.RpcError) as error_info:
                grpc_client.create_seller(invalid_data)
            assert error_info.value.code() == grpc.StatusCode.INVALID_ARGUMENT
