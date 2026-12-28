# Day 03. 접근통제 모델(DAC/MAC/RBAC, BLP/Biba) 및 인증(SSO/Kerberos/OAuth/SAML)

> **학습 목표:** DAC·MAC·RBAC과 벨-라파듈라(BLP)·비바(Biba) 모델의 규칙을 정확히 구분하고, Kerberos·SSO·OAuth 2.0·SAML의 구조와 채점 키워드를 정리한다.  
> **권장 소요 시간:** 약 40분 (개념 및 필수 예제 20분 + 유제 및 최종 미션 20분)

---

## 1. 핵심 개념 정리 (기본 정석)

### 1-1. 접근통제 3대 모델 (DAC / MAC / RBAC)

**접근통제(Access Control)**는 시스템 자원(**객체, Object**)에 대해 사용자나 프로세스(**주체, Subject**)가 수행할 수 있는 행위(읽기·쓰기·실행 등)를 정책에 따라 허용하거나 제한하는 보안 메커니즘이다.

| 구분 | DAC (임의적 접근통제) | MAC (강제적 접근통제) | RBAC (역할 기반 접근통제) |
| :--- | :--- | :--- | :--- |
| **영문명** | Discretionary Access Control | Mandatory Access Control | Role-Based Access Control |
| **권한 결정 주체** | **객체의 소유자(Owner)** | **중앙 시스템 관리자(보안 정책)** | **중앙 관리자 (직무·역할 단위)** |
| **판별 기준** | 주체의 신원(ID) 및 소속 그룹 | 주체의 **인가 등급**과 객체의 **보안 레이블** 비교 | 주체에게 할당된 **역할(Role)** |
| **구현 기법** | **ACL(접근제어목록)**, Capability List | 보안 등급 체계 (Top Secret, Secret 등) | 사용자 $\leftrightarrow$ 역할 $\leftrightarrow$ 권한 매핑 |
| **장점 / 단점** | 구현 용이·유연함<br>소유자가 임의 위임 가능하여 **트로이목마에 취약** | 매우 높은 보안성 (소유자도 권한 임의 변경 불가)<br>관리 복잡·유연성 저하 | 대규모 조직에서 권한 관리 효율적<br>**최소 권한**, **직무 분리** 원칙 구현 용이 |
| **대표 사례** | UNIX/Linux 파일 권한(`chmod`), Windows NTFS | 군사·국방 기밀 시스템, SELinux | 기업 ERP, 클라우드 IAM 역할 |

> **[필수 예제 1-1]**  
> 다음 설명에 해당하는 접근통제 모델의 영문 약어를 각각 쓰시오.  
> (가) 객체의 소유자가 자신의 판단에 따라 다른 주체에게 접근 권한을 부여하거나 회수하는 방식으로, ACL을 주로 사용한다.  
> (나) 중앙 관리자가 주체와 객체에 보안 등급(레이블)을 강제로 부여하며, 객체의 소유자라 하더라도 권한을 임의로 변경할 수 없다.  
> (다) 사용자에게 직접 권한을 부여하지 않고 직무에 따른 역할(Role)에 권한을 할당한 뒤, 사용자에게 해당 역할을 매핑하는 방식이다.

> **[모범 풀이]**  
> - **(가)** `DAC` (Discretionary Access Control)  
> - **(나)** `MAC` (Mandatory Access Control)  
> - **(다)** `RBAC` (Role-Based Access Control)

---

### 1-2. 보안 정책 모델 (BLP / Biba / Clark-Wilson)

MAC 및 무결성 정책을 수학적 규칙으로 형식화한 보안 모델은 정보처리기사 실기에서 단답형과 규칙 판별 문제로 매우 자주 출제된다.

| 구분 | 벨-라파듈라 (Bell-LaPadula, BLP) | 비바 (Biba) | 클락-윌슨 (Clark-Wilson) |
| :--- | :--- | :--- | :--- |
| **핵심 보안 목표** | **기밀성 (Confidentiality)** | **무결성 (Integrity)** | **상업용 무결성 (Commercial Integrity)** |
| **기반 체계** | 군사 보안 등급 기반 (MAC) | BLP의 규칙을 정반대로 적용 | 상업·금융 트랜잭션 환경 |
| **읽기 규칙** | **No Read Up (NRU)**<br>(단순 보안 규칙, Simple Security)<br>상위 등급 객체 읽기 금지 | **No Read Down (NRD)**<br>(단순 무결성 규칙)<br>하위 등급 객체 읽기 금지 | 주체는 직접 데이터(CDI)에 접근 불가 |
| **쓰기 규칙** | **No Write Down (NWD)**<br>($\ast$-속성, Star Property)<br>하위 등급 객체 쓰기 금지 | **No Write Up (NWU)**<br>($\ast$-무결성 속성)<br>상위 등급 객체 쓰기 금지 | 반드시 검증된 **변환 프로시저(TP)**를 통해서만 접근 가능 |
| **직관적 의미** | 기밀 정보가 **아래로 유출**되는 것을 차단 | 신뢰할 수 없는 데이터가 **위로 오염**되는 것을 차단 | **직무 분리(Separation of Duty)** 및 잘 형성된 트랜잭션 보장 |

