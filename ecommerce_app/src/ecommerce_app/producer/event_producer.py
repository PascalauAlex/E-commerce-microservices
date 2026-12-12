import json
import time
import aio_pika

def convert_dict_to_bytes(dictionary : dict):
    return bytes(dictionary)

class EventProducer:
    def __init__(self, region: str):
        self.region = region
        self.url = "http://localhost:5672" # Default RabbitMQ port
        self.queue = f"queue_{self.region}"
        self.connection: aio_pika.Connection | None = None
        self.channel = None

    async def connect_to_rabbitmq(self) -> aio_pika.Connection | None:
        """ Create a connection for RabbitMQ """
        try:
            connection = await aio_pika.connect(host="localhost",port=5672)
            self.connection = connection
            return self.connection
        except aio_pika.exceptions.AMQPConnectionError as e:
            print(f"Error while creating a connection : {e}")

    async def create_channel(self):
        self.channel = await self.connection.channel()
        await self.channel.declare_queue(name=self.queue, durable=True)

    async def produce_event(self, event: dict, exchange: str = "", routing_key: str = ""):
        if not self.connection:
            raise AttributeError("Create a connection using connect() method before producing an event")
        if not self.channel:
            raise AttributeError("Connect to a channel before emitting any events")

        await self.channel.default_exchange.publish(
            aio_pika.Message(body=json.dumps(event).encode(), content_type="application/json"),
            routing_key=self.queue,
        )

    async def cleanup(self):
        if self.connection:
            await self.connection.close()
