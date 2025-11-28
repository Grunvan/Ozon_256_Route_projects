import allure
import json
from config import SELLER_SERVICE_HOST


class SellerClient:
    def __init__(self, session):
        self.session = session
        self.base_url = SELLER_SERVICE_HOST

    def _format_curl(self, method, url, params=None, json_data=None):
        """Форматирует запрос в виде curl команды"""
        curl_command = f"curl -X {method} '{url}'"

        # Добавляем заголовки
        for key, value in self.session.headers.items():
            if key.lower() not in ['host', 'content-length']:
                curl_command += f" -H '{key}: {value}'"

        # Добавляем параметры запроса
        if params:
            query_string = '&'.join([f"{k}={v}" for k, v in params.items()])
            curl_command = curl_command.replace(url, f"{url}?{query_string}")

        # Добавляем тело запроса
        if json_data:
            json_str = json.dumps(json_data, ensure_ascii=False)
            curl_command += f" -d '{json_str}'"

        return curl_command

    @allure.step("Создание продавца")
    def create_seller(self, data):
        url = f"{self.base_url}/create_seller"
        curl = self._format_curl("POST", url, json_data=data)
        allure.attach(curl, "Curl запрос", allure.attachment_type.TEXT)
        json_data = json.dumps(data, ensure_ascii=False, indent=2)
        allure.attach(json_data, "Тело запроса", allure.attachment_type.JSON)

        response = self.session.post(url, json=data)
        response.raise_for_status()

        json_response = json.dumps(response.json(), ensure_ascii=False, indent=2)
        allure.attach(json_response, "Тело ответа", allure.attachment_type.JSON)
        return response

    @allure.step("Получение информации о продавце")
    def get_seller(self, seller_id):
        url = f"{self.base_url}/get_seller"
        params = {"seller_id": seller_id}
        curl = self._format_curl("GET", url, params=params)
        allure.attach(curl, "Curl запрос", allure.attachment_type.TEXT)

        response = self.session.get(url, params=params)
        response.raise_for_status()

        json_response = json.dumps(response.json(), ensure_ascii=False, indent=2)
        allure.attach(json_response, "Тело ответа", allure.attachment_type.JSON)
        return response

    @allure.step("Блокировка/разблокировка продавца")
    def block_seller(self, seller_id, is_blocked):
        url = f"{self.base_url}/block_seller"
        data = {"seller_id": seller_id, "is_blocked": is_blocked}
        curl = self._format_curl("PATCH", url, json_data=data)
        allure.attach(curl, "Curl запрос", allure.attachment_type.TEXT)
        json_data = json.dumps(data, ensure_ascii=False, indent=2)
        allure.attach(json_data, "Тело запроса", allure.attachment_type.JSON)

        response = self.session.patch(url, json=data)
        response.raise_for_status()

        # Для методов, которые могут возвращать пустой ответ
        if response.text:
            json_response = json.dumps(response.json(), ensure_ascii=False, indent=2)
            allure.attach(json_response, "Тело ответа", allure.attachment_type.JSON)
        else:
            allure.attach("Пустой ответ", "Тело ответа", allure.attachment_type.TEXT)

        return response

    @allure.step("Удаление продавца")
    def delete_seller(self, seller_id):
        url = f"{self.base_url}/delete/{seller_id}"
        curl = self._format_curl("DELETE", url)
        allure.attach(curl, "Curl запрос", allure.attachment_type.TEXT)

        response = self.session.delete(url)
        response.raise_for_status()

        if response.text:
            json_response = json.dumps(response.json(), ensure_ascii=False, indent=2)
            allure.attach(json_response, "Тело ответа", allure.attachment_type.JSON)
        else:
            allure.attach("Пустой ответ", "Тело ответа", allure.attachment_type.TEXT)

        return response
