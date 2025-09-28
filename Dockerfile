FROM python:3.12-slim

WORKDIR /src

RUN pip install poetry

COPY ./pyproject.toml /src/pyproject.toml

RUN poetry config virtualenvs.create false \
  && poetry install --no-interaction --no-ansi --no-root

COPY . /src

ENV PYTHONUNBUFFERED=1

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]