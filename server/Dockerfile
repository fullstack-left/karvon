FROM python:3.12-slim
RUN pip install --no-cache-dir websockets==15.0.1
COPY vositachi.py /vositachi.py
USER nobody
ENV PORT=8080
EXPOSE 8080
CMD ["python3", "/vositachi.py"]
