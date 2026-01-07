import sys
import subprocess
from pathlib import Path

from django.conf import settings
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver
from django.utils import timezone

from .models import AccessLog


def _append_line_via_subprocess(log_path: Path, line: str) -> None:
    """Append a single line to a log file using subprocess (as required)."""
    log_path = Path(log_path)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    # Write using a child Python process to satisfy the "use subprocess" requirement
    subprocess.run(
        [
            sys.executable,
            "-c",
            (
                "import pathlib,sys; "
                "pathlib.Path(sys.argv[1]).open('a',encoding='utf-8').write(sys.argv[2])"
            ),
            str(log_path),
            line,
        ],
        check=True,
    )


def _event_timestamp() -> str:
    return timezone.now().strftime("%Y-%m-%d %H:%M:%S")


@receiver(post_save, sender=AccessLog)
def on_accesslog_created(sender, instance: AccessLog, created: bool, **kwargs):
    if not created:
        return

    status = "GRANTED" if instance.access_granted else "DENIED"
    line = (
        f"[{_event_timestamp()}] - CREATE: Access log created for card {instance.card_id}. "
        f"Status: {status}.\n"
    )
    _append_line_via_subprocess(settings.BASE_DIR / "system_events.log", line)


@receiver(post_delete, sender=AccessLog)
def on_accesslog_deleted(sender, instance: AccessLog, **kwargs):
    line = (
        f"[{_event_timestamp()}] - DELETE: Access log (ID: {instance.pk}) for card {instance.card_id} was deleted.\n"
    )
    _append_line_via_subprocess(settings.BASE_DIR / "system_events.log", line)
