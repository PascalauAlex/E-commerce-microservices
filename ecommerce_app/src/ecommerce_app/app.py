from http import HTTPStatus
from typing import Annotated

import aio_pika
import fastapi
from fastapi import Depends, HTTPException
from fastapi.responses import Response
from fastapi import status
from ecommerce_app.producer.event_producer import EventProducer

app = fastapi.FastAPI(
    title="Ecommerce app",
    description="Demonstrative e-commerce app propagating events to other services"
)


# === Dependencies === #
async def rabbitmq_event_producer():
    try:
       # Create event producer instance
       event_producer = EventProducer(region="romania")
       await event_producer.connect_to_rabbitmq()
       await event_producer.create_channel()
       yield event_producer # Hold a producer for whole app lifespan
    except aio_pika.exceptions.AMQPConnectionError as e:
        print(f"Error on rabbitMQ dependency : {e}")
        empty_event_producer = EventProducer(region="romania")
        print(" ▕  Application is holding an empty event producer.")
        yield empty_event_producer
    finally:
        if event_producer.connection:
            await event_producer.cleanup()



RabbitMQDep = Annotated[EventProducer, Depends(rabbitmq_event_producer,scope="lifespan")]

# === Dependencies === #


@app.post(path="/order")
async def send_order(order_id: int, event_producer : RabbitMQDep,total_price: float):
    event = {
        "order_id":order_id,
        "total_price":total_price
    }
    try:
        await event_producer.produce_event(event)
    except aio_pika.exceptions.AMQPConnectionError as e:
        print(f"RabbitMQ connection closed : {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail="Error while connecting to RabbitMQ")
    return Response(status_code=HTTPStatus.OK, content="Order was sent successfully!")


