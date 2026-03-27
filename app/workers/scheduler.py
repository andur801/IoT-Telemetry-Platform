from apscheduler.schedulers.background import BackgroundScheduler
from app.workers.cleanup import cleanup_telemetry

scheduler = BackgroundScheduler()

# Initialize scheduler and work processes
def start_scheduler():
    scheduler.add_job(
        cleanup_telemetry,
        "interval",
        minutes=1,#adjust later
        id="cleanup_job",
        replace_existing=True,
    )

    scheduler.start()
    print(f"{'\033[92m'}INFO{'\033[0m'}:\tScheduler started.")