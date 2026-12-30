from ai_engine.bill_parser.text_parser import parse
from ai_engine.verification.total_verifier import verify

def test_correct_bill():
    b = parse("Rice 2 60.00 120.00\nGST 6.00\nTotal 126.00")
    assert verify(b)["status"] == "green"

def test_wrong_total():
    assert verify(parse("Rice 2 60.00 120.00\nTotal 150.00"))["status"] == "red"

def test_repeat():
    assert verify(parse("Tea 1 10 10\nTea 1 10 10\nTotal 20"))["status"] == "yellow"

def test_empty():
    assert verify(parse(""))["status"] == "yellow"

def test_two_column_service_bill():
    text = '''SUNRISE PHARMACY
INPATIENT BILL
Bill No.: INV-2026-4595
Bill Dt./Time: 2026-06-12 10:02
Procedure 5,850.00
Pathology 1,500.00
Consultation 4,610.00
Total Bill Amount 11,960.00
Amount Paid 2,23,833.00
Balance 0.00'''
    bill = parse(text)
    assert bill["invoice_number"] == "INV-2026-4595"
    assert bill["grand_total"] == "11960.00"
    assert [item["description"] for item in bill["items"]] == ["Procedure", "Pathology", "Consultation"]
    assert verify(bill)["status"] == "green"


def test_amount_paid_is_not_grand_total():
    bill = parse("SUNRISE PHARMACY\nTotal Bill Amount 11,960.00\nAmount Paid 2,23,833.00")
    assert bill["grand_total"] == "11960.00"
