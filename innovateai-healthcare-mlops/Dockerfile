FROM python:3.12-slim AS train
WORKDIR /app
COPY model.py test_lab.py server.py ./
RUN python model.py && python -m unittest -v

FROM python:3.12-slim
WORKDIR /app
COPY --from=train /app/model.json /app/report.json /app/model.py /app/server.py ./
ENV BIND=0.0.0.0 PYTHONDONTWRITEBYTECODE=1
USER 10001:10001
EXPOSE 8080
CMD ["python", "server.py"]
