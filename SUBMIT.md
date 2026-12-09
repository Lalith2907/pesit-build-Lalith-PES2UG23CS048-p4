# P4 – Pincode Serviceability API

## 1. How to run

Install the dependencies:

```bash
pip install -r requirements.txt
```

Start the application:

```bash
python app.py
```

**Public API URL:**

https://pesit-build-lalith-pes2ug23cs048-p4.onrender.com/serviceability


## 2. Assumptions I made

- Pincodes must contain exactly six digits and are treated as strings.
- Pincodes not present in the CSV are treated as unserviceable.
- Serviceability is checked before COD eligibility. COD is automatically rejected for unserviceable pincodes.
- COD is allowed only when the CSV permits it and the requested amount does not exceed the maximum COD limit.
- An order amount equal to the maximum COD limit is accepted.
- Duplicate pincodes are handled conservatively. All records must indicate serviceability and COD eligibility.
- For duplicate records, the lowest maximum COD limit is considered.
- If any duplicate record has a missing COD limit, COD is disabled for that pincode.
- Invalid pincodes, missing COD amounts and negative COD amounts are rejected with appropriate validation errors.

## 3. One thing the AI got wrong and how I caught it

The AI initially suggested using a straightforward pincode-to-record lookup. While reviewing the dataset, I found that pincode `411001` appears more than once with conflicting COD eligibility values. A simple lookup could silently select one of the records and produce an incorrect result. I verified the duplicate entries in the CSV and implemented grouped record handling with a conservative COD eligibility rule.

## 4. One bug I hit and how I fixed it

The duplicate pincode records exposed a data-handling issue: using a single record for a pincode could make the COD decision dependent on which row was processed last. I fixed this by grouping records by pincode, requiring all duplicate records to permit COD, and applying the lowest available COD limit. I verified the fix using pincode `411001`, which correctly returns serviceable but COD-disabled.

## 5. What I would do with more time

- Introduce more comprehensive CSV schema validation, including row-level error reporting and handling of malformed records.
- Add integration tests for conflicting records, missing values, boundary amounts and unexpected input formats.
- Add structured logging to record serviceability decisions and reasons for COD rejection.
- Introduce API documentation using OpenAPI/Swagger.
- Add a CI pipeline using GitHub Actions to run tests automatically before deployment and monitor deployment health.