from django.core.management.base import BaseCommand

from apps.intelligence.models import GenerationJob
from apps.intelligence.pipeline import run_generation_batch


class Command(BaseCommand):
    help = "Run or resume a Gemini content generation batch job."

    def add_arguments(self, parser):
        parser.add_argument("--game", default="truth_or_dare")
        parser.add_argument("--kind", default="truth")
        parser.add_argument("--maturity", default="normal")
        parser.add_argument("--target", type=int, default=25)
        parser.add_argument("--batch-size", type=int, default=25)
        parser.add_argument("--resume-job", default=None)

    def handle(self, *args, **options):
        if options["resume_job"]:
            job = GenerationJob.objects.get(pk=options["resume_job"])
        else:
            job = GenerationJob.objects.create(
                game_id=options["game"],
                prompt_kind=options["kind"],
                maturity_bucket=options["maturity"],
                target_count=options["target"],
                batch_size=options["batch_size"],
            )
        updated = run_generation_batch(job)
        self.stdout.write(
            f"Job {updated.id} finished with status={updated.status}, "
            f"drafts={updated.created_drafts_count}, dupes={updated.duplicate_count}, "
            f"rejected={updated.rejected_count}, err={updated.last_error}"
        )
