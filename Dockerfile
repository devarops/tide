FROM python:latest

WORKDIR /workdir
ENV PYTHONPATH=/workdir
RUN pip install fastapi