**암기 요령:**
- **BLP(기밀성):** 비밀은 아래로 새면 안 된다 $\rightarrow$ **위에서 읽지 말고(NRU), 아래로 쓰지 마라(NWD)**.
- **Biba(무결성):** 오염된 낮은 데이터는 위로 올라가면 안 된다 $\rightarrow$ **아래서 읽지 말고(NRD), 위로 쓰지 마라(NWU)**.

> **[필수 예제 1-2]**  
> 보안 등급이 `Top Secret > Secret > Unclassified` 순으로 정의된 시스템이 있다. `Secret` 등급의 주체 $S$가 `Unclassified` 등급의 객체 $O$에 **쓰기(Write)** 작업을 요청했다.  
> (1) **벨-라파듈라(BLP) 모델**을 적용할 때 이 요청은 허용되는가, 거부되는가? 그 근거 규칙 명칭을 함께 쓰시오.  
> (2) **비바(Biba) 모델**을 적용할 때 이 요청은 허용되는가, 거부되는가?

> **[모범 풀이]**  
> - **(1) BLP 모델:** **거부(Deny)**된다. 높은 등급(`Secret`)의 주체가 낮은 등급(`Unclassified`)의 객체에 쓰는 행위는 기밀 유출 위험이 있으므로 **`No Write Down` ($\ast$-속성, Star Property)** 규칙에 위배된다.  
> - **(2) Biba 모델:** **허용(Allow)**된다. Biba 모델은 높은 무결성(`Secret`) 주체가 낮은 무결성(`Unclassified`) 객체에 쓰는 것(Write Down)은 허용하고, 낮은 등급이 높은 등급에 쓰는 것(`No Write Up`)만 금지한다.

---

### 1-3. 인증(Authentication)·AAA·SSO 및 Kerberos

**1) AAA 프레임워크와 인증 3요소**
- **인증 (Authentication):** 주체가 자신이 주장하는 대상이 맞는지 신원을 확인하는 과정.
- **인가 (Authorization):** 인증된 주체에게 어떤 자원에 대한 어떤 권한을 허용할지 결정하는 과정.
- **계정관리/감사 (Accounting):** 주체의 자원 사용 내역을 기록·추적(로깅)하는 과정.
- **다중 요소 인증(MFA):** 아래 3요소 중 **서로 다른 2가지 이상**을 조합하여 인증.
  1. **지식 기반 (Something you know):** 비밀번호, PIN, 패턴
  2. **소유 기반 (Something you have):** OTP 생성기, 스마트카드, 보안 토큰
  3. **존재/생체 기반 (Something you are):** 지문, 홍채, 안면 인식

**2) SSO (Single Sign-On)**
- 사용자가 **한 번의 로그인(인증)**만으로 권한이 부여된 여러 연동 애플리케이션 및 시스템에 별도 재인증 없이 접근할 수 있도록 하는 통합 인증 기술이다.

**3) Kerberos (커버로스)**
- MIT에서 개발한 **대칭키 암호화 기반**의 네트워크 인증 프로토콜로, **티켓(Ticket)**을 이용해 안전하게 신원을 증명한다.
- **핵심 구성요소:**
  - **KDC (Key Distribution Center):** 중앙 신뢰 서버로, **AS**와 **TGS**로 구성된다.
  - **AS (Authentication Server):** 사용자의 신원을 확인하고 **TGT(Ticket Granting Ticket)**를 발급한다.
  - **TGS (Ticket Granting Server):** 유효한 TGT를 검증한 뒤, 실제 특정 서비스에 접근할 수 있는 **서비스 티켓(Service Ticket)**을 발급한다.
- **동작 요약:** `클라이언트` $\xrightarrow{\text{1. 인증 요청}}$ `AS (TGT 발급)` $\xrightarrow{\text{2. TGT 제시}}$ `TGS (서비스 티켓 발급)` $\xrightarrow{\text{3. 서비스 티켓 제시}}$ `응용 서버`
- **특징:** 비밀번호 평문이 네트워크에 직접 전송되지 않으며, 타임스탬프를 사용하여 **재전송 공격(Replay Attack)**을 방지한다. (따라서 모든 노드 간 시간 동기화가 필수적이다.)

