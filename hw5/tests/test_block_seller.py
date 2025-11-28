import pytest
import grpc
import allure


@allure.feature("Блокировка продавца")
class TestSellerBlocking:

    @allure.title("Блокировка активного продавца")
    def test_block_seller(self, grpc_client, created_seller):
        response = grpc_client.block_seller(created_seller, True)
        assert response is not None

        seller_info = grpc_client.get_seller(created_seller)
        assert seller_info.is_blocked is True

    @allure.title("Блокировка несуществующего продавца")
    def test_block_nonexistent_seller(self, grpc_client):
        with pytest.raises(grpc.RpcError) as error_info:
            grpc_client.block_seller(999999, True)

        assert error_info.value.code() == grpc.StatusCode.NOT_FOUND

    @allure.title("Разблокировка заблокированного продавца")
    def test_unblock_seller(self, grpc_client, created_seller):
        grpc_client.block_seller(created_seller, True)

        response = grpc_client.block_seller(created_seller, False)
        assert response is not None

        seller_info = grpc_client.get_seller(created_seller)
        assert seller_info.is_blocked is False

    @allure.title("Многократная блокировка и разблокировка")
    def test_multiple_block_unblock(self, grpc_client, created_seller):
        response1 = grpc_client.block_seller(created_seller, True)
        response2 = grpc_client.block_seller(created_seller, True)
        assert response1 is not None
        assert response2 is not None

        seller_info = grpc_client.get_seller(created_seller)
        assert seller_info.is_blocked is True

        response3 = grpc_client.block_seller(created_seller, False)
        response4 = grpc_client.block_seller(created_seller, False)
        assert response3 is not None
        assert response4 is not None

        seller_info = grpc_client.get_seller(created_seller)
        assert seller_info.is_blocked is False

    @allure.title("Блокировка уже заблокированного продавца")
    def test_block_already_blocked_seller(self, grpc_client, created_seller):
        grpc_client.block_seller(created_seller, True)

        response = grpc_client.block_seller(created_seller, True)
        assert response is not None

        seller_info = grpc_client.get_seller(created_seller)
        assert seller_info.is_blocked is True

        grpc_client.block_seller(created_seller, False)
