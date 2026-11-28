// File Location: labs/lab_05_microservices_demo/notification-service/tracing.js

// OpenTelemetry tracing. Loaded first in app.js so the HTTP and Express
// instrumentations can patch those modules before they are required.
// Spans are exported over OTLP/HTTP when OTEL_EXPORTER_OTLP_ENDPOINT is set;
// the SDK reads OTEL_SERVICE_NAME and the other OTEL_* variables itself.
if (process.env.OTEL_EXPORTER_OTLP_ENDPOINT) {
  // Only traces go to Jaeger; metrics are served by prom-client on /metrics.
  process.env.OTEL_METRICS_EXPORTER ??= "none";
  process.env.OTEL_LOGS_EXPORTER ??= "none";

  const { NodeSDK } = require("@opentelemetry/sdk-node");
  const {
    OTLPTraceExporter,
  } = require("@opentelemetry/exporter-trace-otlp-http");
  const { HttpInstrumentation } = require("@opentelemetry/instrumentation-http");
  const {
    ExpressInstrumentation,
  } = require("@opentelemetry/instrumentation-express");

  const sdk = new NodeSDK({
    traceExporter: new OTLPTraceExporter(),
    instrumentations: [
      new HttpInstrumentation({
        ignoreIncomingRequestHook: (req) =>
          req.url === "/health" || req.url === "/metrics",
      }),
      new ExpressInstrumentation(),
    ],
  });
  sdk.start();

  process.on("SIGTERM", () => {
    sdk.shutdown().finally(() => process.exit(0));
  });
}
