from email_service.consumer.event_consumer import EventConsumer
import sys
import os

def main():
    consumer = EventConsumer(region="romania")
    consumer.connect()
    consumer.create_channel()
    consumer.consume_event()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print('Interrupted')
        try:
            sys.exit(0)
        except SystemExit:
            os._exit(0)
