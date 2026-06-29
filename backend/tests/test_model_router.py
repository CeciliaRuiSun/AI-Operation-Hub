from app.services.model_router import ModelRouter, TaskType


def test_model_router_returns_models_for_all_task_types() -> None:
    router = ModelRouter()

    assert router.get_model(TaskType.CHAT)
    assert router.get_model(TaskType.REASONING)
    assert router.get_model(TaskType.CLASSIFICATION)
    assert router.get_model(TaskType.EXTRACTION)
    assert router.get_model(TaskType.EMBEDDING)

