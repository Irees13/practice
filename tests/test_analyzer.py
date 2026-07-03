import os
import pytest
from src.speech_vs_plan import SpeechVsPlanAnalyzer, AnalysisResult

def test_parse_plan():
    analyzer = SpeechVsPlanAnalyzer()
    plan_content = """
    # Тема: Тестовое занятие
    - Введение в тестирование
    - Написание unit-тестов
    """
    items = analyzer.parse_plan(plan_content)
    assert len(items) == 2
    assert "Введение в тестирование" in items
    assert "Написание unit-тестов" in items

def test_offline_analysis():
    analyzer = SpeechVsPlanAnalyzer()
    
    # Используем файлы полевого испытания для проверки локальных алгоритмов
    result = analyzer.analyze("data/field_trial/plan.md", "data/field_trial/transcript_distorted.txt")
    
    assert isinstance(result, AnalysisResult)
    # Тест на нахождение покрытых тем
    assert "Введение в систему контроля версий Git" in result.covered
    # Тест на нахождение пропущенной темы
    assert "Работа с удаленными репозиториями (push, pull)" in result.missed
    # Тест на нахождение частично покрытой темы
    assert "Ветки в Git: создание, слияние и разрешение конфликтов" in result.partially_covered
    # Тест на нахождение добавленной спонтанной темы
    assert len(result.added_topics) > 0
    # Тест на нахождение оговорки
    assert len(result.suspected_distortions) > 0

def test_xapi_generation():
    analyzer = SpeechVsPlanAnalyzer()
    result = analyzer.analyze("data/field_trial/plan.md", "data/field_trial/transcript_distorted.txt")
    statement = analyzer.generate_xapi_statement(result)
    
    assert statement["actor"]["objectType"] == "Agent"
    assert "analyzed" in statement["verb"]["id"]
    assert statement["result"]["success"] is True