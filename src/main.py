
document_text = """
Annual leave lasts 14 days.
Sick leave requires a medical report.
The internship lasts 30 working days.
"""

question = "How many days does annual leave last?"

if "annual leave" in question.lower():
    print("Relevant information found:")
    print("Annual leave lasts 14 days.")
else:
    print("No relevant information found.")
