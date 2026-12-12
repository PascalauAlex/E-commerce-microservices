import os

import pika
import json
import datetime


def create_connection():
    try:
        params = pika.ConnectionParameters(host=os.environ.get("RABBITMQ_HOST",""),
                                           port=5672,
                                           credentials=pika.PlainCredentials(
                                               username=os.environ.get("RABBITMQ_DEFAULT_USER",""),
                                               password=os.environ.get("RABBITMQ_DEFAULT_PASS","")))
        connection = pika.Connection(parameters=params)
    except pika.connection.exceptions.AMQPConnectionError as e:
        print(f"An error occurred while connecting to RabbitMQ : {e}")

    channel = connection.channel()
    print("Connection established with RabbitMQ...")
    return channel


def callback(ch, method, properties, body):
    body = json.loads(body)
    print(f" [{datetime.datetime.now()}] Received {body}")



def consume(region: str ):
    channel = create_connection()
    channel.queue_declare(queue=f"queue_{region}",durable=True)
    channel.basic_consume(auto_ack=True,on_message_callback=callback,queue=f"queue_{region}")

