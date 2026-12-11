from http import HTTPStatus
from typing import Annotated

import fastapi
from fastapi import Depends
from fastapi.responses import Response

from producer.event_producer import EventProducer

app = fastapi.FastAPI(
    title="Ecommerce app",
    description="Demonstrative e-commerce app propagating events to other services"
)


# === Dependencies === #
def rabbitmq_event_producer():
    yield EventProducer(region="romania")

RabbitMQDep = Annotated[EventProducer, Depends(rabbitmq_event_producer,scope="lifespan")]

# === Dependencies === #


@app.post(path="/order")
def send_order(order_id: int, event_producer : RabbitMQDep,total_price: float, region: str = "Romania",):

    return Response(status_code=HTTPStatus.OK, content="Order was sent successfully!")


