# 갤럭시에서 유튜브 업로드 권한 연결하는 방법

아직 자동 게시 기능은 켜지지 않았습니다. 이 안내는 **계정 소유자가 직접 승인해야 하는 과정**입니다.

## 1. 구글 클라우드
1. 갤럭시 크롬에서 https://console.cloud.google.com 열기
2. 유튜브 Jinjin86 채널을 관리하는 구글 계정으로 로그인
3. 새 프로젝트 만들기 (예: Jinjin86-Shorts)
4. API 및 서비스 → 라이브러리 → YouTube Data API v3 → 사용
5. Google Auth Platform → 브랜딩 / 대상 → 앱 설정
   - 이용 가능하다면 **Personal** 모드는 개인용 장기 토큰 관리에 유리할 수 있습니다. 계정과 정책에 따라 제공되지 않을 수 있습니다.
   - External + Testing으로 설정하면 YouTube 업로드 범위의 **새로고침 토큰이 7일 후 만료될 수 있습니다.** 자동화를 장기 운영할 때 주의하세요.
6. 클라이언트 → OAuth 클라이언트 생성
   - Google OAuth 2.0 Playground 사용 시 Web application을 선택하고 승인된 리디렉션 URI에 https://developers.google.com/oauthplayground 추가
7. 발급된 Client ID / Client Secret을 **이 저장소의 코드 파일이나 채팅에 공개하지 마세요.**

## 2. 갤럭시에서 OAuth 승인
1. https://developers.google.com/oauthplayground 접속
2. 설정(톱니바퀴)에서 **Use your own OAuth credentials** 선택
3. 발급받은 Client ID / Client Secret을 입력
4. YouTube Data API v3 업로드 범위:
   https://www.googleapis.com/auth/youtube.upload
5. Authorize APIs → 유튜브 채널을 관리하는 계정으로 로그인 및 권한 승인
6. Exchange authorization code for tokens를 눌러 Refresh token 생성
7. 토큰을 채팅이나 저장소 파일에 입력하지 않고, **GitHub Actions Secrets에만 저장**하세요.

## 3. GitHub Secrets
주소: https://github.com/seniorcareno1-star/Jinjin/settings/secrets/actions

각각 'New repository secret'으로 다음 세 항목 저장
- YOUTUBE_CLIENT_ID
- YOUTUBE_CLIENT_SECRET
- YOUTUBE_REFRESH_TOKEN

**저장소는 현재 Public입니다. 인증을 추가하기 전에 비공개(Private) 전환을 권장합니다.**
주소: https://github.com/seniorcareno1-star/Jinjin/settings

## 4. 유튜브 업로드를 켜는 조건
- 먼저 테스트 영상이 이미지, 내레이션, 자막 모두 정확하게 나오고 중복 업로드가 없을 것
- 매일 새로운 대본 및 이미지 공급이 작동할 것
- OAuth 동작과 업로드된 동영상의 privacyStatus='unlisted'를 직접 확인할 것
- 자동 업로드를 시작하도록 사용자가 명시적으로 승인할 것

**중요:** 이 프로젝트에 등록된 `upload_youtube.py`는 아직 GitHub Actions에서 실행되지 않습니다. 비밀번호·액세스 토큰·Refresh token은 나에게 보내지 않아도 됩니다.
