import datetime
import json
import os

import pika
import time
from typing import Optional


def callback(ch, method, properties, body):
    body = json.loads(body)
    print(f" [{datetime.datetime.now()}] Received {body}")


class EventConsumer:
    def __init__(self, region: str):
        self.region = region
        self.host = os.environ.get("RABBITMQ_HOST","") # Default RabbitMQ port
        self.rabbitmq_user = os.environ.get("RABBITMQ_DEFAULT_USER", "")
        self.rabbitmq_password = os.environ.get("RABBITMQ_DEFAULT_PASS","")
        self.queue = f"queue_{self.region}"
        self.connection : pika.Connection | None = None
        self.channel = None

    def connect(self) -> pika.Connection | None:
        """ Create a connection with RabbitMQ
            via provided host initialized the constructor
        """

        try:
            params = pika.ConnectionParameters(host=self.host,port=5672,
                                               credentials=pika.PlainCredentials(
                                                   username=self.rabbitmq_user,
                                                   password=self.rabbitmq_password))
            connection = pika.Connection(parameters=params)
            self.connection = connection
        except pika.connection.exceptions.AMQPConnectionError as e:
                print(f"Error while creating a connection : {e}")
                time.sleep(3)

    def create_channel(self):
        self.channel = self.connection.channel()
        # Declare queue and declare it as durable
        self.channel.queue_declare(queue=self.queue, durable=True)

    def consume_event(self):
        if not self.connection:
            raise ValueError("Create a connection using connect() method before producing an event")

        if not self.channel:
            raise ValueError("Connect to a channel before emitting any events")

        self.channel.basic_consume(queue=self.queue,on_message_callback=callback,auto_ack=True)



    def cleanup(self):
        self.connection.close()
