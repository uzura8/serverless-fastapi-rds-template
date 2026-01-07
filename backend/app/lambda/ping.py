# app/lambda/ping.py
def handler(event, context):
    return {
        "statusCode": 200,
        "headers": {"content-type": "application/json"},
        "body": '{"ok":true,"ping":"pong"}',
    }
