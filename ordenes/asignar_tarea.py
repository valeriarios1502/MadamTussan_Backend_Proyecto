import os
import boto3
from datetime import datetime, timezone
from helpers import a_decimal

dynamodb = boto3.resource("dynamodb")
tabla_pedidos = dynamodb.Table(os.environ.get("TABLE_PEDIDOS", "dev-t-pedidos"))


def lambda_handle(event, context):
    task_token = event["task_token"]
    paso = event["paso"]
    trabajador_id = event.get("trabajador_id")
    pedido_data = event["pedido_data"]

    tenant_id = pedido_data["tenant_id"]
    pedido_id = pedido_data["pedido_id"]
    ahora = datetime.now(timezone.utc).isoformat()

    update_expr = (
        "SET estado = :estado, "
        "task_token_actual = :token, "
        "paso_actual = :paso, "
        f"inicio_{paso.lower()} = :ts"
    )
    expr_values = {
        ":estado": f"ESPERANDO_{paso}",
        ":token": task_token,
        ":paso": paso,
        ":ts": ahora,
    }

    if trabajador_id:
        update_expr += f", trabajador_{paso.lower()} = :trabajador_id"
        expr_values[":trabajador_id"] = trabajador_id

    tabla_pedidos.update_item(
        Key={"tenant_id": tenant_id, "pedido_id": pedido_id},
        UpdateExpression=update_expr,
        ExpressionAttributeValues=a_decimal(expr_values),
    )

    # No se retorna nada relevante: la ejecución queda pausada hasta el callback.
    return {"ok": True}
