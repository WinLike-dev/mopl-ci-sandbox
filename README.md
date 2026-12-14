# 모두의 플리 (MOPL) — CI/CD & 협업 자동화 Sandbox

[![CI (main)](https://github.com/WinLike-dev/mopl-ci-sandbox/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/WinLike-dev/mopl-ci-sandbox/actions/workflows/ci.yml)
[![CI (develop)](https://github.com/WinLike-dev/mopl-ci-sandbox/actions/workflows/ci.yml/badge.svg?branch=develop)](https://github.com/WinLike-dev/mopl-ci-sandbox/actions/workflows/ci.yml)
[![Coverage (main)](https://raw.githubusercontent.com/WinLike-dev/mopl-ci-sandbox/badges/coverage-main.svg)](https://github.com/WinLike-dev/mopl-ci-sandbox/actions/workflows/ci.yml)
[![Coverage (develop)](https://raw.githubusercontent.com/WinLike-dev/mopl-ci-sandbox/badges/coverage-develop.svg)](https://github.com/WinLike-dev/mopl-ci-sandbox/actions/workflows/ci.yml)

> 팀 저장소(`dev-project-lab/sb14-mopl-teamRe-Fortune`)에 이식할 때는 위 배지 URL의 `WinLike-dev/mopl-ci-sandbox`를 `dev-project-lab/sb14-mopl-teamRe-Fortune`으로 교체하면 됩니다.

---

## 로컬 개발 환경 시작

### 1. 환경변수 준비
```bash
cp .env.example .env
```

### 2. 애플리케이션 실행 (Docker Compose 자동 실행)
`local` 프로필 실행 시 `spring-boot-docker-compose`가 `docker-compose.yml`의 PostgreSQL과 Redis를 자동으로 기동합니다.
```bash
./gradlew bootRun
```
수동으로 DB·Redis만 먼저 띄우려면:
```bash
docker compose up -d
```

### 3. 테스트 및 코드 스타일 검사
테스트(`test` 프로필)는 H2(PostgreSQL 호환 모드)로 동작하므로 Docker 없이 빠르게 실행됩니다.
```bash
./gradlew checkstyleMain checkstyleTest test jacocoTestReport
```
- Checkstyle 리포트: `build/reports/checkstyle/main.html`
- JaCoCo 커버리지 리포트: `build/reports/jacoco/test/html/index.html` (목표 80%)

---

## 협업 규칙

- **브랜치 전략**: `feat|fix|refactor|test|docs|chore/{이슈번호}-{요약}` → `develop` → `main`
- **커밋 메시지**: `Gitmoji타입(scope): 설명` (예: `✨feat: 로그인 API 추가`)
- **IDE 포매터**: `config/checkstyle/intellij-formatter.xml` 적용 권장 (`.editorconfig` 자동 인식)

- **�귣ġ ��ȣ**: \main\��\develop\ ���� Ǫ�á����� ����, PR �� �ʼ� CI üũ ��� �� ����
