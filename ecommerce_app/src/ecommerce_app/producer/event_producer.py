import asyncio
import json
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

    async def connect_to_rabbitmq(self, max_retries : int = 4, delay : int = 5) -> aio_pika.Connection | None:
        """ Create a connection for RabbitMQ and store it into object memory
            Retry connecting to the service 3 times before raising an error.
        """
        # Saving
        last_error : aio_pika.exceptions.AMQPConnectionError | None = None

        for attempt in range(max_retries):
            print(f" ▕  Attempt {attempt+1} trying to connect to RabbitMQ instance on: {self.url}")
            try:
                self.connection = await aio_pika.connect(host="localhost",port=5672)
                print(f" ▕  Connection established SUCCESSFULLY with RabbitMQ on: {self.url}")
                return self.connection
            except aio_pika.exceptions.AMQPConnectionError as e:
                last_error = e
                print(f"Error while creating a connection : {e}")
                if attempt < max_retries - 1:
                    print(f"Waiting {delay} seconds before retying...")
                    await asyncio.sleep(delay)
        raise aio_pika.exceptions.AMQPConnectionError(f"RabbitMQ service on  {self.url}  is not available after {max_retries - 1}") from last_error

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

    def is_healthy(self):
       """ Check if the connection and channel are established
            :return bool
       """
       if not self.connection and not self.channel:
           return False
       else:
           return True
