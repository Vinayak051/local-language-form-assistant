from nlp.pipeline import FormPipeline
import logging

logger = logging.getLogger(__name__)
pipeline = FormPipeline()

def process_text(text: str):
    try:
        return pipeline.process(text)
    except Exception as e:
        logger.error(f"Pipeline error: {str(e)}")
        raise