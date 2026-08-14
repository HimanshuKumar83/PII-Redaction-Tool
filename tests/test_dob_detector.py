from src.detectors.regex_detector import RegexDetector


def test_dob_detection_slash_date():
    rd = RegexDetector()
    text = "Employee (Born: 12/05/1980) is listed"
    ents = rd.detect(text)
    assert any(e.entity_type == 'DATE_OF_BIRTH' for e in ents)


def test_dob_detection_text_date():
    rd = RegexDetector()
    text = "Born on May 12, 1980, the applicant..."
    ents = rd.detect(text)
    assert any(e.entity_type == 'DATE_OF_BIRTH' for e in ents)
