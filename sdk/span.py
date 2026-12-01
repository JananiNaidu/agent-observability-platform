import uuid
import time


class Span:
    def __init__(self, name, parent_span_id=None, trace_id=None):
        self.trace_id = trace_id or str(uuid.uuid4())
        self.span_id = str(uuid.uuid4())
        self.parent_span_id = parent_span_id
        self.name = name
        self.start_time = time.time()
        self.end_time = None
        self.input = None
        self.output = None
        self.metadata = {}
        self.status = "running"
        self.error_message = None

    def set_input(self, data):
        self.input = data

    def set_output(self, data):
        self.output = data

    def set_metadata(self, key, value):
        self.metadata[key] = value

    def end(self, status="success", error_message=None):
        self.end_time = time.time()
        self.status = status
        self.error_message = error_message

    def to_dict(self):
        return {
            "trace_id": self.trace_id,
            "span_id": self.span_id,
            "parent_span_id": self.parent_span_id,
            "name": self.name,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "input": self.input,
            "output": self.output,
            "metadata": self.metadata,
            "status": self.status,
            "error_message": self.error_message,
        }