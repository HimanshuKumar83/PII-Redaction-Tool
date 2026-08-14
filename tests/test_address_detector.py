from src.detectors.address_detector import AddressDetector


def test_address_pin_detection():
    det = AddressDetector()
    text = "Registered Office: Building Block A 1st and 2nd floor Near Akurdi Railway Station Akurdi, Pune – 411 044 Maharashtra, India"
    ents = det.detect(text)
    assert any(e.entity_type == 'ADDRESS' for e in ents)


def test_street_pattern():
    det = AddressDetector()
    text = "Plot No. F-223, Near Some Street Road, Baner, Pune 411045"
    ents = det.detect(text)
    assert any(e.entity_type == 'ADDRESS' for e in ents)
