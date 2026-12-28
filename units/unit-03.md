# Unit 03: 접근통제 모델(DAC/MAC/RBAC, BLP/Biba) & 인증(SSO/Kerberos/OAuth/SAML)

> **소요 시간:** 35분 | **출제 빈도:** ★★★★☆ | **실무자 주의도:** 높음

## 1. 핵심 요약 & 채점 키워드

### ① 접근통제 정책 3대 모델 (DAC / MAC / RBAC)
| 모델 | 영문명 | 접근 결정 기준 | 특징 및 예시 |
| :--- | :--- | :--- | :--- |
| **DAC** | 임의적 접근통제 (Discretionary AC) | **신원(Identity)** 및 소유자 권한 | 객체 소유자가 다른 주체에게 권한 부여·회수 가능. 유닉스/리눅스 파일 권한(`chmod`), SQL `GRANT`/`REVOKE`, **ACL(접근 제어 목록)** |
| **MAC** | 강제적 접근통제 (Mandatory AC) | **보안 등급(Label)** 비교 | 중앙 관리자가 주체(허가 등급)와 객체(기밀 등급)에 레이블 강제 부여. 소유자도 임의 변경 불가. 군사·국방, **SELinux** |
| **RBAC** | 역할 기반 접근통제 (Role-Based AC) | **역할(Role)** | 주체 → 역할 → 권한 매핑. 직무 분리(SoD), 최소 권한 원칙 구현 용이. 조직 규모가 클 때 관리 효율 극대화 |

### ② 보안 모델 (BLP vs Biba vs Clark-Wilson vs Brewer-Nash)
| 모델 | 핵심 보호 목표 | 핵심 규칙 (영문/국문 암기 필수) | 요약 암기법 |
| :--- | :--- | :--- | :--- |
| **벨-라파듈라 (BLP)** | **기밀성 (Confidentiality)** | ① **No Read Up** (Simple Security Property): 상위 등급 읽기 금지<br>② **No Write Down** (*-Property): 하위 등급 쓰기 금지 | **"기밀성 = 위로 못 읽고(NRU), 아래로 못 쓴다(NWD)"** (기밀 유출 방지) |
| **비바 (Biba)** | **무결성 (Integrity)** | ① **No Read Down** (Simple Integrity): 하위 등급 읽기 금지<br>② **No Write Up** (*-Integrity): 상위 등급 쓰기 금지 | **"무결성 = 아래 거 못 읽고(NRD), 위로 못 쓴다(NWU)"** (오염 방지, BLP의 정반대!) |
| **클락-윌슨 (Clark-Wilson)** | **상업적 무결성** | 주체는 객체를 직접 접근 불가, **Well-Formed Transaction(잘 정의된 트랜잭션)**과 **직무 분리(SoD)**를 통해서만 접근 | 금융/상업 무결성 |
| **만리장성 (Brewer-Nash / Chinese Wall)** | **이해충돌 방지** | 동일 이해충돌 그룹 내 한 회사의 정보에 접근하면, 경쟁사 정보 접근 차단 | 컨설팅/법무/금융 |

### ③ 인증(Authentication) & 인가(Authorization) & AAA
- **인증 수단 4요소**: 지식 기반(비밀번호, PIN), 소유 기반(OTP, 스마트카드), 생체 기반(지문, 홍채), 위치/행위 기반(GPS, 타이핑 패턴). 2가지 이상 조합 시 **MFA(다중 요소 인증)**.
- **AAA 프레임워크**: **Authentication(인증)** → **Authorization(인가/권한 부여)** → **Accounting(계정 관리/감사·과금 기록)**.

### ④ 통합 인증 및 위임 프로토콜 (SSO / Kerberos / OAuth / SAML)
| 프로토콜/기술 | 핵심 키워드 | 동작 원리 및 특징 |
| :--- | :--- | :--- |
| **SSO** | Single Sign-On | 한 번의 로그인으로 연결된 여러 시스템에 재인증 없이 접근 (인증 서버/티켓/토큰 활용) |
| **Kerberos** | **KDC (AS + TGS)**, **TGT**, 대칭키(티켓 기반) | 중앙 **KDC**(키 분배 센터)가 `AS`(인증 서버: TGT 발급)와 `TGS`(티켓 부여 서버: 서비스 티켓 발급)로 구성. 비밀번호를 네트워크에 평문 전송하지 않음 |
| **OAuth 2.0** | **인가(Authorization)** 위임, **Access Token**, JSON | 사용자가 비밀번호를 제3자 앱에 넘기지 않고 리소스 접근 권한만 위임. 4대 주체: `Resource Owner`, `Client`, `Authorization Server`, `Resource Server` |
| **SAML** | **XML** 기반, **IdP / SP**, 기업용 SSO | 인증·인가 정보를 **XML** 문서(Assertion)로 교환. `IdP(Identity Provider)`가 인증 후 `SP(Service Provider)`에 전달 |
| **OIDC** | OpenID Connect, **ID Token (JWT)** | OAuth 2.0 위에 **인증(Authentication)** 계층을 추가한 프로토콜 |

