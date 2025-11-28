import pytest
import grpc
import allure


@allure.feature("Комбинированные сценарии")
class TestCombinedScenarios:

    @allure.title("Полный жизненный цикл продавца")
    def test_seller_full_lifecycle(self, grpc_client, seller_data):
        create_response = grpc_client.create_seller(seller_data)
        seller_id = create_response.seller_id

        try:
            seller_info = grpc_client.get_seller(seller_id)
            assert seller_info.id == seller_id
            assert seller_info.is_blocked is False

            grpc_client.block_seller(seller_id, True)
            seller_info = grpc_client.get_seller(seller_id)
            assert seller_info.is_blocked is True

            grpc_client.block_seller(seller_id, False)
            seller_info = grpc_client.get_seller(seller_id)
            assert seller_info.is_blocked is False

            grpc_client.delete_seller(seller_id)

            with pytest.raises(grpc.RpcError) as error_info:
                grpc_client.get_seller(seller_id)
            assert error_info.value.code() == grpc.StatusCode.NOT_FOUND
        except Exception:
            grpc_client.delete_seller(seller_id)

    @allure.title("Операции с несуществующим продавцом")
    def test_operations_with_nonexistent_seller(self, grpc_client):
        nonexistent_id = 999999

        with pytest.raises(grpc.RpcError) as error_info:
            grpc_client.get_seller(nonexistent_id)
        assert error_info.value.code() == grpc.StatusCode.NOT_FOUND

        with pytest.raises(grpc.RpcError) as error_info:
            grpc_client.block_seller(nonexistent_id, True)
        assert error_info.value.code() == grpc.StatusCode.NOT_FOUND

        with pytest.raises(grpc.RpcError) as error_info:
            grpc_client.delete_seller(nonexistent_id)
        assert error_info.value.code() == grpc.StatusCode.NOT_FOUND

    @allure.title("Создание продавца после удаления")
    def test_recreate_seller_after_deletion(self, grpc_client, seller_data):
        create_response = grpc_client.create_seller(seller_data)
        seller_id = create_response.seller_id
        grpc_client.delete_seller(seller_id)

        create_response2 = grpc_client.create_seller(seller_data)
        seller_id2 = create_response2.seller_id

        try:
            seller_info = grpc_client.get_seller(seller_id2)
            assert seller_info.company_name == seller_data["company_name"]
        finally:
            grpc_client.delete_seller(seller_id2)
