from src.detectors.regex_detector import RegexDetector


def test_email_detection():
    r = RegexDetector()
    ents = r.detect("Contact: john.doe@example.com")
    assert any(e.entity_type == "EMAIL" for e in ents)


def test_phone_detection_positive():
    r = RegexDetector()
    ents = r.detect("Call me at +91 9876543210")
    assert any(e.entity_type == "PHONE" for e in ents)


def test_ip_detection():
    r = RegexDetector()
    ents = r.detect("Server at 192.168.0.1")
    assert any(e.entity_type == "IP_ADDRESS" for e in ents)


def test_ssn_detection():
    r = RegexDetector()
    ents = r.detect("SSN: 123-45-6789")
    assert any(e.entity_type == "SSN" for e in ents)


def test_credit_card_luhn():
    r = RegexDetector()
    ents = r.detect("Card: 4111 1111 1111 1111")
    assert any(e.entity_type == "CREDIT_CARD" for e in ents)
