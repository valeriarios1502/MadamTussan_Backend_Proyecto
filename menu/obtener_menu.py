import json
import os
import boto3
from boto3.dynamodb.conditions import Key


dynamodb = boto3.resource('dynamodb')
table_name = os.environ.get('TABLE_MENU', 'dev-t-menu')
table = dynamodb.Table(table_name)

def lambda_handle(event, context):
    try:
        query_params = event.get('queryStringParameters') or {}
        tenant_id = query_params.get('tenant_id')
        
        if not tenant_id:
            print(f"DEBUG - Evento recibido completo: {json.dumps(event)}")
            return {
                "statusCode": 400,
                "headers": {
                    "Content-Type": "application/json",
                    "Access-Control-Allow-Origin": "*"
                },
                "body": json.dumps({"error": "El parámetro 'tenant_id' es obligatorio en la URL."})
            }
            

        response = table.query(
            KeyConditionExpression=Key('tenant_id').eq(tenant_id)
        )
        
        platos = response.get('Items', [])
        
    
        menu_estructurado = {}
        for plato in platos:
            categoria = plato.get('categoria', 'Otros')
            if categoria not in menu_estructurado:
                menu_estructurado[categoria] = []
                
            menu_estructurado[categoria].append({
                "id": plato.get('uuid'),
                "nombre": plato.get('nombre'),
                "descripcion": plato.get('descripcion'),
                "precio": float(plato.get('precio', 0)),
                "imagen_url": plato.get('imagen_url'),
                "disponible": plato.get('disponible', True)
            })


        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Credentials": True
            },
            "body": menu_structured_response(menu_estructurado)
        }

    except Exception as e:
        print(f"Error detectado: {str(e)}")
        return {
            "statusCode": 500,
            "body": json.dumps({"error": "Error interno del servidor al obtener el menú."})
        }

def menu_structured_response(menu_dict):
    resultado = []
    for cat_nombre, lista_platos in menu_dict.items():
        resultado.append({
            "categoria": cat_nombre,
            "platos": lista_platos
        })
    return json.dumps({"menu": resultado})