from enum import StrEnum

from app.core.config import settings

"""
根据任务类型（Task Type），决定应该调用哪个 LLM Model。
"""

class TaskType(StrEnum):
    CHAT = "chat"
    REASONING = "reasoning"
    CLASSIFICATION = "classification"
    EXTRACTION = "extraction"
    EMBEDDING = "embedding"


class ModelRouter:
    """Centralizes model selection for all provider calls.

    The first implementation maps each task category to configured defaults.
    Future versions can route by tenant, data sensitivity, latency target,
    model availability, provider health, or evaluation results without changing
    agent business logic.
    """

    def get_model(self, task_type: TaskType) -> str:
        """给我一个 Task，我告诉你应该用哪个模型。"""

        model_by_task = {
            TaskType.CHAT: settings.default_chat_model or settings.openai_model,
            TaskType.REASONING: settings.default_reasoning_model or settings.openai_model,
            TaskType.CLASSIFICATION: settings.default_classification_model or settings.openai_model,
            TaskType.EXTRACTION: settings.default_extraction_model or settings.openai_model,
            TaskType.EMBEDDING: settings.default_embedding_model or settings.openai_embedding_model,
        }
        return model_by_task[task_type]

