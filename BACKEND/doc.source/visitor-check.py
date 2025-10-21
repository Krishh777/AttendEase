import boto3
import json
from datetime import datetime

rekognition = boto3.client("rekognition")
dynamodb = boto3.resource("dynamodb")

# CHANGE THESE
EMPLOYEE_TABLE = "employee"       # employee table
ATTENDANCE_TABLE = "attendance2"  # attendance table
REKOG_COLLECTION = "employees"    # your Rekognition collection name

employee_table = dynamodb.Table(EMPLOYEE_TABLE)
attendance_table = dynamodb.Table(ATTENDANCE_TABLE)

def lambda_handler(event, context):
    try:
        # Detect trigger type: S3 vs API Gateway
        if "Records" in event and event["Records"][0]["eventSource"] == "aws:s3":
            bucket = event["Records"][0]["s3"]["bucket"]["name"]
            key = event["Records"][0]["s3"]["object"]["key"]
        elif "body" in event:  # API Gateway
            body = json.loads(event["body"])
            bucket = body["bucket"]
            key = body["key"]
        else:
            return {
                "statusCode": 400,
                "body": json.dumps({"message": "Invalid trigger"})
            }

        # Search for face in collection
        response = rekognition.search_faces_by_image(
            CollectionId=REKOG_COLLECTION,
            Image={"S3Object": {"Bucket": bucket, "Name": key}},
            MaxFaces=1,
            FaceMatchThreshold=90
        )

        if not response["FaceMatches"]:
            return {
                "statusCode": 404,
                "body": json.dumps({"message": "No matching student found"})
            }

        face_id = response["FaceMatches"][0]["Face"]["FaceId"]

        # Get employee info from DynamoDB
        emp = employee_table.get_item(Key={"rekognitionId": face_id})
        if "Item" not in emp:
            return {
                "statusCode": 404,
                "body": json.dumps({"message": "Student not found in DB"})
            }

        employee = emp["Item"]
        first_name = employee["firstName"]
        last_name = employee["lastName"]

        # Generate date and timestamp
        now = datetime.utcnow()
        today = now.strftime("%Y-%m-%d")
        timestamp = now.strftime("%Y-%m-%d %H:%M:%S")

        # Check if attendance already marked
        existing = attendance_table.get_item(
            Key={"rekognitionId": face_id, "date": today}
        )
        if "Item" in existing:
            return {
                "statusCode": 200,
                "body": json.dumps({
                    "firstName": first_name,
                    "lastName": last_name,
                    "date": today,
                    "timestamp": timestamp,
                    "message": "Attendance already marked"
                })
            }

        # Mark attendance
        attendance_table.put_item(
            Item={
                "rekognitionId": face_id,
                "date": today,
                "timestamp": timestamp,
                "firstName": first_name,
                "lastName": last_name,
                "attendance": "present"
            }
        )

        return {
            "statusCode": 200,
            "body": json.dumps({
                "firstName": first_name,
                "lastName": last_name,
                "date": today,
                "timestamp": timestamp,
                "message": "Attendance marked successfully"
            })
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }
