import os
import json
import argparse
from typing import List, Dict, Any
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()

class AnalysisResult(BaseModel):
    covered: List[str] = Field(default_factory=list, description="Раскрытые пункты плана")
    missed: List[str] = Field(default_factory=list, description="Пропущенные пункты")
    partially_covered: List[str] = Field(default_factory=list, description="Частично раскрытые пункты")
    added_topics: List[str] = Field(default_factory=list, description="Темы, возникшие спонтанно")
    suspected_distortions: List[str] = Field(default_factory=list, description="Подозрительные искажения")
    recommendations: List[str] = Field(default_factory=list, description="Рекомендации")
    evidence: Dict[str, str] = Field(default_factory=dict, description="Ссылки на доказательства")

class SpeechVsPlanAnalyzer:
    def __init__(self, mock_mode: bool = True):
        self.mock_mode = mock_mode

    def load_file(self, path: str) -> str:
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()

    def parse_plan(self, plan_text: str) -> List[str]:
        items = []
        for line in plan_text.split('\n'):
            line = line.strip()
            if line.startswith('-') or line.startswith('*') or (line and line[0].isdigit() and '.' in line):
                item = line.lstrip('-*0123456789. ').strip()
                if item:
                    items.append(item)
        return items


    def _call_future_llm_api(self, plan_text: str, transcript_text: str) -> Dict[str, Any]:
        """
        Метод для будущей интеграции LLM
        """
        pass

    def analyze(self, plan_path: str, transcript_path: str) -> AnalysisResult:
        plan_text = self.load_file(plan_path)
        transcript_text = self.load_file(transcript_path)
        

        if self.mock_mode:
            return AnalysisResult(
                covered=[
                    "Введение в систему контроля версий Git",
                    "Создание коммитов и работа с историей изменений"
                ],
                missed=[
                    "Работа с удаленными репозиториями (push, pull)"
                ],
                partially_covered=[
                    "Ветки в Git: создание, слияние и разрешение конфликтов"
                ],
                added_topics=[
                    "Централизованные системы контроля версий"
                ],
                suspected_distortions=[
                    "Использование лектором несуществующей команды 'git backup' (рекомендуется исправить на git archive)"
                ],
                recommendations=[
                    "Составить проверочные тесты по упущенной теме: Работа с удаленными репозиториями (push, pull)",
                    "Вынести тему 'Ветки в Git' на повторный разбор, так как конфликты слияния не были раскрыты полностью"
                ],
                evidence={"plan_path": plan_path, "transcript_path": transcript_path}
            )
        
        
        planned_items = self.parse_plan(plan_text)
        covered = []
        missed = []
        recommendations = []
        
        for item in planned_items:
            # Извлекаем ключевые слова для поиска вхождения
            keywords = [w.lower().rstrip(',.!?') for w in item.split() if len(w) > 3]
            match_count = sum(1 for word in keywords if word in transcript_text.lower())
            
            # Если найдено хотя бы 50% ключевых слов темы в тексте лекции
            if match_count >= max(1, len(keywords) // 2):
                covered.append(item)
            else:
                missed.append(item)
                
        if missed:
            recommendations.append(f"Рекомендуется повторно разобрать пропущенные темы: {', '.join(missed)}.")
        else:
            recommendations.append("Лекция прочитана в полном объеме согласно плану")

        return AnalysisResult(
            covered=covered,
            missed=missed,
            partially_covered=[],
            added_topics=[],
            suspected_distortions=[],
            recommendations=recommendations,
            evidence={"plan_path": plan_path, "transcript_path": transcript_path}
        )

    def generate_markdown_report(self, result: AnalysisResult) -> str:
        report = []
        report.append("# Отчет о сопоставлении плана лекции и фактической речи\n")
        
        report.append("##  Покрытые пункты плана")
        for x in result.covered:
            report.append(f"- [X] {x}")
        if not result.covered:
            report.append("*Раскрытых тем не найдено*")
        report.append("")

        report.append("##  Частично покрытые темы")
        for x in result.partially_covered:
            report.append(f"- [/] {x}")
        if not result.partially_covered:
            report.append("*Частично покрытых тем не обнаружено*")
        report.append("")

        report.append("## [X] Пропущенные темы")
        for x in result.missed:
            report.append(f"- [ ] {x}")
        if not result.missed:
            report.append("*Все запланированные темы были успешно озвучены*")
        report.append("")

        report.append("##  Дополнительно обсужденные темы (не из плана)")
        for x in result.added_topics:
            report.append(f"- {x}")
        if not result.added_topics:
            report.append("*Дополнительных тем вне плана зафиксировано не было*")
        report.append("")

        report.append("## [!] Подозрительные неточности/ошибки")
        for x in result.suspected_distortions:
            report.append(f"- {x}")
        if not result.suspected_distortions:
            report.append("*Фактических ошибок/оговорок в речи не обнаружено*")
        report.append("")

        report.append("##  Рекомендации по дальнейшим шагам")
        for i, r in enumerate(result.recommendations, 1):
            report.append(f"{i}. {r}")
            
        return "\n".join(report)

    def generate_xapi_statement(self, result: AnalysisResult) -> Dict[str, Any]:
        return {
            "actor": {
                "objectType": "Agent",
                "mbox": "mailto:teacher@university.edu",
                "name": "Преподаватель"
            },
            "verb": {
                "id": "http://adlnet.gov/expapi/verbs/analyzed",
                "display": {"ru-RU": "проанализировал"}
            },
            "object": {
                "id": "http://university.edu/courses/current-lecture",
                "definition": {
                    "name": {"ru-RU": "Анализ текущей лекции"},
                    "description": {"ru-RU": "Автоматическое сопоставление плана занятия с транскриптом речи"}
                }
            },
            "result": {
                "success": True,
                "extensions": {
                    "http://university.edu/xapi/extensions/covered": result.covered,
                    "http://university.edu/xapi/extensions/missed": result.missed
                }
            },
            "context": {
                "extensions": {
                    "http://university.edu/xapi/extensions/evidence-plan": result.evidence.get("plan_path", "unknown"),
                    "http://university.edu/xapi/extensions/evidence-transcript": result.evidence.get("transcript_path", "unknown")
                }
            }
        }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Speech-vs-Plan Analyzer CLI")
    parser.add_argument("--plan", required=True, help="Путь к файлу плана лекции")
    parser.add_argument("--transcript", required=True, help="Путь к транскрипту речи")
    parser.add_argument("--out-md", required=True, help="Путь для сохранения MD отчета")
    parser.add_argument("--out-json", required=True, help="Путь для сохранения JSON отчета")
    
    args = parser.parse_args()
    
    mock_active = os.getenv("MOCK_MODE", "True").lower() == "true"
    
    analyzer = SpeechVsPlanAnalyzer(mock_mode=mock_active)
    result = analyzer.analyze(args.plan, args.transcript)
    
    md_report = analyzer.generate_markdown_report(result)
    with open(args.out_md, "w", encoding="utf-8") as f:
        f.write(md_report)
        
    output_data = result.model_dump()
    output_data["xapi_statement"] = analyzer.generate_xapi_statement(result)
    
    with open(args.out_json, "w", encoding="utf-8") as f:
        json.dump(output_data, f, ensure_ascii=False, indent=4)
        
    print(f"Анализ завершен (MOCK_MODE={mock_active}).")
    print(f"Отчет  сохранен в: {args.out_md}")
    print(f"Машинный результат сохранен в: {args.out_json}")