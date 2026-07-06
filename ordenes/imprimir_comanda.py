import os
import boto3
from datetime import datetime, timezone

dynamodb = boto3.resource("dynamodb")
tabla_pedidos = dynamodb.Table(os.environ.get("TABLE_PEDIDOS", "dev-t-pedidos"))


def lambda_handle(event, context):
    pedido_data = event.get("pedido_data") or event
    tenant_id = pedido_data.get("tenant_id")
    pedido_id = pedido_data.get("pedido_id")

    tabla_pedidos.update_item(
        Key={"tenant_id": tenant_id, "pedido_id": pedido_id},
        UpdateExpression="SET comanda_impresa_en = :ts",
        ExpressionAttributeValues={":ts": datetime.now(timezone.utc).isoformat()},
    )

    return {"comanda_impresa": True}
