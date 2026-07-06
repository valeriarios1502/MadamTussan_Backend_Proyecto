import json
import os
import boto3
from decimal import Decimal

dynamodb = boto3.resource('dynamodb')

table_name = os.environ.get('TABLE_MENU', 'dev-t-menu')
table = dynamodb.Table(table_name)

class DecimalEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, Decimal):
            if o % 1 > 0:
                return float(o)
            else:
                return int(o)
        return super(DecimalEncoder, self).default(o)

def lambda_handle(event, context):
    try:
        path_params = event.get('pathParameters') or {}
        plato_id = path_params.get('platoId')

        body = event.get('body', {})
        if isinstance(body, str):
            body = json.loads(body)

        tenant_id = body.get('tenant_id')
        nombre = body.get('nombre')
        descripcion = body.get('descripcion')
        precio = body.get('precio')
        categoria = body.get('categoria')
        imagen_url = body.get('imagen_url')
        disponible = body.get('disponible')


        if not tenant_id or not plato_id:
            return {
                "statusCode": 400,
                "headers": {
                    "Content-Type": "application/json",
                    "Access-Control-Allow-Origin": "*"
                },
                "body": json.dumps({"error": "El 'platoId' en la ruta y 'tenant_id' en el body son obligatorios."})
            }

        update_parts = []
        expression_values = {}
        expression_names = {}

        if nombre is not None and str(nombre).strip() != "":
            update_parts.append("#n = :nombre")
            expression_values[":nombre"] = str(nombre).strip()
            expression_names["#n"] = "nombre"

        
        if descripcion is not None:
            update_parts.append("descripcion = :desc")
            expression_values[":desc"] = str(descripcion).strip()

   
        if precio is not None and str(precio).strip() != "":
            try:
                precio_num = float(precio)
                expression_values[":precio"] = Decimal(str(precio_num))
                update_parts.append("precio = :precio")
            except (ValueError, TypeError):
                return {
                    "statusCode": 400,
                    "headers": {
                        "Content-Type": "application/json",
                        "Access-Control-Allow-Origin": "*"
                    },
                    "body": json.dumps({"error": "El campo 'precio' debe ser un número válido."})
                }

    
        if categoria is not None and str(categoria).strip() != "":
            update_parts.append("categoria = :cat")
            expression_values[":cat"] = str(categoria).strip()

        
        if imagen_url is not None and str(imagen_url).strip() != "":
            update_parts.append("imagen_url = :img")
            expression_values[":img"] = str(imagen_url).strip()

        if disponible is not None:
            if isinstance(disponible, bool):
                update_parts.append("disponible = :disp")
                expression_values[":disp"] = disponible
            elif str(disponible).lower() in ['true', 'false']:
                update_parts.append("disponible = :disp")
                expression_values[":disp"] = str(disponible).lower() == 'true'

        if not update_parts:
            return {
                "statusCode": 400,
                "headers": {
                    "Content-Type": "application/json",
                    "Access-Control-Allow-Origin": "*"
                },
                "body": json.dumps({"message": "No se enviaron campos nuevos o válidos para actualizar."})
            }

        update_expression = "SET " + ", ".join(update_parts)


        response = table.update_item(
            Key={
                'tenant_id': tenant_id,
                'uuid': plato_id
            },
            UpdateExpression=update_expression,
            ExpressionAttributeValues=expression_values,
            ExpressionAttributeNames=expression_names,
            ReturnValues="UPDATED_NEW"  
        )

        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Credentials": True
            },
            "body": json.dumps({
                "mensaje": f"Plato {plato_id} de {tenant_id} actualizado correctamente.",
                "atributos_actualizados": response.get('Attributes', {})
            }, cls=DecimalEncoder) 
        }

    except Exception as e:
        print(f"Error detectado en actualizar_plato: {str(e)}")
        return {
            "statusCode": 500,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*"
            },
            "body": json.dumps({"error": f"Error interno al actualizar el plato: {str(e)}"})
        }