> **[필수 예제 1-3]**  
> Kerberos 인증 프로토콜의 구성 요소와 동작에 관한 다음 빈칸 `(가)`, `(나)`, `(다)`를 채우시오.  
> - Kerberos는 `(가)` 암호화 방식을 기반으로 동작하며, 중앙의 키 배포 센터(KDC)는 인증 서버(AS)와 `(나)` 서버로 구성된다.  
> - 클라이언트는 먼저 AS로부터 `(다)`를 발급받은 뒤, 이를 `(나)`에 제출하여 최종 서비스 접근용 티켓을 얻는다.

> **[모범 풀이]**  
> - **(가)** `대칭키` (또는 `비밀키`)  
> - **(나)** `TGS` (Ticket Granting Server)  
> - **(다)** `TGT` (Ticket Granting Ticket)

---

### 1-4. 웹·클라우드 연합 인증 (OAuth 2.0 / OIDC / SAML / JWT)

현대 웹·MSA·클라우드 환경에서 출제 비중이 높아지고 있는 표준 인증·인가 프로토콜들이다.

| 구분 | OAuth 2.0 | OIDC (OpenID Connect) | SAML 2.0 |
| :--- | :--- | :--- | :--- |
| **핵심 목적** | **인가 (Authorization, 권한 위임)** | **인증 (Authentication)** + 인가 | **인증 및 인가 (웹 SSO)** |
| **기반 포맷** | **JSON** / REST API (HTTP) | **JSON (JWT)** (OAuth 2.0 확장) | **XML** (Assertion 문서) |
| **핵심 토큰/문서** | **Access Token**, Refresh Token | **ID Token (JWT)** + Access Token | **SAML Assertion** |
| **주요 주체** | Resource Owner, Client,<br>Authorization Server, Resource Server | End-User, Relying Party(RP),<br>OpenID Provider(OP) | Principal(사용자),<br>**IdP**(Identity Provider), **SP**(Service Provider) |
| **주요 활용** | 소셜 로그인 연동 API 권한 위임 | 모바일/SPA 통합 로그인 | 기업용(B2B) 엔터프라이즈 웹 SSO |

**JWT (JSON Web Token) 구조:**
- 마침표(`.`)로 구분된 3개 영역(`Header.Payload.Signature`)으로 구성되며, 각 영역은 Base64Url로 인코딩된다.
  1. **Header:** 토큰 타입(`JWT`) 및 서명 알고리즘(`HS256`, `RS256` 등)
  2. **Payload:** 사용자 정보 및 권한을 담은 클레임(**Claim**) 집합 (암호화가 아닌 단순 인코딩이므로 민감 정보 저장 금지)
  3. **Signature:** 무결성 검증을 위한 디지털 서명 또는 HMAC 값

> **[필수 예제 1-4]**  
> 다음 설명에 해당하는 표준 기술(프로토콜)을 각각 쓰시오.  
> (가) 사용자가 제3자 애플리케이션에 자신의 비밀번호를 직접 제공하지 않고도, Access Token을 통해 특정 자원에 대한 접근 권한을 위임할 수 있게 하는 **인가(Authorization)** 프레임워크이다.  
> (나) **XML** 형식을 사용하여 IdP(Identity Provider)와 SP(Service Provider) 간에 인증 및 인가 정보(Assertion)를 교환하는 기업용 웹 SSO 표준이다.

> **[모범 풀이]**  
> - **(가)** `OAuth 2.0` (또는 `OAuth`)  
> - **(나)** `SAML` (Security Assertion Markup Language)

---

## 2. 실무자 오답 포인트 (정석 주의)

1. **BLP(기밀성)와 Biba(무결성)의 읽기/쓰기 방향 혼동**  
   실제 시험에서 가장 헷갈리기 쉬운 부분이다. **BLP는 "위로 읽기 금지(NRU), 아래로 쓰기 금지(NWD)"**이고, **Biba는 "아래로 읽기 금지(NRD), 위로 쓰기 금지(NWU)"**이다. 방향이 완전히 대칭이므로 BLP 하나만 확실히 외우고 Biba는 반대로 뒤집어 검증하라.

2. **OAuth 2.0을 "인증(Authentication) 프로토콜"로 오기입**  
   실무에서 흔히 "OAuth 로그인"이라 부르지만, 엄밀히 **OAuth 2.0은 권한 위임을 위한 인가(Authorization) 프레임워크**이다. OAuth 2.0 위에 사용자 **인증(Authentication)** 계층(`ID Token`)을 얹은 표준이 **OIDC(OpenID Connect)**이다.

