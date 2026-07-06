import json
import os
import boto3
from decimal import Decimal


dynamodb = boto3.resource('dynamodb')

table_name = os.environ.get('TABLE_MENU', 'dev-t-menu')
table = dynamodb.Table(table_name)


def lambda_handle(event, context):
    try:
        path_params = event.get('pathParameters') or {}
        plato_id = path_params.get('platoId')
        
   
        query_params = event.get('queryStringParameters') or {}
        tenant_id = query_params.get('tenant_id')
        
        if not plato_id:
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "El parámetro 'platoId' en la ruta es obligatorio."})
            }
            
        if not tenant_id:
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "El query parameter 'tenant_id' es obligatorio para validar el restaurante."})
            }
            

        response = table.get_item(
            Key={
                'tenant_id': tenant_id,
                'uuid': plato_id
            }
        )
        
        plato = response.get('Item')
        

        if not plato:
            return {
                "statusCode": 404,
                "headers": {
                    "Content-Type": "application/json",
                    "Access-Control-Allow-Origin": "*",
                    "Access-Control-Allow-Credentials": True
                },
                "body": json.dumps({"error": f"Plato con ID '{plato_id}' no fue encontrado en el catálogo de '{tenant_id}'."})
            }
            

        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Credentials": True
            },
            "body": json.dumps({"plato": plato}, cls=DecimalEncoder)
        }
        
    except Exception as e:
        print(f"Error detectado en obtener_plato: {str(e)}")
        return {
            "statusCode": 500,
            "body": json.dumps({"error": "Error interno al procesar la solicitud del plato."})
        }

class DecimalEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, Decimal):
            if o % 1 > 0:
                return float(o)
            else:
                return int(o)
        return super(DecimalEncoder, self).default(o)
