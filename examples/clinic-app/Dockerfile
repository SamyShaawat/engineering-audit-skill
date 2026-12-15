FROM python:latest
COPY . /app
WORKDIR /app
ARG PAYMENTS_KEY
ENV PAYMENTS_KEY=$PAYMENTS_KEY
RUN pip install -r requirements.txt
CMD flask run --host 0.0.0.0
