# (1)
FROM python:3.14-slim

# (2)
WORKDIR /code

# (3)
RUN pip install --no-cache-dir "fastapi[standard]" "httpx"

# (4)
COPY ./main.py /code/main.py

# (5)
EXPOSE 80

# (6)
CMD ["fastapi", "run", "main.py", "--port", "80"]