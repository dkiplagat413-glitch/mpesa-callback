from flask import Flask, request, jsonify
from supabase import create_client
import os

app = Flask(__name__)

supabase = create_client(
    os.environ["SUPABASE_URL"],
    os.environ["SUPABASE_SERVICE_KEY"]
)

@app.route("/callback", methods=["POST"])
def mpesa_callback():
    data = request.get_json()
    try:
        body = data["Body"]["stkCallback"]
        result_code = body["ResultCode"]
        if result_code == 0:
            items = body["CallbackMetadata"]["Item"]
            mpesa_code = next(i["Value"] for i in items if i["Name"] == "MpesaReceiptNumber")
            phone = next(i["Value"] for i in items if i["Name"] == "PhoneNumber")
            supabase.table("payments").update({
                "status": "completed",
                "transaction_id": mpesa_code
            }).eq("phone_number", str(phone)).eq("status", "pending").execute()
    except Exception as e:
        print(f"Error: {e}")
    return jsonify({"ResultCode": 0, "ResultDesc": "Success"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
