FROM python:3.12-slim
ARG VERSION
RUN echo "$VERSION" > /version
WORKDIR /app
COPY service.py weights.json probe.py ./
USER 65532
CMD ["python","-B","service.py"]
