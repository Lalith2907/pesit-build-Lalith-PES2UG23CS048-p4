
import csv
import re
import os
from pathlib import Path
from collections import defaultdict
from decimal import Decimal, InvalidOperation

from flask import Flask, request, jsonify

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "p4_pincodes.csv"


def load_pincodes():
    if not CSV_PATH.exists():
        raise FileNotFoundError("p4_pincodes.csv was not found.")

    required_columns = {
        "pincode", "city", "serviceable",
        "cod_allowed", "max_cod"
    }

    grouped_data = defaultdict(list)

    with CSV_PATH.open("r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        if not required_columns.issubset(set(reader.fieldnames or [])):
            raise ValueError("CSV is missing required columns.")

        for row in reader:
            pincode = row["pincode"].strip()
            city = row["city"].strip()
            serviceable = row["serviceable"].strip().upper()
            cod_allowed = row["cod_allowed"].strip().upper()
            max_cod_text = row["max_cod"].strip()

            if not re.fullmatch(r"\d{6}", pincode):
                raise ValueError("Invalid pincode in CSV: " + pincode)

            if serviceable not in ("Y", "N"):
                raise ValueError("Invalid serviceability value.")

            if cod_allowed not in ("Y", "N"):
                raise ValueError("Invalid COD value.")

            max_cod = None

            if max_cod_text:
                try:
                    max_cod = Decimal(max_cod_text)
                except InvalidOperation:
                    raise ValueError("Invalid max_cod in CSV.")

                if not max_cod.is_finite() or max_cod < 0:
                    raise ValueError("Invalid max_cod in CSV.")

            grouped_data[pincode].append({
                "city": city,
                "serviceable": serviceable == "Y",
                "cod_flag": cod_allowed == "Y",
                "max_cod": max_cod
            })

    pincodes = {}

    for pincode, records in grouped_data.items():
        is_serviceable = all(
            record["serviceable"] for record in records
        )

        cod_flag = all(
            record["cod_flag"] for record in records
        )

        limits = [record["max_cod"] for record in records]

        # Missing limit means COD cannot be safely approved.
        if any(limit is None for limit in limits):
            max_cod = None
        else:
            max_cod = min(limits)

        pincodes[pincode] = {
            "city": records[0]["city"],
            "serviceable": is_serviceable,
            "cod_flag": cod_flag,
            "max_cod": max_cod
        }

    return pincodes


PINCODE_DATA = load_pincodes()


def json_number(value):
    if value is None:
        return None

    if value == value.to_integral_value():
        return int(value)

    return float(value)


@app.route("/serviceability", methods=["GET"])
def check_serviceability():

    pincode = request.args.get("pincode", "").strip()
    amount_text = request.args.get("cod_amount")

    # Validate pincode
    if not re.fullmatch(r"\d{6}", pincode):
        return jsonify({
            "error": "Pincode must contain exactly 6 digits."
        }), 400

    # Validate COD amount
    if amount_text is None or not amount_text.strip():
        return jsonify({
            "error": "cod_amount is required."
        }), 400

    try:
        amount = Decimal(amount_text.strip())
    except InvalidOperation:
        return jsonify({
            "error": "cod_amount must be a valid number."
        }), 400

    if not amount.is_finite() or amount < 0:
        return jsonify({
            "error": "cod_amount must be a non-negative number."
        }), 400

    # Look up pincode
    record = PINCODE_DATA.get(pincode)

    # Unknown pincode
    if record is None:
        return jsonify({
            "pincode": pincode,
            "city": None,
            "is_serviceable": False,
            "cod_allowed": False,
            "cod_amount": json_number(amount),
            "max_cod": None,
            "reason": "Pincode not found in serviceability data."
        })

    is_serviceable = record["serviceable"]
    max_cod = record["max_cod"]

    # Check serviceability first
    if not is_serviceable:
        cod_allowed = False
        reason = "Delivery is not available for this pincode."

    # Check COD eligibility
    elif not record["cod_flag"]:
        cod_allowed = False
        reason = "Cash on delivery is not available for this pincode."

    elif max_cod is None:
        cod_allowed = False
        reason = "Maximum COD limit is not available for this pincode."

    elif amount > max_cod:
        cod_allowed = False
        reason = "Order amount exceeds the maximum COD limit."

    else:
        cod_allowed = True
        reason = None

    response = {
        "pincode": pincode,
        "city": record["city"],
        "is_serviceable": is_serviceable,
        "cod_allowed": cod_allowed,
        "cod_amount": json_number(amount),
        "max_cod": json_number(max_cod),
        "reason": reason
    }

    return jsonify(response)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
