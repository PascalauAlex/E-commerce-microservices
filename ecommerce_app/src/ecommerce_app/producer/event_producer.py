import json
import time
import aio_pika


class EventProducer:
    def __init__(self, region: str):
        # Producer attributes
        self.region = region # Create a region for the service for witch a new queue is initialized
        self.url = "http://localhost:5672" # Default RabbitMQ port
        self.queue = f"queue_{self.region}"

        # Connection
        self.connection: aio_pika.Connection | None = None
        self.channel = None

    async def connect_to_rabbitmq(self) -> aio_pika.Connection | None:
        """ Create a connection for RabbitMQ and store it into object memory"""
        try:
            connection = await aio_pika.connect(host="localhost",port=5672)
            self.connection = connection
            return self.connection
        except aio_pika.exceptions.AMQPConnectionError as e:
            print(f"Error while creating a connection : {e}")

    async def create_channel(self):
        """ Create a channel using the connection and declare a queue ( queue prefix + region )"""
        if not self.connection:
            raise AttributeError(f"Create a connection using {str(self.connect_to_rabbitmq.__name__)}")

        self.channel = await self.connection.channel()
        await self.channel.declare_queue(name=self.queue, durable=True)

    async def produce_event(self, event: dict, exchange: str = "", routing_key: str = ""):
        """ Produce an event that will be propagated into predefined queue. """
        # Ensure connect_to_rabbit_mq() and create_channel() methods are called before trying to produce an event
        if not self.connection:
            raise AttributeError("Create a connection using connect() method before producing an event")
        if not self.channel:
            raise AttributeError("Connect to a channel before emitting any events")

        # === Publish ===
        bytes_event = json.dumps(event).encode() # Create a byte out of JSON serialized dictionary

        await self.channel.default_exchange.publish(
            aio_pika.Message(body=bytes_event, content_type="application/json"),
            routing_key=self.queue,
        )

    async def cleanup(self):
        """ Try to close the connection """
        if self.connection:
            await self.connection.close()
