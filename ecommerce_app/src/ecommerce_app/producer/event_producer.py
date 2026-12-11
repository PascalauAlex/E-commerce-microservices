import time
import aio_pika

# TODO: Finish async aio_pika implementation


class EventProducer:
    def __init__(self, region: str):
        self.region = region
        self.url = "localhost:805432"
        self.queue = "queue_".join(self.region)
        self.connection : aio_pika.Connection
        self.channel = None

    async def connect_to_rabbitmq(self) -> aio_pika.Connection | None:
        """ Create a connection over"""
        try:
            connection = await aio_pika.connect(url=self.url)

            if connection:
                self.connection = connection
            return connection
        except aio_pika.exceptions.AMQPConnectionError as e:
            print(f"Error while creating a connection : {e}")


    async def create_channel(self):
        self.channel = self.connection.channel()
        await self.channel.declare_queue(name=self.queue,durable=True)


    async def produce_event(self, event: dict, exchange : str = "", routing_key : str = ""):
        if not self.connection:
            raise ValueError("Create a connection using connect() method before producing an event")

        if not self.channel:
            raise ValueError("Connect to a channel before emitting any events")

        self.channel.basic_publish(exchange="",
                              routing_key=self.queue,
                              body=event)
        await self.channel.default_exchange.publish(
            aio_pika.Message(body=bytes(event),timestamp=time.time()),
            routing_key=self.queue,

        )


    def cleanup(self):
        self.connection.close()


