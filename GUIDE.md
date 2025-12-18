# Docker를 이용한 레시피 검색 애플리케이션 배포 가이드

이 문서는 Ubuntu 서버 환경에서 Docker 및 Docker Compose를 사용하여 레시피 검색 애플리케이션을 빌드하고 실행하는 방법을 안내합니다.

## 1. 개요

이 프로젝트는 다음과 같은 서비스로 구성됩니다.

- **Web (Flask App)**: 사용자가 레시피를 검색할 수 있는 웹 인터페이스를 제공하는 Python 기반의 Flask 애플리케이션입니다.
- **Elasticsearch**: 레시피 데이터를 저장하고 검색 기능을 제공하는 검색 엔진입니다. 한국어 형태소 분석을 위해 `nori` 플러그인이 함께 설치됩니다.

이 서비스들은 `docker-compose.yml` 파일을 통해 한 번에 관리됩니다.

## 2. 사전 요구사항

배포를 진행하기 전에 Ubuntu 서버에 다음 프로그램들이 설치되어 있어야 합니다.

- `git`
- `docker`
- `docker-compose`

### 설치 명령어 (Ubuntu)
```bash
# Ubuntu 패키지 리스트 및 시스템 업데이트
sudo apt-get update && sudo apt-get upgrade -y

# 필수 패키지 및 Git 설치
sudo apt-get install -y git apt-transport-https ca-certificates curl software-properties-common

# Docker 공식 GPG 키 추가
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# Docker stable 레포지토리 설정
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Docker Engine 설치
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io

# Docker Compose 설치 (최신 버전 확인 및 설치)
COMPOSE_VERSION=$(curl -s https://api.github.com/repos/docker/compose/releases/latest | grep 'tag_name' | cut -d\" -f4)
sudo curl -L "https://github.com/docker/compose/releases/download/${COMPOSE_VERSION}/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# 설치 확인
git --version
docker --version
docker-compose --version
```

## 3. 설치 및 설정

1.  **프로젝트 클론**
    서버에서 git을 이용해 프로젝트 소스 코드를 내려받습니다.
    ```bash
    git clone <repository_url>
    cd <project_directory>
    ```
    (참고: 이 가이드는 프로젝트 디렉터리 내에 이미 존재하므로, 실제 배포 시에는 위 명령어를 사용하세요.)

2.  **환경변수 설정 (`.env` 파일)**
    모든 설정은 `.env` 파일을 통해 관리됩니다. 제공된 템플릿 파일(`.env.example`)을 복사하여 `.env` 파일을 생성합니다.
    ```bash
    cp .env.example .env
    ```

3.  **`.env` 파일 수정**
    `nano .env` 또는 `vi .env` 명령으로 파일을 열어 내용을 수정합니다.

    -   **`FLASK_SECRET_KEY`**: Flask의 세션 데이터를 암호화하기 위한 키입니다. **프로덕션 환경에서는 반드시 강력한 무작위 값으로 변경해야 합니다.**
        아래 명령어로 새 키를 생성하여 붙여넣으세요.
        ```bash
        # 터미널에서 실행하여 32자의 키 생성
        python3 -c 'import secrets; print(secrets.token_hex(16))'
        ```

    -   **`ELASTICSEARCH_HOST`**: `docker-compose.yml`에 정의된 Elasticsearch 서비스 이름입니다. 보통 `recipe_es`로 유지하면 됩니다.

    -   **`FOOD_API_KEY`**: 식품의약품안전처 공공데이터 API 키입니다. 기본값이 입력되어 있으나, 필요시 자신의 키로 변경할 수 있습니다.

    **예시 `.env` 파일:**
    ```
    # .env
    FLASK_SECRET_KEY="여기에_생성한_강력한_시크릿키를_붙여넣으세요"
    ELASTICSEARCH_HOST="recipe_es"
    FOOD_API_KEY="db5e4c5cb17941508e40"
    ```

4.  **Docker 이미지 빌드**
    `docker-compose.yml` 파일이 있는 프로젝트의 루트 디렉터리에서 아래 명령어를 실행하여 모든 서비스의 Docker 이미지를 빌드합니다.
    ```bash
    docker-compose build
    ```

## 4. 애플리케이션 실행

1.  **컨테이너 실행**
    아래 명령어를 사용하여 모든 서비스를 백그라운드에서 실행합니다.
    ```bash
    docker-compose up -d
    ```

2.  **컨테이너 상태 및 로그 확인**
    ```bash
    docker-compose ps
    docker-compose logs -f web
    ```

## 5. 데이터 가져오기 (필수)

컨테이너를 처음 실행하면 Elasticsearch에 레시피 데이터가 없습니다. `bulk_import_recipes.py` 스크립트를 실행하여 데이터를 가져와야 합니다.
```bash
docker-compose exec web python bulk_import_recipes.py
```
이 스크립트는 `.env` 파일에 설정된 API 키를 사용하여 데이터를 가져옵니다.

## 6. 서비스 확인

모든 컨테이너가 실행되고 데이터 가져오기가 완료되면, 각 서비스에 접속하여 정상 동작을 확인할 수 있습니다. `<Ubuntu-Server-IP>` 부분은 실제 서버의 공인 IP 주소로 변경해주세요.

-   **웹 애플리케이션**: `http://<Ubuntu-Server-IP>`
-   **Elasticsearch API**: 터미널에서 `curl http://<Ubuntu-Server-IP>:9200` 또는 `curl http://localhost:9200` (서버 내에서) 명령으로 확인

## 7. 애플리케이션 종료

```bash
docker-compose down
```
이 명령어는 컨테이너를 중지하고 삭제하지만, Elasticsearch 데이터가 저장된 볼륨(`es_data`)은 보존합니다. 데이터를 완전히 삭제하려면 `docker-compose down -v` 명령을 사용하세요.

