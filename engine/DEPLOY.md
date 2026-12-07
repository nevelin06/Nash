# Research backend
Run python engine/server.py locally, then GET http://127.0.0.1:8080/research. Or build with docker build -t nash-research . and run docker run --rm -p 127.0.0.1:8080:8080 nash-research.
Polls public DEX Screener search every 30 seconds. No exchange timestamps, verified costs or contract checks are available, so all observations abstain. No orders or wallet access. Container is deployment-ready source, not a deployed service. Do not expose publicly without authentication, TLS and rate limiting. Mobile integration pending.
