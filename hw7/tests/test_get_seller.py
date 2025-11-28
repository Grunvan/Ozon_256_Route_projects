import pytest
import grpc
import allure
import random
from helpers.utils import TestDataGenerator


@allure.feature("Получение информации о продавце")
class TestSellerRetrieval:
    @allure.title("Получение информации о существующем продавце по ID")
    def test_get_existing_seller_by_id(self, grpc_client, created_seller):
        seller_info = grpc_client.get_seller(created_seller)
        assert seller_info.id == created_seller
        assert seller_info.is_blocked is False
        assert seller_info.company_name != ""
        assert seller_info.phone != ""
        assert seller_info.email != ""

    @allure.title("Получение информации о несуществующем продавце")
    def test_get_nonexistent_seller(self, grpc_client):
        with pytest.raises(grpc.RpcError) as error_info:
            grpc_client.get_seller(999999)
        assert error_info.value.code() == grpc.StatusCode.NOT_FOUND

    @allure.title("Получение информации о заблокированном продавце")
    def test_get_blocked_seller_info(self, grpc_client, created_seller):
        grpc_client.block_seller(created_seller, True)
        seller_info = grpc_client.get_seller(created_seller)
        assert seller_info.is_blocked is True
        grpc_client.block_seller(created_seller, False)

    @allure.title("Поиск продавцов по номеру телефона")
    def test_search_sellers_by_phone_number(self, grpc_client, seller_data):
        unique_phone = f"+7999{random.randint(1000000, 9999999)}"
        seller_data["phone"] = unique_phone
        create_response = grpc_client.create_seller(seller_data)
        seller_id = create_response.seller_id
        try:
            search_response = grpc_client.get_sellers_by_phone(unique_phone)
            assert search_response.total_count >= 1
            found_sellers = [s for s in search_response.sellers if s.phone == unique_phone]
            assert len(found_sellers) >= 1
        finally:
            grpc_client.delete_seller(seller_id)

    @allure.title("Получение полного списка продавцов")
    def test_retrieve_complete_sellers_list(self, grpc_client, any_existing_seller):
        all_sellers = grpc_client.get_all_sellers()
        assert isinstance(all_sellers, list)
        seller_ids = [seller.id for seller in all_sellers]
        assert len(seller_ids) > 0
        if len(all_sellers) > 0:
            first_seller = all_sellers[0]
            assert hasattr(first_seller, 'id')
            assert hasattr(first_seller, 'company_name')
            assert hasattr(first_seller, 'phone')

    @allure.title("Получение финансовой информации на текущую дату")
    def test_get_financial_info_current_date(self, grpc_client, any_existing_seller):
        current_date = TestDataGenerator.generate_date()
        money_response = grpc_client.seller_money_on_date(any_existing_seller, current_date)
        assert hasattr(money_response, 'orders_count')
        assert hasattr(money_response, 'delivered_amount')
        orders_count = money_response.orders_count
        assert hasattr(orders_count, 'created')
        assert hasattr(orders_count, 'sended')
        assert hasattr(orders_count, 'delivered')
        money = money_response.delivered_amount
        assert hasattr(money, 'units')
        assert hasattr(money, 'nanos')
        assert hasattr(money, 'currency_code')

    @allure.title("Получение финансовой информации на будущую дату")
    def test_get_financial_info_future_date(self, grpc_client, any_existing_seller):
        future_date = TestDataGenerator.generate_date(2025, 12, 31)
        money_response = grpc_client.seller_money_on_date(any_existing_seller, future_date)
        assert hasattr(money_response, 'orders_count')
        assert hasattr(money_response, 'delivered_amount')
        assert hasattr(money_response.delivered_amount, 'units')
        assert hasattr(money_response.delivered_amount, 'nanos')