3. **Kerberos의 암호화 방식 착각 (대칭키 vs 공개키)**  
   "티켓을 발급하고 서명하니까 공개키 방식이겠지"라고 착각하기 쉽다. Kerberos의 기본 구조는 **대칭키(비밀키) 암호화 기반**이다. (KDC가 모든 클라이언트 및 서버와 공유하는 비밀키를 보유한다.)

4. **JWT Payload의 기밀성 오해**  
   JWT의 `Header`와 `Payload`는 암호화가 아니라 **Base64Url 인코딩**만 되어 있어 누구나 디코딩하여 내용을 볼 수 있다. JWT의 `Signature`가 보장하는 것은 기밀성이 아니라 **무결성(변조 방지)**이다.

---

## 3. 기본 유제 (연습문제)

> 핵심 용어와 규칙을 직접 대입해 보며 풀어 보시오.

### 유제 1 (기초)
접근통제 모델과 관련하여 다음 물음에 단답으로 답하시오.
1. 객체의 소유자가 임의로 접근 권한을 설정할 수 있으며, ACL(접근제어목록)로 주로 구현되는 접근통제 모델의 영문 약어는 무엇인가?
2. 직무에 따라 정의된 역할(Role)에 권한을 할당하고 사용자에게 역할을 부여함으로써, 최소 권한 원칙과 직무 분리를 효율적으로 구현하는 모델의 영문 약어는 무엇인가?
3. 인증 3요소 중 비밀번호·PIN은 지식 기반, OTP·스마트카드는 소유 기반이다. 그렇다면 지문·홍채·안면 인식은 무엇 기반 인증인가?

### 유제 2 (표준)
무결성 등급이 `High > Medium > Low` 순으로 정의된 시스템에 **비바(Biba) 모델**이 적용되어 있다. `Medium` 등급의 주체 $S$가 아래 두 요청을 보냈을 때, 각각 **허용(Allow)** 또는 **거부(Deny)**를 판별하고 거부 시 위반한 규칙 명칭을 쓰시오.
1. `Low` 등급의 객체 $O_1$을 **읽기(Read)** 요청
2. `High` 등급의 객체 $O_2$에 **쓰기(Write)** 요청

### 유제 3 (응용)
다음은 웹 및 네트워크 인증 기술에 관한 설명이다. 괄호 `(가)`~`(다)`에 알맞은 용어를 쓰시오.
1. 한 번의 인증으로 여러 연계 시스템에 추가 로그인 없이 접근할 수 있게 하는 통합 인증 기술을 `(가)`라 한다.
2. 대칭키 기반 티켓 인증 프로토콜인 Kerberos에서, AS(Authentication Server)가 최초 인증된 사용자에게 발급하는 티켓의 영문 약어는 `(나)`이다.
3. JSON 기반의 자가 수용적 토큰인 JWT는 마침표(`.`)로 구분된 `Header`, `Payload`, 그리고 위변조 검증을 위한 `(다)` 세 영역으로 구성된다.

---

## 4. 오늘의 최종 미션 (실전 기출형 종합)

> 실제 실기 시험 배점(각 5점) 수준의 종합 문제이다.

### 최종 미션 1 [실전 복합 — BLP vs Biba 정책 판별]
다음 표는 보안/무결성 등급이 `Level 3(최상) > Level 2(중간) > Level 1(최하)`인 시스템에서 `Level 2` 주체가 수행하려는 4가지 연산이다. **벨-라파듈라(BLP) 모델**과 **비바(Biba) 모델**을 각각 적용했을 때 각 연산의 허용(`O`) / 거부(`X`) 여부를 표로 완성하시오.

| 번호 | 주체 등급 | 대상 객체 등급 | 연산 | BLP 모델 (기밀성) | Biba 모델 (무결성) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| (1) | Level 2 | Level 3 | Read | ? | ? |
| (2) | Level 2 | Level 1 | Read | ? | ? |
| (3) | Level 2 | Level 3 | Write | ? | ? |
| (4) | Level 2 | Level 1 | Write | ? | ? |

