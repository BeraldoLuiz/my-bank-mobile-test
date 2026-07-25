lint:
	poetry run flake8 .
	poetry run black .
	poetry run isort .

install-pre-commit:
	poetry run pre-commit install
