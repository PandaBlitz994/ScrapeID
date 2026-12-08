import time
import pandas as pd
import requests

sheet_id = "1fR3-8VQmikeA39LMENfC5cOCBTGUKdDklsdRatUk_qQ"
csv_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid=0"

df = pd.read_csv(csv_url)

headers = {"Accept": "application/json"}

for index, row in df.iterrows():
  orcid_id = str(row["מספר זיהוי בORCiD"]).strip()

  if not orcid_id or orcid_id == "nan":
    continue

  api_url = f"https://orcid.org/{orcid_id}/record"

  try:
    response = requests.get(api_url, headers=headers, timeout=10)
    response.raise_for_status()
    data = response.json()

    person = data.get("person", {})
    name_data = person.get("name", {})
    given_names = (name_data.get("given-names") or {}).get("value", "")
    family_name = (name_data.get("family-name") or {}).get("value", "")
    full_name = f"{given_names} {family_name}".strip()

    emails = person.get("emails", {}).get("email", [])
    email_str = ", ".join([e.get("email") for e in emails if e.get("email")])

    bio = (person.get("biography") or {}).get("content", "")

    if not bio:
      employments = (
          data.get("activities-summary", {})
          .get("employments", {})
          .get("affiliation-group", [])
      )
      if employments:
        summary = employments[0].get("summaries", [{}])[0].get(
            "employment-summary", {}
        )
        org_name = summary.get("organization", {}).get("name", "")
        role = summary.get("role-title", "")
        bio = f"{role} at {org_name}".strip(" at ")

    df.at[index, "שם המומחה"] = full_name
    df.at[index, "כתובת email"] = email_str if email_str else "לא ציבורי"
    df.at[index, "פירוט קצר על המומחה"] = bio

    print(f"[{index+1}] הצליח: {orcid_id} -> {full_name}")

  except Exception as e:
    print(f"[{index+1}] שגיאה עבור {orcid_id}: {e}")

  time.sleep(0.3)

df.to_excel("orcid_experts_filled.xlsx", index=False)
print("הסתיים! הקובץ נשמר בשם orcid_experts_filled.xlsx")