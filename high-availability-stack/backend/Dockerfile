FROM python:3.11-alpine

WORKDIR /app

RUN echo "from http.server import BaseHTTPRequestHandler, HTTPServer" > app.py && \
    echo "import os" >> app.py && \
    echo "class Handler(BaseHTTPRequestHandler):" >> app.py && \
    echo "    def do_GET(self):" >> app.py && \
    echo "        self.send_response(200)" >> app.py && \
    echo "        self.end_headers()" >> app.py && \
    echo "        self.wfile.write(f'Served by container: {os.uname()[1]}'.encode())" >> app.py && \
    echo "server = HTTPServer(('0.0.0.0', 8000), Handler)" >> app.py && \
    echo "server.serve_forever()" >> app.py

EXPOSE 8000

CMD ["python", "app.py"]