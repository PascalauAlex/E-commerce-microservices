from http import HTTPStatus
from typing import Annotated

import fastapi
from fastapi import Depends
from fastapi.responses import Response

from ecommerce_app.producer.event_producer import EventProducer

app = fastapi.FastAPI(
    title="Ecommerce app",
    description="Demonstrative e-commerce app propagating events to other services"
)


# === Dependencies === #
def rabbitmq_event_producer():
    try:
       # Create event producer instance
       event_producer = EventProducer(region="romania")
       event_producer.connect()
       event_producer.create_channel()
       yield event_producer # Hold a producer for whole app lifespan
    except Exception as e:
        print(f"Error on rabbitMQ dependency : {e}")
    finally:
      event_producer.cleanup() # Perform connection cleanup on close

RabbitMQDep = Annotated[EventProducer, Depends(rabbitmq_event_producer,scope="lifespan")]

# === Dependencies === #


@app.post(path="/order")
def send_order(order_id: int, event_producer : RabbitMQDep,total_price: float):

    return Response(status_code=HTTPStatus.OK, content="Order was sent successfully!")