## 2. 실무자 낚시/오답 포인트

- **BLP와 Biba의 규칙 방향 혼동 (가장 많이 틀리는 포인트)**:
  - BLP(기밀성): 기밀이 아래로 새면 안 되므로 **No Write Down**, 내 등급보다 높은 기밀을 보면 안 되므로 **No Read Up**.
  - Biba(무결성): 신뢰도 낮은(하위) 데이터를 읽으면 내가 오염되므로 **No Read Down**, 내가 신뢰도 높은(상위) 데이터에 쓰면 상위가 오염되므로 **No Write Up**.
- **OAuth 2.0은 "인증"이 아니라 "인가(Authorization)" 프레임워크**: 정처기에서 "제3자 애플리케이션에 비밀번호를 공유하지 않고 리소스 접근 권한을 위임(인가)하는 개방형 표준"이 나오면 `OAuth`다.
- **SAML vs OAuth 포맷 구분**: `XML` 기반 + `IdP`/`SP` + `Assertion` 키워드가 보이면 무조건 **SAML**, `JSON`/`REST` + `Access Token` + 권한 위임이면 **OAuth**.
- **Kerberos의 암호화 방식**: Kerberos는 공개키가 아닌 **대칭키 암호화** 기반 티켓 인증 프로토콜이다.
- **DAC vs MAC**: SQL의 `GRANT`/`REVOKE`나 리눅스 `chmod`는 소유자가 권한을 바꾸므로 **DAC**다. 반면 **보안 레이블(1급 비밀, 대외비 등)**로 시스템이 강제하면 **MAC**다.

## 3. 확인 문제 (3문항)

**Q1. [단답형]** 다음 접근통제 보안 모델의 명칭과 핵심 보호 목표(기밀성/무결성 중 택 1)를 쓰시오.
- (가) 상위 등급의 객체를 읽을 수 없고(`No Read Up`), 하위 등급의 객체에 쓸 수 없는(`No Write Down`) 강제적 접근통제 모델
- (나) 하위 등급의 객체를 읽을 수 없고(`No Read Down`), 상위 등급의 객체에 쓸 수 없는(`No Write Up`) 모델

**Q2. [단답형]** 다음 설명에 해당하는 인증/인가 기술을 쓰시오.
- (가) 중앙의 키 분배 센터(KDC)가 인증 서버(AS)와 티켓 부여 서버(TGS)로 나뉘어 대칭키 기반의 티켓(TGT 등)을 발급해 인증을 수행하는 프로토콜
- (나) XML 기반으로 IdP(Identity Provider)와 SP(Service Provider) 간에 인증 및 인가 데이터(Assertion)를 교환하는 기업용 SSO 표준

**Q3. [단답형]** 네트워크 접근 제어 및 보안 관리 프레임워크인 **AAA**의 세 가지 구성 요소(영문 또는 국문)를 순서대로 쓰시오.

## 4. 정답 및 해설

- **Q1 정답**: (가) `벨-라파듈라(Bell-LaPadula, BLP)` / `기밀성` | (나) `비바(Biba)` / `무결성`
  - **해설**: BLP는 군사적 기밀 유출 방지(NRU, NWD), Biba는 데이터 오염 방지(NRD, NWU).
- **Q2 정답**: (가) `커버로스(Kerberos)` / (나) `SAML`
  - **해설**: KDC(AS/TGS) + TGT + 대칭키 = `Kerberos`, XML + IdP/SP = `SAML`.
- **Q3 정답**: `Authentication(인증)`, `Authorization(인가/권한 부여)`, `Accounting(계정 관리/과금·감사)`
  - **해설**: 신원 확인(Authentication) → 권한 검증(Authorization) → 사용 내역 기록(Accounting).

## 5. 플래시카드 키워드 (JSON)

```json
[
  {"q": "객체 소유자가 신원에 따라 권한을 부여·회수하는 접근통제 vs 보안 등급(레이블)으로 중앙 강제하는 접근통제", "a": "DAC (임의적 접근통제) vs MAC (강제적 접근통제)"},
  {"q": "기밀성 보장을 위해 No Read Up, No Write Down 규칙을 적용하는 보안 모델", "a": "벨-라파듈라 (Bell-LaPadula, BLP) 모델"},
  {"q": "무결성 보장을 위해 No Read Down, No Write Up 규칙을 적용하는 보안 모델", "a": "비바 (Biba) 모델"},
  {"q": "KDC(AS, TGS)를 이용해 대칭키 기반 티켓(TGT)으로 인증을 수행하는 프로토콜", "a": "커버로스 (Kerberos)"},
  {"q": "비밀번호를 공유하지 않고 Access Token으로 제3자 앱에 리소스 접근 권한을 위임(인가)하는 표준", "a": "OAuth (OAuth 2.0)"},
  {"q": "XML 기반으로 IdP와 SP 간 인증·인가 정보(Assertion)를 교환하는 SSO 표준", "a": "SAML (Security Assertion Markup Language)"}
]
```
