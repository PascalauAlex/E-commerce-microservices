import time

import pika



class ShopProducer:
    def __init__(self, host: str, port: str, shop_region : str):
        self.host = host
        self.port = port
        self.shop_region = shop_region
        self.region_queue = "queue_".join(self.shop_region)

    def _connect(self):
        while True:
            try:
                params = pika.ConnectionParameters(host=self.host,
                                                   port=self.port,
                                                   connection_attempts=10,
                                                   retry_delay=5)
                return  pika.Connection(parameters=params)
            except pika.connection.exceptions.AMQPConnectionError:
                print(f"[{self.shop_region} Producer] waiting for RabbitMQ...", flush=True)
                time.sleep(3)

    def start_producing(self, order : dict):
        connection = self._connect()
        channel = connection.channel()

        queue = channel.queue_declare(queue=self.shop_region, durable=True)

        print(f"[{self.shop_region} Producer] is is online. Producing on queue : {self.region_queue}", flush=True)

        channel.basic_publish(exchange="", routing_key=self.region_queue, body=order)








