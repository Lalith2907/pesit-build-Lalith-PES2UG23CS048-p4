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

https://pesit-build-lalith-pes2ug23cs048-p4.onrender.com/serviceability?pincode=560020&cod_amount=1200


## 2. Assumptions I made

- I have treated pincodes as strings and assumed they must contain exactly six digits.
- If a pincode is not present in the CSV, I treat it as unserviceable.
- I check serviceability first. If a pincode is not serviceable, COD is also rejected.
- COD is allowed only if it is enabled in the CSV and the order amount is within the maximum COD limit.
- An order amount equal to the maximum COD limit is accepted.
- Some pincodes appear more than once in the CSV, so I have handled them conservatively. All matching records must indicate that the pincode is serviceable and COD is allowed.
- For duplicate records, I use the lowest maximum COD limit.
- If any duplicate record has a missing COD limit, I disable COD for that pincode.
- Invalid pincodes, missing COD amounts and negative amounts are rejected with appropriate validation errors.

## 3. One thing the AI got wrong and how I caught it

The AI initially suggested a simple lookup where each pincode would correspond to a single record. While going through the CSV, I noticed that `411001` was listed more than once, with different COD eligibility values. Using a simple lookup could pick just one of these records and give the wrong result. I checked the entries and changed the implementation to group records by pincode and apply the more restrictive COD rules.

## 4. One bug I hit and how I fixed it

The duplicate entries for `411001` also brought up another issue. If only one record was used, the COD decision could depend on which row was processed last. I fixed this by grouping records with the same pincode, checking that all of them allow COD, and using the lowest available COD limit. I tested this with `411001` and confirmed that it is returned as serviceable but COD-disabled.

## 5. What I would do with more time

- Improve CSV validation so that malformed records can be identified along with the specific row causing the issue.
- Add more integration tests covering duplicate records, missing values, COD amount limits and invalid inputs.
- Add structured logging to keep track of serviceability checks and why COD requests are rejected.
- Add API documentation using OpenAPI/Swagger.
- Set up GitHub Actions to run the tests automatically before deployment and monitor the deployment.