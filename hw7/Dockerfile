FROM python:3.13-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

RUN pip install poetry

RUN poetry config virtualenvs.create false

COPY pyproject.toml poetry.lock ./

RUN poetry install --no-root

COPY . .

COPY qa_reporter /usr/local/bin/
RUN chmod +x /usr/local/bin/qa_reporter

RUN mkdir -p allure-results

CMD ["pytest", "tests/", "--alluredir=allure-results"]