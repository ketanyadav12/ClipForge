"""
ClipForge RQ worker entry point.
Run: rq worker --url redis://localhost:6379/0 clipforge
"""
import logging
import os
from redis import Redis
from rq import Worker, Queue

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("clipforge.worker")


def main():
    redis_url = os.getenv("REDIS_URL", "redis://redis:6379/0")
    conn = Redis.from_url(redis_url)
    queues = [Queue("clipforge", connection=conn)]
    worker = Worker(queues, connection=conn)
    logger.info("ClipForge RQ worker starting on queue 'clipforge'...")
    worker.work(with_scheduler=True)


if __name__ == "__main__":
    main()
