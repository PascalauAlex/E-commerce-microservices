import time
import pika





class EventProducer:
    def __init__(self, region: str):
        self.region = region
        self.host = "localhost:4000"
        self.queue = "queue_".join(self.region)
        self.connection : pika.Connection
        self.channel = None

    def connect(self) -> pika.Connection | None:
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



    def produce_event(self, event: dict, exchange : str = "", routing_key : str = ""):
        if not self.connection:
            raise ValueError("Create a connection using connect() method before producing an event")

        if not self.channel:
            raise ValueError("Connect to a channel before emitting any events")

        channel = self.connection.channel()
        channel.queue_declare(queue=self.queue,durable=True)
        channel.basic_publish(exchange="",
                              routing_key=self.queue,
                              body=event)


