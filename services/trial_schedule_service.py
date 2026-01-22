from datetime import timedelta, timezone
from jobs.trial_jobs import (
    send_start_message,
    send_reminder,
    send_24h_warning,
    finish_trial
)

UTC = timezone.utc

def schedule_trial_jobs(job_queue, trial):
    job_queue.run_once(
        send_start_message,
        when=trial.start_at,
        data={"trial_id": trial.id},
        name=f"start_{trial.id}"
    )

    job_queue.run_repeating(
        send_reminder,
        interval=timedelta(days=2),
        first=trial.start_at + timedelta(days=2),
        data={"trial_id": trial.id},
        name=f"remind_{trial.id}"
    )

    job_queue.run_once(
        send_24h_warning,
        when=trial.end_at - timedelta(hours=24),
        data={"trial_id": trial.id},
        name=f"24h_{trial.id}"
    )

    job_queue.run_once(
        finish_trial,
        when=trial.end_at,
        data={"trial_id": trial.id},
        name=f"finish_{trial.id}"
    )
