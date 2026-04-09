from pydantic import BaseModel


class IngestRequest(BaseModel):
    use_samples: bool = False


class IngestResponse(BaseModel):
    indexed_files: int
    chunk_count: int
    skipped_files: list[str]
