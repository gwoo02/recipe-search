# Python 3.9을 공식 이미지로 사용
FROM python:3.9-slim

# 작업 디렉터리 설정
WORKDIR /app

# requirements.txt를 먼저 복사하여 종속성 캐싱 활용
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 애플리케이션 소스 코드 복사
COPY ./app .

# Flask 애플리케이션 실행
CMD ["flask", "run", "--host=0.0.0.0"]
