import logging
import threading


from audit_service.event_consumer.consumer import consume

logging.basicConfig(level=logging.INFO)
def run():
    while not threading.Event().wait(timeout=1):
        pass


def main():
    try:
        consume(region="romania")
        run()
    except KeyboardInterrupt as e:
        print("Audit service has closed.")


if __name__ == "__main__":
    main()
    logger = logging.getLogger(__name__)
    logger.info("")