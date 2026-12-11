import pika
import time



def callback(ch, method, properties, body):
    print(f" [{time.time()}] Received {body}")


class EventConsumer:
    def __init__(self, region: str):
        self.region = region
        self.host = "localhost:4000"
        self.queue = "queue_".join(self.region)
        self.connection : pika.Connection
        self.channel = None

    def connect(self) -> pika.Connection | None:
        """ Create a connection over"""
        while True:
            try:
                params = pika.ConnectionParameters(host=self.host)
                connection = pika.Connection(parameters=params)
                if connection:
                    self.connection = connection
                return connection
            except pika.connection.exceptions.AMQPConnectionError as e:
                print(f"Error while creating a connection : {e}")
                time.sleep(3)

    def create_channel(self):
        self.channel = self.connection.channel()
        self.channel.queue_declare(queue=self.queue, durable=True)


    def consume_event(self):
        if not self.connection:
            raise ValueError("Create a connection using connect() method before producing an event")

        if not self.channel:
            raise ValueError("Connect to a channel before emitting any events")

        self.channel.basic_consume(queue=self.queue,on_message_callback=callback,auto_ack=True)
        self.channel.start_consuming()


    def cleanup(self):
        self.connection.close()
