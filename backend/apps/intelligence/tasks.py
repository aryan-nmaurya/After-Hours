from celery import shared_task

from apps.intelligence.models import GenerationJob
from apps.intelligence.pipeline import run_generation_batch


@shared_task
def execute_generation_job_task(job_id: str) -> str:
    job = GenerationJob.objects.get(pk=job_id)
    updated = run_generation_batch(job)
    return updated.status
