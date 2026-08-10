PYTHON ?= python3
APP_COUNT ?= 50000

.PHONY: setup data validate analysis visuals test report clean

setup:
	$(PYTHON) -m pip install -r requirements.txt

data:
	CREDITPATH_PI_APPLICATIONS=$(APP_COUNT) $(PYTHON) src/generate_data.py
	$(PYTHON) src/transform_data.py

validate:
	$(PYTHON) src/validate_data.py

analysis:
	$(PYTHON) src/calculate_metrics.py
	$(PYTHON) src/simulate_improvements.py

visuals:
	$(PYTHON) src/create_visuals.py

test:
	$(PYTHON) -m unittest discover -s tests -p 'test_*.py'

report: data validate analysis visuals

clean:
	rm -f data/raw/*.csv data/processed/*.csv data/tableau/*.csv tableau/dashboard-preview/*.svg reports/generated-metrics-summary.md
