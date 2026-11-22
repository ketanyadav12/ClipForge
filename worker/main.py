"""
ClipForge RQ worker entry point.
Run via: python -m worker.main
"""
import logging
import os

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("clipforge.worker")


def main():
    from redis import Redis
    from rq import Worker, Queue

    redis_url = os.getenv("REDIS_URL", "redis://redis:6379/0")
    conn = Redis.from_url(redis_url)
    queues = [Queue("clipforge", connection=conn)]
    worker = Worker(queues, connection=conn, name=f"worker-{os.getpid()}")
    logger.info(f"ClipForge RQ worker ready on queue 'clipforge' (pid={os.getpid()})")
    worker.work(with_scheduler=True, burst=False)


if __name__ == "__main__":
    main()
