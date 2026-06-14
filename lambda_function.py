import os
import json
import boto3
import random
import logging
# logger = logging.getLogger()
# logger.setLevel(logging.INFO)

########## AWS GITHUB ACTIONS ##################
def lambda_handler(event, context):
    # logger.info(f"Evento crudo recibido: {json.dumps(event)}")
    sns_client = boto3.client('sns', region_name='us-east-2')

    # 1. Tratar el evento de forma limpia y desacoplada
    body = extraer_body(event)

    # 2. Validar los datos de entrada requeridos por tu negocio
    phone_number = body.get('phone_number')
    if not phone_number or not str(phone_number).strip():
        return {
            'statusCode': 400,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({'error': 'Número de teléfono requerido'})
        }

    # 3. Ejecución de lógica secundaria (Envío de SMS vía SNS)
    
    otp_code = random.randint(100000, 999999)
    try:
        sns_client.publish(
            PhoneNumber=str(phone_number).strip(),
            Message=f"Tu codigo de verificacion es: {otp_code}. Valido por 5 minutos.",
            MessageAttributes={
                'AWS.SNS.SMS.SMSType': {'DataType': 'String', 'StringValue': 'Transactional'}
            }
        )
        # Aquí guardarías el otp_code en una base de datos (como DynamoDB) 
        # junto con el número de teléfono y una marca de tiempo para validarlo después.
        return {
            'statusCode': 200,
            'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'},
            'body': json.dumps({'message': 'OTP enviado exitosamente'})
        }
    except Exception as e:
        # logger.error(f"Fallo en AWS SNS: {str(e)}")
        return {
            'statusCode': 500,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({'error': 'No se pudo procesar la solicitud de mensajería'})
        }


def extraer_body(event) -> dict:
    """
    Patrón de extracción robusto: Resuelve cualquier envoltura del evento
    y asegura el retorno un diccionario válido de Python.
    """
    if not isinstance(event, dict):
        # logger.warning("El evento recibido no es un diccionario válido.")
        return {}

    # Caso 1: El JSON viene directo en la raíz (Pruebas manuales directas)
    if 'body' not in event:
        return event

    raw_body = event.get('body')

    # Caso 2: API Gateway/Function URL envían el body como String serializado
    if isinstance(raw_body, str):
        try:
            return json.loads(raw_body)
        except json.JSONDecodeError:
            # logger.error("El campo 'body' no contiene un JSON string válido.")
            return {}

    # Caso 3: Integraciones específicas donde 'body' ya es un diccionario mapeado
    if isinstance(raw_body, dict):
        return raw_body

    return {}