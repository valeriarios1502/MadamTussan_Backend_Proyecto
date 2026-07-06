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


        if not tenant_id or not plato_id:
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "El 'platoId' en la ruta y 'tenant_id' en el body son obligatorios."})
            }

        table.update_item(
            Key={
                'tenant_id': tenant_id,
                'uuid': plato_id
            },
            UpdateExpression="SET disponible = :disp, eliminado = :elim",
            ExpressionAttributeValues={
                ':disp': False,
            }
        )

        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Credentials": True
            },
            "body": json.dumps({
                "mensaje": f"El plato '{plato_id}' de '{tenant_id}' ha sido eliminado lógicamente del catálogo.",
                "uuid": plato_id,
            })
        }

    except Exception as e:
        print(f"Error detectado en eliminar_plato: {str(e)}")
        return {
            "statusCode": 500,
            "body": json.dumps({"error": f"Error interno del servidor al eliminar el plato: {str(e)}"})
        }