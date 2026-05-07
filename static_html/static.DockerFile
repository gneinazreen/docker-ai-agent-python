#declare what image to use

FROM python:latest
WORKDIR /app
# COPY local_folder container_folder
# RUN mkdir -p /static_folder
# COPY ./static_html /app
COPY ./src ./app/abc/123
# RUN echo "Hello World" > index.html
#docker build -f DockerFile -t pyapp .
#docker run -it pyapp

#docker build -f DockerFile -t codingforentrepreneurs/ai-py-app-test:latest .
# docker tag ai-py-app-test rabbitcarrots/ai-py-app-test:latest

#python -m http.server 8000
# docker run -it -p 3000:8000 pyapp
CMD ["python", "-m", "http.server", "8000"]