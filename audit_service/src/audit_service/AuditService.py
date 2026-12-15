import logging
import threading


from audit_service.event_consumer.consumer import consume

logging.basicConfig(level=logging.INFO,format="%(asctime)s %(message)s")

# Keep the service running
def run():
    while not threading.Event().wait(timeout=1):
        pass

def get_logger():
    return logging.getLogger(__name__)


def main():
    try:
        consume(region="romania")
        logger = get_logger()
        logger.info("Application successfully authenticated with RabbitMQ, waiting for messages")
        run()
    except KeyboardInterrupt as e:
        print("Audit service has closed.")


if __name__ == "__main__":
    main()