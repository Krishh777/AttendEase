import boto3
import json
import base64
from datetime import datetime
from decimal import Decimal

rekognition = boto3.client("rekognition")
dynamodb = boto3.resource("dynamodb")

EMPLOYEE_TABLE = "employee"
ATTENDANCE_TABLE = "attendance2"
REKOG_COLLECTION = "employees"

employee_table = dynamodb.Table(EMPLOYEE_TABLE)
attendance_table = dynamodb.Table(ATTENDANCE_TABLE)

def lambda_handler(event, context):
    try:
        body = json.loads(event.get("body", "{}"))
        if "image" not in body:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                "body": json.dumps({"error": "Missing image in request"})
            }

        image_bytes = base64.b64decode(body["image"])

        # -----------------------------
        # 1️⃣ Detect Faces for Validation
        # -----------------------------
        detect_response = rekognition.detect_faces(
            Image={"Bytes": image_bytes},
            Attributes=["DEFAULT"]
        )

        faces = detect_response.get("FaceDetails", [])
        if len(faces) != 1:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                "body": json.dumps({"message": "No face or multiple faces detected"})
            }

        face_box = faces[0]["BoundingBox"]
        width = float(face_box["Width"])
        height = float(face_box["Height"])

        # Bounding box checks
        if width > 0.7 or height > 0.7:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                "body": json.dumps({"message": "Face too large, likely passport-style photo"})
            }
        if width < 0.15 or height < 0.15:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                "body": json.dumps({"message": "Face too small, likely photo on screen"})
            }

        # -----------------------------
        # 2️⃣ Search Face in Collection
        # -----------------------------
        response = rekognition.search_faces_by_image(
            CollectionId=REKOG_COLLECTION,
            Image={"Bytes": image_bytes},
            MaxFaces=1,
            FaceMatchThreshold=90
        )

        if not response["FaceMatches"]:
            return {
                "statusCode": 404,
                "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                "body": json.dumps({"message": "No matching student found"})
            }

        face_id = response["FaceMatches"][0]["Face"]["FaceId"]

        # -----------------------------
        # 3️⃣ Get Employee Info
        # -----------------------------
        emp = employee_table.get_item(Key={"rekognitionId": face_id})
        if "Item" not in emp:
            return {
                "statusCode": 404,
                "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                "body": json.dumps({"message": "Student not found in DB"})
            }

        employee = emp["Item"]
        first_name = employee.get("firstName", "")
        last_name = employee.get("lastName", "")

        now = datetime.utcnow()
        today = now.strftime("%Y-%m-%d")
        timestamp = now.strftime("%Y-%m-%d %H:%M:%S")

        # -----------------------------
        # 4️⃣ Check if already marked
        # -----------------------------
        existing = attendance_table.get_item(
            Key={"rekognitionId": face_id, "date": today}
        )
        if "Item" in existing:
            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                "body": json.dumps({
                    "firstName": first_name,
                    "lastName": last_name,
                    "date": today,
                    "timestamp": timestamp,
                    "message": "Attendance already marked"
                })
            }

        # -----------------------------
        # 5️⃣ Mark Attendance
        # -----------------------------
        attendance_table.put_item(
            Item={
                "rekognitionId": face_id,
                "date": today,
                "timestamp": timestamp,
                "firstName": first_name,
                "lastName": last_name
                # ✅ no floats saved, so Decimal issue gone
            }
        )

        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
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
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": str(e)})
        }
