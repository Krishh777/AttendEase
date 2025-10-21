# 📌 Serverless Attendance & Mid-Day Meal Tracking System (AWS)

> **Automated Student Attendance and Mid-Day Meal Monitoring**  
> Built with AWS Serverless Architecture | Secure | Scalable | Cost-Efficient

---

## 🚀 Overview
Managing classroom attendance and ensuring fair mid-day meal distribution is challenging with traditional manual systems.  
This project leverages **AWS serverless services** to automate:

- ✅ Student Registration with face recognition  
- ✅ Class Attendance logging using **AWS Rekognition**  
- ✅ Mid-Day Meal Attendance verification  
- ✅ Real-time Analytics for admins  
- ✅ Complaint Management with email notifications  

---

## 🎯 Objectives
- Automate attendance marking through face recognition.  
- Track and validate mid-day meal distribution daily.  
- Provide secure APIs for data access and analytics.  
- Ensure scalability and cost optimization with serverless design.  

---

## 🏗️ Architecture Diagram
![Architecture](/docs/images/architecture.png)

### 🔄 High-Level Flow
1. Students register → Image stored in **S3** → Indexed in **Rekognition** → Metadata in **DynamoDB**.  
2. Teachers upload class photo → **Rekognition** matches faces → Attendance stored in DynamoDB.  
3. Students scan face at meal counter → Meal attendance logged.  
4. Complaints stored in DynamoDB → Notifications sent via **SNS**.  
5. Analytics available through **API Gateway** endpoints.  

---

## 🛠️ AWS Services Used

| Service            | Purpose |
|--------------------|---------|
| **API Gateway**    | REST API endpoints for students, attendance, complaints, analytics |
| **AWS Lambda**     | Core business logic (registration, attendance, analytics) |
| **DynamoDB**       | Stores student master, attendance, meal records, complaints |
| **Amazon S3**      | Stores student images & attendance captures |
| **AWS Rekognition**| Facial recognition for attendance & meals |
| **Amazon Cognito** | Authentication for users |
| **Amazon SNS**     | Notifications for complaints |
| **CloudWatch**     | Logs & monitoring |

---

## 📂 DynamoDB Design

### `attendance2`
- **PK**: `rekognitionId`  
- **SK**: `date`  
- Attributes: `classId`, `status`, `timestamp`

### `mid-day-attendance`
- **PK**: `rekognitionId`  
- **SK**: `date`  
- Attributes: `mealServed`, `time`

### `midday-meal-complaint`
- **PK**: `schoolName`  
- **SK**: `dateOfComplaint`  
- Attributes: `studentId`, `description`, `status`

### `Students (Master Table)`
- **PK**: `studentId`  
- Attributes: `name`, `class`, `photoS3Key`, `rekognitionFaceId`

---

## 🗂️ S3 Buckets

- `employee-images-buckk` → Employee/teacher photos  
- `visitor-images-buckk` → Visitor tracking images  
- `mid-day-meal-attendance-images` → Meal verification photos  
- `visitor-feedback-bucket` → Feedback data  

---

## 🔐 Authentication (Cognito)

- User pool created with app clients:  
  - `AttendEase`  
  - `AttendEase-1`  
- Used for secure login/signup & API Gateway authentication.  

---

## 🌐 API Gateway Routes

| Route                   | Method | Description |
|--------------------------|--------|-------------|
| `/register`              | POST   | Register new student |
| `/mark-attendance`       | POST   | Upload class photo → mark attendance |
| `/midday-attendance`     | POST   | Verify face at meal counter |
| `/midday-complaint-func` | POST   | Register complaint + send SNS email |
| `/attendance-analytics`  | GET    | Get attendance analytics |
| `/midday-analytics`      | GET    | Get meal attendance analytics |
| `/get-complaints`        | GET    | Fetch complaints |

✅ **CORS Enabled** → Supports web-based frontend requests.  

---

## ⚡ Lambda Functions

## ⚡ Lambda Functions (Skeletons)

All Lambda functions are defined with a `lambda_handler` entrypoint.  
Currently, they are placeholders for documentation & deployment demo.  

## ⚡ Lambda Functions (Skeletons)

All Lambda functions are defined with a `lambda_handler` entrypoint.  
Currently, they are placeholders for documentation & deployment demo.  

| File                     | Purpose                               | Current Status |
|--------------------------|---------------------------------------|----------------|
| `register.py`            | Student registration (S3 + Rekognition + DynamoDB) | 
| `mark_attendance.py`     | Class photo → Rekognition → Attendance logs | ✅  |
| `mid_day_attendance.py`  | Meal counter scan → Meal attendance   | ✅  |
| `attendance_analytics.py`| Query DynamoDB & return analytics     | ✅  |
| `complaints.py`          | Store complaint & send SNS email      | ✅  |

Each function returns a **dummy JSON response** for now, e.g.:

```json
{
  "statusCode": 200,
  "body": "{\"message\": \"Student registered successfully (placeholder)\"}"
}

Each function returns a **dummy JSON response** for now, e.g.:

```json
{
  "statusCode": 200,
  "body": "{\"message\": \"Student registered successfully (placeholder)\"}"
}


## 🔑 IAM & Security
- **Least privilege IAM roles** for Lambda execution.  
- **DynamoDB & S3 encrypted** at rest.  
- **Cognito** authentication protects API endpoints.  
- **CORS** configured for secure frontend integration.  

---

## 📈 Scalability & Cost Efficiency
- Serverless (pay-per-use, auto-scale).  
- DynamoDB On-Demand capacity.  
- S3 Lifecycle rules for cost optimization.  
- Minimal infra overhead.  

---

## 🔮 Future Enhancements
- Mobile app integration (Android/iOS).  
- AWS QuickSight dashboards for analytics.  
- ML-based anomaly detection for duplicate attendance.  
- Multi-language support in frontend.  

---

## 🧩 Project Setup & Deployment

### 1. Clone Repository
```bash
git clone https://github.com/<your-username>/attendance-system.git
cd attendance-system
````

### 2. Install Requirements

```bash
pip install -r requirements.txt
```

### 3. Deploy Infrastructure (AWS SAM)

```bash
sam build
sam deploy --guided
```

### 4. Create Rekognition Collection

```bash
aws rekognition create-collection --collection-id school-collection --region <YOUR_REGION>
```

### 5. Test APIs

```bash
curl -X POST https://<API-ID>.execute-api.<REGION>.amazonaws.com/register \
-H "Content-Type: application/json" \
-d '{"name":"Asha","class":"6","imageBase64":"<base64-image>"}'
```

---

## 📊 Screenshots (Evidence of Implementation)

Add your AWS screenshots inside `/docs/screenshots/` and reference them here:

* [x] DynamoDB Tables
* [x] S3 Buckets
* [x] Cognito App Clients
* [x] SNS Topic Subscriptions
* [x] API Gateway Routes + CORS

---

## 🧪 Testing

* Register student → Verify in DynamoDB.
* Upload attendance image → Check `attendance2` table.
* Scan meal image → Check `mid-day-attendance` table.
* Submit complaint → Confirm email received via SNS.
* Query analytics → Validate results.

---

## 📜 License

This project is licensed under the MIT License — feel free to use & adapt.

---

## 👤 Author

**KRISH BAGGA**
📧 Email: \[Krishbagga72@gmail.com]
🔗 LinkedIn: \[Krish777]