### 최종 미션 2 [실전 단답형 — 연합 인증 및 Kerberos]
다음 (가)~(라)에 해당하는 영문 약어를 정확히 쓰시오.
- (가) 기업 환경에서 **XML** 기반 Assertion을 이용해 IdP와 SP 간 웹 SSO 인증을 수행하는 표준 프로토콜
- (나) 비밀번호 공유 없이 제3자 앱에 리소스 접근 권한(Access Token)을 위임하는 **인가(Authorization)** 표준 프레임워크
- (다) 위 `(나)` 프로토콜 위에 `ID Token(JWT)`을 추가하여 **사용자 인증(Authentication)** 기능을 표준화한 프로토콜
- (라) Kerberos의 KDC 내부에서 TGT를 검증하고 실제 응용 서버용 Service Ticket을 발급해 주는 서버

### 최종 미션 3 [누적 복습 — Day 02 OSI 7계층 & TCP]
1. TCP 3-Way Handshake에서 클라이언트가 `Seq = 300`인 `SYN`을 전송하고, 서버가 자신의 초기 순서 번호를 `Seq = 800`으로 설정하여 응답했다. 이때 2단계(서버 $\rightarrow$ 클라이언트) 메시지의 **플래그, `Seq`, `Ack` 값**을 쓰시오.
2. 동일 LAN에서 목적지 IP 주소에 대응하는 MAC 주소를 알아내기 위해 브로드캐스트 요청을 보내는 프로토콜의 영문 약어를 쓰시오.

---

## 정답 및 해설

### [기본 유제 정답 및 해설]

#### 유제 1 정답
1. **`DAC`**
2. **`RBAC`**
3. **존재 기반** (또는 **생체 기반**, `Something you are`)

- **풀이:** 소유자 기반 + ACL은 DAC, 역할 매핑 + 최소 권한·직무 분리는 RBAC, 지문·홍채 등 신체적 특징은 존재(생체) 기반 인증 요소이다.

#### 유제 2 정답
1. **거부 (Deny)** — **`No Read Down` (단순 무결성 규칙)** 위반
2. **거부 (Deny)** — **`No Write Up` ($\ast$-무결성 속성)** 위반

- **풀이:** Biba 모델은 무결성 보호가 목적이므로, 낮은 무결성 데이터를 읽어 오염되는 행위(`No Read Down`)와 낮은 주체가 높은 무결성 데이터를 변조하는 행위(`No Write Up`)를 모두 차단한다.

#### 유제 3 정답
1. **`SSO`** (Single Sign-On)
2. **`TGT`** (Ticket Granting Ticket)
3. **`Signature`** (서명)

- **풀이:** Kerberos는 `AS → TGT 발급 → TGS → Service Ticket 발급` 순서를 따르며, JWT는 `Header.Payload.Signature` 3단 구조로 `Signature`가 무결성을 검증한다.

---

### [최종 미션 정답 및 해설]

#### 최종 미션 1 정답

| 번호 | 주체 등급 | 대상 객체 등급 | 연산 | BLP 모델 (기밀성) | Biba 모델 (무결성) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| (1) | Level 2 | Level 3 | Read | **X** (NRU 위반) | **O** |
| (2) | Level 2 | Level 1 | Read | **O** | **X** (NRD 위반) |
| (3) | Level 2 | Level 3 | Write | **O** | **X** (NWU 위반) |
| (4) | Level 2 | Level 1 | Write | **X** (NWD 위반) | **O** |

- **풀이:**
  - **BLP(기밀성):** Read Up 금지(1번 X), Write Down 금지(4번 X). Read Down(2번)과 Write Up(3번)은 허용.
  - **Biba(무결성):** Read Down 금지(2번 X), Write Up 금지(3번 X). Read Up(1번)과 Write Down(4번)은 허용.

#### 최종 미션 2 정답
- **(가)** `SAML` (또는 `SAML 2.0`)
- **(나)** `OAuth 2.0` (또는 `OAuth`)
- **(다)** `OIDC` (또는 `OpenID Connect`)
- **(라)** `TGS` (Ticket Granting Server)

- **풀이:** XML 기반 웹 SSO는 SAML, 권한 위임(인가)은 OAuth 2.0, OAuth 2.0 기반 인증 확장은 OIDC, Kerberos에서 TGT를 받아 서비스 티켓을 발급하는 서버는 TGS이다.

#### 최종 미션 3 정답
1. **플래그:** `SYN + ACK`, **`Seq = 800`**, **`Ack = 301`**
2. **`ARP`**

- **풀이:**
  1. 클라이언트의 `SYN(Seq = 300)`은 순서 번호를 1 소모하므로 서버는 확인 응답 번호를 `Ack = 300 + 1 = 301`로 설정하고, 자신의 초기 순서 번호 `Seq = 800`과 함께 `SYN + ACK` 플래그를 전송한다.
  2. IP 주소로 MAC 주소를 조회하는 프로토콜은 `ARP`이다.
