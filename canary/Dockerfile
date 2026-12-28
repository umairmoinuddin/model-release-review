FROM python:3.12-slim
RUN pip install --no-cache-dir --only-binary=:all: "PyJWT[crypto]==2.15.1"
ARG VERSION
RUN echo "$VERSION" > /version
WORKDIR /app
COPY service.py weights.json probe.py ./
USER 65532
CMD ["python","-B","service.py"]
