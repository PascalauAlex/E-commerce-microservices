from http import HTTPStatus

import fastapi
from fastapi.responses import Response


app = fastapi.FastAPI(
    title="Ecommerce app",
    description="Demonstrative e-commerce app propagating events to other services"
)


@app.post(path="/order")
def send_order(order_id: int, total_price: float, region: str = "Romania"):
    return Response(status_code=HTTPStatus.OK, content="Order was sent successfully!")


