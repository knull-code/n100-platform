setup:
	pip install -r requirements.txt
load:
	python src/loader.py
validate:
	python src/validator.py
test:
	pytest tests/
	