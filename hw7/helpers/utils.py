import grpc
import allure
import json
import random
from typing import List, Dict, Any
from google.protobuf.json_format import MessageToDict
from faker import Faker
from datetime import date


try:
    from ..client.grpc_out import seller_service_pb2
    from ..client.grpc_out import seller_service_pb2_grpc
except ImportError:
    from client.grpc_out import seller_service_pb2
    from client.grpc_out import seller_service_pb2_grpc


class SellerServiceClient:
    """Клиент для взаимодействия с gRPC сервисом продавцов"""

    def __init__(self, channel):
        self.stub = seller_service_pb2_grpc.SellerServiceStub(channel)

    @allure.step("Создание продавца")
    def create_seller(self, seller_data: Dict[str, Any]):
        request = seller_service_pb2.SellerCreate(**seller_data)
        response = self.stub.CreateSeller(request)
        return response

    @allure.step("Получение информации о продавце")
    def get_seller(self, seller_id: int):
        request = seller_service_pb2.SellerID(seller_id=seller_id)
        response = self.stub.GetSeller(request)
        return response

    @allure.step("Блокировка/разблокировка продавца")
    def block_seller(self, seller_id: int, is_blocked: bool):
        request = seller_service_pb2.BlockSellerRequest(
            seller_id=seller_id,
            is_blocked=is_blocked
        )
        response = self.stub.BlockSeller(request)
        return response

    @allure.step("Удаление продавца")
    def delete_seller(self, seller_id: int):
        request = seller_service_pb2.SellerID(seller_id=seller_id)
        response = self.stub.DeleteSeller(request)
        return response

    @allure.step("Получение списка всех продавцов")
    def get_all_sellers(self) -> List:
        request = seller_service_pb2.EmptyRequest()

        responses = []
        for response in self.stub.GetAllSellers(request):
            responses.append(response)

        return responses

    @allure.step("Поиск продавцов по телефону")
    def get_sellers_by_phone(self, phone: str):
        request = seller_service_pb2.GetSellersByPhoneRequest(phone=phone)
        response = self.stub.GetSellersByPhone(request)
        return response

    @allure.step("Получение финансовой информации на дату")
    def seller_money_on_date(self, seller_id: int, on_date):
        request = seller_service_pb2.SellerMoneyOnDateRequest(
            seller_id=seller_id,
            on_date=on_date
        )
        response = self.stub.SellerMoneyOnDate(request)
        return response


