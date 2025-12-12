FROM python:3.14

# Install system deps
RUN apt-get update && apt-get install -y \
    curl build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install Poetry
ENV POETRY_HOME="/opt/poetry"
ENV PATH="$POETRY_HOME/bin:$PATH"
RUN curl -sSL https://install.python-poetry.org | python3 -

# Disable virtualenv creation (Poetry installs into system Python)
RUN poetry config virtualenvs.create false

WORKDIR /app

# Copy only dependency files first (layer caching)
COPY pyproject.toml poetry.lock* /app/

RUN poetry install --no-interaction --no-ansi

# Copy full project
COPY . /app

EXPOSE 8000

CMD ["poetry", "run", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
