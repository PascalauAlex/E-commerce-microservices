import threading

from email_service.consumer.event_consumer import EventConsumer
import sys
import os

def run():
    while not threading.Event().wait(timeout=1):
        pass

def main():
    consumer = EventConsumer(region="romania")
    consumer.connect()
    print("Connection established with RabbitMQ")
    consumer.create_channel()
    print("Channel created.")
    try:
        consumer.consume_event()
        run()
    except KeyboardInterrupt:
        print(f"[{consumer.region} consumer] is shutting down...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print('Interrupted')
        try:
            sys.exit(0)
        except SystemExit:
            os._exit(0)
