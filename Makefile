.PHONY: install test demo-field-trial

install:
	pip install poetry && poetry install

test:
	poetry run pytest

demo-field-trial:
	@echo "Запуск автономного локального сценария с искаженным транскриптом..."
	poetry run python src/speech_vs_plan.py \
		--plan data/field_trial/plan.md \
		--transcript data/field_trial/transcript_distorted.txt \
		--out-md data/field_trial/actual_report.md \
		--out-json data/field_trial/actual_result.json
	@echo "Демонстрация завершена. Результаты сохранены в папку data/field_trial/"