import json
import os
import boto3

dynamodb = boto3.resource('dynamodb')
table_name = os.environ.get('TABLE_MENU', 'dev-t-menu')
table = dynamodb.Table(table_name)

def lambda_handle(event, context):
    try:

        path_params = event.get('pathParameters') or {}
        plato_id = path_params.get('platoId')

        body = event.get('body', {})
        if isinstance(body, str):
            body = json.loads(body)

        tenant_id = body.get('tenant_id')
        disponible = body.get('disponible')

        if tenant_id is None or plato_id is None or not isinstance(disponible, bool):
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Los parámetros 'platoId', 'tenant_id' y un booleano 'disponible' son obligatorios."})
            }

        table.update_item(
            Key={
                'tenant_id': tenant_id,
                'uuid': plato_id
            },
            UpdateExpression="SET disponible = :disp",
            ExpressionAttributeValues={
                ':disp': disponible
            }
        )

        estado_texto = "disponible" if disponible else "AGOTADO"
        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Credentials": True
            },
            "body": json.dumps({
                "mensaje": f"El plato '{plato_id}' de '{tenant_id}' ha sido marcado como {estado_texto}.",
                "uuid": plato_id,
                "disponible": disponible
            })
        }

    except Exception as e:
        print(f"Error detectado en actualizar_disponibilidad: {str(e)}")
        return {
            "statusCode": 500,
            "body": json.dumps({"error": f"Error interno del servidor al modificar el stock: {str(e)}"})
        }