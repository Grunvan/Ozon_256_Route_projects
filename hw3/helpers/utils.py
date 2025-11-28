import random
from faker import Faker

fake = Faker('ru_RU')


def create_seller_payload(company_name=None, phone=None, email=None,
                          account_number=None, inn_val=None, bik_val=None):
    """
    Создаем payload для запроса создания продавца с использованием Faker.
    Если параметры не переданы, генерируем случайные валидные значения.
    """
    return {
        "company_name": company_name or generate_company_name(),
        "phone": phone or generate_valid_phone(),
        "email": email or generate_valid_email(),
        "account_number": account_number or generate_account_number(),
        "inn": inn_val or generate_inn(),
        "bik": bik_val or generate_bik()
    }


def generate_company_name():
    """Генерация разнообразных названий компаний."""
    company_types = ["ООО", "АО", "ЗАО", "ИП", "ПАО", "НКО"]
    company_formats = [
        f"{random.choice(company_types)} «{fake.company()}»",
        f"{fake.company()} {random.choice(company_types)}",
        f"{fake.company()}",
        f"{fake.last_name_male()} {fake.first_name_male()} {fake.middle_name_male()}",
        f"{fake.last_name_female()} {fake.first_name_female()} {fake.middle_name_female()}"
    ]
    return random.choice(company_formats)


def generate_valid_phone():
    """Генерация валидного телефонного номера российского формата."""
    operators = ["900", "901", "902", "903", "904", "905", "906", "908",
                 "909", "910", "911", "912", "913", "914", "915", "916",
                 "917", "918", "919", "920", "921", "922", "923", "924",
                 "925", "926", "927", "928", "929", "930", "931", "932",
                 "933", "934", "936", "937", "938", "939", "941", "950",
                 "951", "952", "953", "954", "955", "956", "958", "960",
                 "961", "962", "963", "964", "965", "966", "967", "968",
                 "969", "970", "971", "972", "973", "974", "975", "976",
                 "977", "978", "979", "980", "981", "982", "983", "984",
                 "985", "986", "987", "988", "989", "991", "992", "993",
                 "994", "995", "996", "997", "998", "999"]

    return f"+7{random.choice(operators)}{random.randint(1000000, 9999999)}"


def generate_valid_email():
    """Генерация валидного email адреса."""
    domains = ["gmail.com", "yandex.ru", "mail.ru", "rambler.ru", "yahoo.com", "hotmail.com"]
    return f"{fake.user_name()}{random.randint(10, 99)}@{random.choice(domains)}"


def generate_account_number():
    """Генерация номера счета."""
    return random.randint(40702810000000000000, 40702819999999999999)


def generate_inn():
    """Генерация ИНН (10 цифр для юрлиц)."""
    return random.randint(1000000000, 9999999999)


def generate_bik():
    """Генерация БИК (9 цифр)."""
    return random.randint(100000000, 999999999)


def generate_invalid_phone(return_all=False):
    """
    Генерация невалидных телефонных номеров для тестирования негативных сценариев.
    Если return_all=True, возвращает список всех невалидных вариантов.
    Если return_all=False, возвращает случайный номер из списка невалидных вариантов.
    """
    invalid_phones = [
        "+84951234567",  # Не начинается с +7
        "+749512345678",  # Слишком длинный
        "74951234567",  # Без +
        "+74951234",  # Слишком короткий
        "+7495abc1234",  # С буквами
        "+7abc1234567",  # С буквами после кода
        "+7 495 123-45-67",  # С разделителями
        "+7(495)123-45-67",  # С разделителями
        "8-495-123-45-67",  # Формат с 8
        "4951234567"  # Без кода страны
    ]

    if return_all:
        return invalid_phones
    else:
        return random.choice(invalid_phones)


def generate_invalid_email():
    """Генерация невалидных email адресов."""
    invalid_emails = [
        "invalid-email",  # Без @ и домена
        "invalid@email",  # Без домена
        "invalid@.com",  # Без имени домена
        "invalid@email.",  # Без TLD
        "invalid@email.c",  # Слишком короткий TLD
        "@email.com",  # Без имени пользователя
        "invalid@email..com",  # Двойная точка
        "invalid@email_com",  # Подчеркивание вместо точки
        "invalid@email@com",  # Двойной @
        "invalid@email.with.dots.com",  # Много точек
        "недейств@email.com",  # Кириллица в имени
        "invalid@емейл.рф",  # Кириллица в домене
        "a" * 100 + "@email.com"  # Слишком длинное имя
    ]
    return random.choice(invalid_emails)


def generate_invalid_inn():
    """Генерация невалидных ИНН."""
    return random.choice([
        random.randint(100000000, 999999999),  # 9 цифр
        random.randint(10000000000, 99999999999),  # 11 цифр
        -random.randint(1, 9999999999),  # Отрицательное значение
        int("1" * 10)  # Все единицы (может быть невалидным по контрольной сумме)
    ])


def generate_invalid_bik():
    """Генерация невалидных БИК."""
    return random.choice([
        random.randint(10000000, 99999999),  # 8 цифр
        random.randint(1000000000, 9999999999),  # 10 цифр
        -random.randint(1, 999999999),  # Отрицательное значение
        int("0" * 9)  # Все нули
    ])
