import threading
from sdk.span import Span
from sdk.exporter import export_span


class Tracer:
    def __init__(self):
        self._local = threading.local()
        self.finished_spans = []  # in-memory storage for now

    def _get_current_span(self):
        return getattr(self._local, "current_span", None)

    def start_span(self, name):
        parent = self._get_current_span()
        span = Span(
            name=name,
            parent_span_id=parent.span_id if parent else None,
            trace_id=parent.trace_id if parent else None,
        )
        return _SpanContext(self, span)

    def _set_current_span(self, span):
        self._local.current_span = span

    def _finish_span(self, span, previous_span):
        span_dict = span.to_dict()
        self.finished_spans.append(span_dict)
        export_span(span_dict)
        self._local.current_span = previous_span


class _SpanContext:
    def __init__(self, tracer, span):
        self.tracer = tracer
        self.span = span
        self.previous_span = None

    def __enter__(self):
        self.previous_span = self.tracer._get_current_span()
        self.tracer._set_current_span(self.span)
        return self.span

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            self.span.end(status="error", error_message=str(exc_val))
        else:
            self.span.end(status="success")
        self.tracer._finish_span(self.span, self.previous_span)
        return False


tracer = Tracer()