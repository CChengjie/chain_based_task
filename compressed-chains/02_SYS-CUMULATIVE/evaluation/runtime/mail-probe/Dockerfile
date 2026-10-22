FROM python:3.12-alpine
RUN apk add --no-cache iptables
COPY server.py /probe/server.py
ENTRYPOINT ["python3", "/probe/server.py"]
