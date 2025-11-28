import pytest
import grpc
import allure


@allure.feature("Удаление продавца")
class TestSellerDeletion:

    @allure.title("Удаление существующего продавца")
    def test_delete_seller(self, grpc_client, seller_data):
        create_response = grpc_client.create_seller(seller_data)
        seller_id = create_response.seller_id

        response = grpc_client.delete_seller(seller_id)
        assert response is not None

        with pytest.raises(grpc.RpcError) as error_info:
            grpc_client.get_seller(seller_id)

        assert error_info.value.code() == grpc.StatusCode.NOT_FOUND

    @allure.title("Удаление несуществующего продавца")
    def test_delete_nonexistent_seller(self, grpc_client):
        with pytest.raises(grpc.RpcError) as error_info:
            grpc_client.delete_seller(999999)

        assert error_info.value.code() == grpc.StatusCode.NOT_FOUND

    @allure.title("Удаление заблокированного продавца")
    def test_delete_blocked_seller(self, grpc_client, seller_data):
        create_response = grpc_client.create_seller(seller_data)
        seller_id = create_response.seller_id
        grpc_client.block_seller(seller_id, True)

        response = grpc_client.delete_seller(seller_id)
        assert response is not None

        with pytest.raises(grpc.RpcError) as error_info:
            grpc_client.get_seller(seller_id)

        assert error_info.value.code() == grpc.StatusCode.NOT_FOUND
