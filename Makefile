.PHONY: install seed run test screenshots docker clean

install:
	python3 -m venv venv && ./venv/bin/pip install -r requirements-dev.txt

seed:
	./venv/bin/python seed.py --demo

run:
	./venv/bin/python run.py

test:
	./venv/bin/python -m pytest -q

screenshots:
	./venv/bin/python scripts/screenshots.py

docker:
	docker compose up --build

clean:
	rm -rf instance __pycache__ .pytest_cache
