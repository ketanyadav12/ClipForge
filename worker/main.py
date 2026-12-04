"""
ClipForge RQ worker entry point.
Run via: python -m worker.main
"""
import logging
import os
import sys

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("clipforge.worker")


def main():
    from redis import Redis
    from rq import Queue, SimpleWorker, Worker
    from rq.timeouts import TimerDeathPenalty

    redis_url = os.getenv("REDIS_URL", "redis://redis:6379/0")
    conn = Redis.from_url(redis_url)
    queues = [Queue("clipforge", connection=conn)]

    if sys.platform == "win32":
        class WindowsWorker(SimpleWorker):
            death_penalty_class = TimerDeathPenalty

        worker = WindowsWorker(queues, connection=conn, name=f"worker-{os.getpid()}")
    else:
        worker = Worker(queues, connection=conn, name=f"worker-{os.getpid()}")

    logger.info(f"ClipForge RQ worker ready on queue 'clipforge' (pid={os.getpid()})")
    worker.work(with_scheduler=True, burst=False)


if __name__ == "__main__":
    main()
