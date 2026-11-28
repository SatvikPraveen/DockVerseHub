# File Location: labs/lab_05_microservices_demo/user-service/telemetry.py

"""Prometheus metrics and OpenTelemetry tracing for the user service."""

import os
import time

from flask import Response, g, request
from prometheus_client import (
    CONTENT_TYPE_LATEST,
    REGISTRY,
    CollectorRegistry,
    Counter,
    Histogram,
    generate_latest,
    multiprocess,
)

REQUESTS = Counter(
    'http_requests_total', 'HTTP requests handled', ['method', 'endpoint', 'status']
)
LATENCY = Histogram(
    'http_request_duration_seconds', 'HTTP request latency in seconds', ['method', 'endpoint']
)


def setup_tracing():
    """Export spans over OTLP/HTTP when OTEL_EXPORTER_OTLP_ENDPOINT is set.

    Must run before the Flask app and SQLAlchemy engine are created, so the
    instrumentations can hook into them. The SDK reads OTEL_SERVICE_NAME and
    OTEL_EXPORTER_OTLP_ENDPOINT from the environment.
    """
    if not os.getenv('OTEL_EXPORTER_OTLP_ENDPOINT'):
        return
    from opentelemetry import trace
    from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
    from opentelemetry.instrumentation.redis import RedisInstrumentor
    from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
    from opentelemetry.sdk.resources import Resource
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor

    provider = TracerProvider(resource=Resource.create())
    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
    trace.set_tracer_provider(provider)
    SQLAlchemyInstrumentor().instrument()
    RedisInstrumentor().instrument()


def instrument_app(app):
    """Add request metrics, a /metrics endpoint and Flask tracing."""
    if os.getenv('OTEL_EXPORTER_OTLP_ENDPOINT'):
        from opentelemetry.instrumentation.flask import FlaskInstrumentor

        FlaskInstrumentor().instrument_app(app, excluded_urls='health,metrics')

    @app.before_request
    def _start_timer():
        g._request_start = time.perf_counter()

    @app.after_request
    def _record(response):
        if request.path != '/metrics':
            endpoint = request.url_rule.rule if request.url_rule else 'unmatched'
            LATENCY.labels(request.method, endpoint).observe(
                time.perf_counter() - g.get('_request_start', time.perf_counter())
            )
            REQUESTS.labels(request.method, endpoint, response.status_code).inc()
        return response

    @app.route('/metrics')
    def metrics():
        # Under gunicorn each worker is a process; PROMETHEUS_MULTIPROC_DIR
        # makes prometheus_client aggregate them (see gunicorn.conf.py).
        if os.getenv('PROMETHEUS_MULTIPROC_DIR'):
            registry = CollectorRegistry()
            multiprocess.MultiProcessCollector(registry)
        else:
            registry = REGISTRY
        return Response(generate_latest(registry), mimetype=CONTENT_TYPE_LATEST)
