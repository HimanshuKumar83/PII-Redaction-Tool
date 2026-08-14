import argparse
import logging
from pathlib import Path

from .config import DEFAULT_INPUT, DEFAULT_OUTPUT, OUTPUT_DIR, MAPPING_STORE
from .utils.logging_utils import setup_logging
from .document.docx_reader import DocxReader
from .detectors.pii_detector import PIIDetector
from .anonymizer.mapping_store import MappingStore
from .anonymizer.replacement_generator import ReplacementGenerator
from .document.docx_writer import DocxWriter
from .evaluation.evaluator import Evaluator


def run_pipeline(input_path, output_path, evaluate=False, debug=False):
    setup_logging(debug=debug)
    logger = logging.getLogger(__name__)

    input_path = Path(input_path)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    logger.info("Starting PII redaction pipeline")

    reader = DocxReader(str(input_path))
    doc = reader.load()
    texts = reader.extract_text_blocks(doc)

    detector = PIIDetector()
    all_entities = detector.detect_many(texts)

    mapping = MappingStore()
    generator = ReplacementGenerator(mapping)
    replacements = generator.generate_for_entities(all_entities)
    try:
        mapping.save(str(output_path.parent / "mapping_store.json"))
    except Exception:
        logger.warning("Failed to save mapping store")

    writer = DocxWriter(doc)
    writer.apply_replacements(replacements)
    writer.save(str(output_path))

    logger.info("Redacted document written to %s", output_path)

    report = None
    if evaluate:
        evaluator = Evaluator()
        report = evaluator.run(str(output_path))
        logger.info("Evaluation complete. Report at: %s", report)

    return {
        "input_path": str(input_path),
        "output_path": str(output_path),
        "report_path": str(report) if report else None,
    }


def main():
    parser = argparse.ArgumentParser("PII Redaction Tool")
    parser.add_argument("--input", default=str(DEFAULT_INPUT))
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT))
    parser.add_argument("--evaluate", action="store_true")
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args()

    run_pipeline(args.input, args.output, evaluate=args.evaluate, debug=args.debug)


if __name__ == "__main__":
    main()