class LoggingInterceptor(grpc.UnaryUnaryClientInterceptor, grpc.UnaryStreamClientInterceptor):
    """gRPC интерсептор для логирования запросов и ответов в Allure"""

    def intercept_unary_unary(self, continuation, client_call_details, request):
        method_name = client_call_details.method.split('/')[-1]

        self._log_request(method_name, request)

        try:
            response_future = continuation(client_call_details, request)
            response = response_future.result()

            self._log_response(method_name, response)

            return response_future

        except grpc.RpcError as rpc_error:
            self._log_rpc_error(method_name, rpc_error)
            raise rpc_error

        except Exception as e:
            self._log_general_error(method_name, e)
            raise e

    def intercept_unary_stream(self, continuation, client_call_details, request):
        method_name = client_call_details.method.split('/')[-1]

        self._log_request(method_name, request)

        try:
            response_stream = continuation(client_call_details, request)

            responses = []
            for response in response_stream:
                responses.append(response)
                yield response

            self._log_stream_response(method_name, responses)

        except grpc.RpcError as rpc_error:
            self._log_rpc_error(method_name, rpc_error)
            raise rpc_error

        except Exception as e:
            self._log_general_error(method_name, e)
            raise e

    def _log_request(self, method_name: str, request):
        try:
            request_dict = MessageToDict(request)
            allure.attach(
                json.dumps(request_dict, indent=2, ensure_ascii=False),
                name=f"gRPC Запрос: {method_name}",
                attachment_type=allure.attachment_type.JSON
            )
        except Exception:
            allure.attach(
                "Ошибка логирования запроса {method_name}",
                name="Ошибка логирования",
                attachment_type=allure.attachment_type.TEXT
            )

    def _log_response(self, method_name: str, response):
        try:
            response_dict = MessageToDict(response)
            allure.attach(
                json.dumps(response_dict, indent=2, ensure_ascii=False),
                name=f"gRPC Ответ: {method_name}",
                attachment_type=allure.attachment_type.JSON
            )
        except Exception:
            response_info = {
                "type": type(response).__name__,
                "method": method_name
            }
            allure.attach(
                json.dumps(response_info, indent=2),
                name=f"gRPC Ответ (инфо): {method_name}",
                attachment_type=allure.attachment_type.JSON
            )

    def _log_stream_response(self, method_name: str, responses):
        try:
            response_list = [MessageToDict(item) for item in responses]
            allure.attach(
                json.dumps(response_list, indent=2, ensure_ascii=False),
                name=f"gRPC Ответ: {method_name} (потоковый, {len(responses)} сообщений)",
                attachment_type=allure.attachment_type.JSON
            )
        except Exception:
            responses_info = {
                "count": len(responses),
                "method": method_name
            }
            allure.attach(
                json.dumps(responses_info, indent=2),
                name=f"gRPC Ответ (потоковый, инфо): {method_name}",
                attachment_type=allure.attachment_type.JSON
            )

    def _log_rpc_error(self, method_name: str, rpc_error):
        error_info = {
            "code": rpc_error.code().name,
            "details": rpc_error.details(),
            "method": method_name
        }
        allure.attach(
            json.dumps(error_info, indent=2, ensure_ascii=False),
            name=f"gRPC Ошибка: {method_name}",
            attachment_type=allure.attachment_type.JSON
        )

    def _log_general_error(self, method_name: str, e):
        error_info = {
            "error_type": type(e).__name__,
            "error_message": str(e),
            "method": method_name
        }
        allure.attach(
            json.dumps(error_info, indent=2, ensure_ascii=False),
            name=f"Общая ошибка: {method_name}",
            attachment_type=allure.attachment_type.JSON
        )


fake = Faker('ru_RU')


class TestDataGenerator:
    """Генератор тестовых данных для автотестов gRPC сервиса продавцов"""

    @staticmethod
    def generate_seller_data():
        """Генерирует полный набор валидных данных для создания нового продавца"""
        import time
        timestamp = str(int(time.time()))[-6:]

        return {
            "company_name": f"{fake.company()} {timestamp}",
            "phone": TestDataGenerator._generate_valid_phone(),
            "email": TestDataGenerator._generate_valid_email(timestamp),
            "account_number": str(random.randint(40702810000000000000, 40702819999999999999)),
            "inn": random.randint(1000000000, 9999999999),
            "bik": random.randint(100000000, 999999999)
        }

    @staticmethod
    def _generate_valid_phone():
        """Генерирует валидный российский номер телефона"""
        operators = ["900", "901", "902", "903", "904", "905", "906", "908", "909", "910"]
        return f"+7{random.choice(operators)}{random.randint(1000000, 9999999)}"

    @staticmethod
    def _generate_valid_email(timestamp=""):
        """Генерирует валидный email адрес"""
        domains = ["gmail.com", "yandex.ru", "mail.ru", "rambler.ru"]
        username = fake.user_name()
        random_suffix = random.randint(10, 99)
        return f"{username}{random_suffix}{timestamp}@{random.choice(domains)}"

    @staticmethod
    def generate_date(year=None, month=None, day=None):
        """Создает объект даты для gRPC запросов"""
        from google.type import date_pb2
        today = date.today()
        return date_pb2.Date(
            year=year or today.year,
            month=month or today.month,
            day=day or today.day
        )

    @staticmethod
    def get_invalid_phones():
        """Возвращает список невалидных телефонных номеров"""
        return [
            "+84951234567",
            "+749512345678",
            "74951234567",
            "+74951234",
            "+7495abc1234",
        ]

    @staticmethod
    def get_invalid_emails():
        """Возвращает список невалидных email адресов"""
        return [
            "invalid-email",
            "invalid@email",
            "invalid@.com",
            "@email.com",
        ]
