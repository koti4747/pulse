.PHONY: install test lint run docker-build

install:
	pip install -r requirements-dev.txt

test:
	pytest -q

lint:
	ruff check .

run:
	python scripts/generate_page.py

docker-build:
	docker build -t pulse .
