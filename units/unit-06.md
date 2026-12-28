# Unit 06: 네트워크 보안 공격 (DoS/DDoS 변형, Spoofing, Sniffing) & 보안 솔루션(IDS/IPS/WAF/ISMS)

> **소요 시간:** 35분 | **출제 빈도:** ★★★★★ | **실무자 주의도:** 높음

## 1. 핵심 요약 & 채점 키워드

### ① DoS / DDoS 주요 공격 유형 (단답형 최빈출!)
| 공격명 | 악용 프로토콜/계층 | 공격 원리 (채점 키워드) |
| :--- | :--- | :--- |
| **SYN Flooding** | TCP (L4) | 3-Way Handshake에서 `SYN`만 대량 전송하고 `ACK`를 보내지 않아 서버의 **Backlog Queue(Half-Open 연결)** 고갈 |
| **Smurf Attack** | **ICMP** (L3) | 출발지 IP를 **피해자 IP로 위조**해 네트워크 **브로드캐스트 주소**로 ICMP Echo Request 전송 → 다수 호스트의 Echo Reply가 피해자에게 집중 (**증폭 공격**) |
| **Ping of Death** | ICMP (L3) | IP 패킷 최대 크기(65,535바이트)를 초과하는 초대형 ICMP 패킷을 단편화(Fragmentation)해 전송 → 재조합 시 시스템 마비 |
| **Teardrop** | IP (L3) | IP 단편화 패킷의 **Offset(오프셋) 값을 중첩(Overlap)**되게 조작해 재조합 시 시스템 크래시 유발 |
| **Land Attack** | IP/TCP (L3/L4) | **출발지 IP와 목적지 IP(및 포트)를 모두 피해자 자신으로 동일하게** 설정해 무한 루프/자원 고갈 유발 |
| **HTTP GET Flooding / CC Attack** | HTTP (L7) | 정상적인 HTTP GET 요청을 대량 전송(특히 `Cache-Control: no-cache`로 캐시 우회 = **CC Attack**) |
| **Slowloris / RUDY** | HTTP (L7) | **Slowloris**: HTTP 헤더 끝(`\r\n\r\n`)을 보내지 않고 천천히 전송해 연결 점유 / **RUDY**: `Content-Length`를 크게 설정하고 본문(POST)을 1바이트씩 천천히 전송 |
| **DRDoS** | UDP/DNS/NTP 등 | 분산 반사 서비스 거부. 봇넷 대신 정상적인 **반사 서버(Reflector)**에 출발지 IP를 피해자로 위조해 요청 → 대용량 응답 반사·증폭 |

### ② 스푸핑(Spoofing) · 스니핑(Sniffing) · 세션 하이재킹
| 공격명 | 핵심 원리 및 채점 키워드 |
| :--- | :--- |
| **스니핑 (Sniffing)** | 네트워크 인터페이스를 **무차별 모드(Promiscuous Mode)**로 설정해 지나가는 패킷을 수동적으로 도청 |
| **ARP 스푸핑 (ARP Poisoning)** | 위조된 ARP Reply를 지속적으로 보내 피해자와 게이트웨이의 **ARP 캐시 테이블(MAC 주소)**을 공격자 MAC으로 변조 → **MITM(중간자 공격)** 수행 |
| **DNS 스푸핑** | DNS 응답을 가로채거나 캐시를 오염(Cache Poisoning)시켜 피해자를 악성 IP(피싱 사이트)로 유도 |
| **IP 스푸핑** | 출발지 IP 주소를 신뢰된 호스트 IP로 위조해 IP 기반 인증 우회 |
| **세션 하이재킹 (Session Hijacking)** | TCP 시퀀스 번호 예측이나 쿠키 탈취 등으로 이미 인증된 사용자의 **활성 세션을 가로챔** |
| **스위치 재밍 (Switch Jamming)** | 스위치의 MAC 주소 테이블을 가짜 MAC으로 가득 채워 스위치가 **허브처럼 브로드캐스트(Fail-Open)** 동작하게 만들어 스니핑 |

### ③ 보안 솔루션 & 보안 관리 체계
| 솔루션/체계 | 핵심 기능 및 구분 포인트 |
| :--- | :--- |
| **방화벽 (Firewall)** | 주로 **L3/L4** (IP, 포트) 기반 패킷 필터링 및 접근 통제 |
| **IDS (침입 탐지 시스템)** | 비정상 트래픽 **탐지 및 경고(Alert)** (차단 X). 탐지 기법: **오용 탐지(Signature 기반, 알려진 공격)** vs **이상 탐지(Anomaly 기반, 정상 행위 이탈·신종 공격 탐지 가능하나 오탐 높음)** |
| **IPS (침입 방지 시스템)** | IDS의 탐지 기능 + 실시간 **능동적 차단(Inline 배치)** |
| **WAF (웹 방화벽)** | **L7(HTTP/HTTPS)** 페이로드 분석을 통해 **SQLi, XSS, CSRF** 등 웹 공격 탐지·차단 |
| **NAC (Network Access Control)** | 단말이 내부 네트워크 접속 전 **보안 정책 준수 여부(백신, 패치 등) 검사 및 접근 통제** |
| **SIEM** | 방화벽·IDS·서버 등 이기종 장비의 **로그를 중앙 수집·상관 분석**하는 통합 보안 관제 |
| **DLP (Data Loss Prevention)** | 내부 중요 정보의 외부 유출(메일, USB 등) 탐지·차단 |
| **ESM / SOAR** | ESM: 통합 보안 관리 / SOAR: 보안 오케스트레이션·자동화 대응 |
| **ISMS-P** | 국내 정보보호 및 **개인정보보호** 관리체계 인증 (KISA, 3년 유효, 매년 사후심사) |
| **DMZ (비무장 지대)** | 외부망과 내부망 사이에 위치해 웹/메일/DNS 등 **외부 공개 서버**를 배치하는 완충 네트워크 구간 |

## 2. 실무자 낚시/오답 포인트

- **오용 탐지(Misuse) vs 이상 탐지(Anomaly) 혼동**:
  - **오용 탐지(= 시그니처 기반)**: 알려진 공격 패턴(Signature) DB와 비교 → 오탐(False Positive) 낮음, **제로데이(신종) 공격 탐지 불가**.
  - **이상 탐지(= 행위 기반)**: 정상 프로파일에서 벗어나면 탐지 → 신종 공격 탐지 가능, **오탐(False Positive) 높음**.
- **Smurf vs Fraggle**: 둘 다 브로드캐스트 증폭 공격이지만 **Smurf = ICMP**, **Fraggle = UDP (포트 7 Echo / 19 Chargen)**다.
- **Land vs Teardrop vs Ping of Death**:
  - 출발지 IP == 목적지 IP → `Land`
  - 단편화 Offset 중첩 조작 → `Teardrop`
  - 허용 크기(65,535B) 초과 ICMP → `Ping of Death`
- **Slowloris vs RUDY**: 둘 다 Low-and-Slow HTTP DoS지만, **Slowloris = HTTP Header 미완성**, **RUDY = HTTP POST Body 천천히 전송**.
- **IDS vs IPS vs WAF**: "탐지만" = `IDS`, "인라인 실시간 차단" = `IPS`, "HTTP/웹 애플리케이션(SQLi, XSS) 전용" = `WAF`.

## 3. 확인 문제 (3문항)

**Q1. [단답형]** 다음 DoS 공격 기법의 명칭을 각각 쓰시오.
- (가) 출발지 IP 주소를 피해자 IP로 위조하고 목적지를 브로드캐스트 주소로 설정하여 다량의 ICMP Echo Request를 전송함으로써 대량의 응답이 피해자에게 집중되도록 하는 공격
- (나) 패킷의 출발지 IP 주소와 목적지 IP 주소를 모두 피해자의 주소로 동일하게 설정하여 전송하는 공격
- (다) IP 단편화(Fragmentation) 과정에서 오프셋(Offset) 값을 서로 중첩되도록 조작해 수신 측이 패킷을 재조합할 때 시스템 장애를 유발하는 공격

**Q2. [단답형]** 다음 네트워크 공격 및 방어 기술에 해당하는 용어를 쓰시오.
- (가) 스위치의 MAC 주소 테이블(CAM 테이블)을 대량의 위조 MAC 주소로 가득 채워 스위치가 더미 허브처럼 모든 포트로 패킷을 브로드캐스트하게 만드는 공격
- (나) 이미 알려진 공격 패턴(Signature)을 데이터베이스화하여 일치하는 트래픽을 탐지하는 IDS 탐지 기법

**Q3. [단답형]** 다음 설명에 해당하는 보안 솔루션의 영문 약어를 쓰시오.
- (가) 네트워크 계층(L3/L4) 방화벽과 달리 HTTP/HTTPS(L7) 패킷의 페이로드를 분석하여 SQL Injection, XSS 등의 웹 공격을 탐지·차단하는 솔루션
- (나) 방화벽, IDS, 서버 등 다양한 장비에서 발생하는 보안 로그를 중앙으로 수집하여 상관 분석을 수행하는 통합 보안 관제 솔루션

## 4. 정답 및 해설

- **Q1 정답**: (가) `스머프 공격(Smurf Attack)` / (나) `랜드 공격(Land Attack)` / (다) `티어드롭 공격(Teardrop Attack)`
  - **해설**: ICMP 브로드캐스트 증폭 = `Smurf`, 출발지=목적지 IP = `Land`, IP 단편화 오프셋 중첩 = `Teardrop`.
- **Q2 정답**: (가) `스위치 재밍(Switch Jamming)` (또는 `MAC Flooding`) / (나) `오용 탐지(Misuse Detection)` (또는 `시그니처 기반 탐지`)
  - **해설**: 스위치 CAM 테이블 오버플로우 = `Switch Jamming`, 알려진 패턴 비교 = `오용 탐지`(신종 탐지 가능한 행위 기반은 `이상 탐지`).
- **Q3 정답**: (가) `WAF` / (나) `SIEM`
  - **해설**: 웹 애플리케이션 계층 전용 방화벽 = `WAF`, 이기종 로그 수집·상관 분석 = `SIEM`.

## 5. 플래시카드 키워드 (JSON)

```json
[
  {"q": "출발지 IP를 피해자로 위조해 브로드캐스트 주소로 ICMP Echo Request를 보내는 증폭 DoS 공격", "a": "스머프 공격 (Smurf Attack)"},
  {"q": "TCP 3-Way Handshake에서 SYN만 대량 전송하고 ACK를 보내지 않아 Backlog Queue를 고갈시키는 공격", "a": "SYN Flooding"},
  {"q": "IP 단편화 패킷의 Offset을 중첩시켜 재조합 시 마비를 유발하는 공격 vs 출발지·목적지 IP를 동일하게 설정하는 공격", "a": "Teardrop Attack vs Land Attack"},
  {"q": "IDS 탐지 기법 중 알려진 패턴(Signature)과 비교하는 기법 vs 정상 행위 이탈을 탐지하는 기법", "a": "오용 탐지(Misuse Detection) vs 이상 탐지(Anomaly Detection)"},
  {"q": "위조된 ARP Reply로 피해자와 게이트웨이의 MAC 주소를 변조해 중간자 공격(MITM)을 수행하는 기법", "a": "ARP 스푸핑 (ARP Poisoning)"},
  {"q": "외부망과 내부망 사이에 위치해 외부 공개 서버(웹, 메일, DNS)를 배치하는 완충 네트워크 구간", "a": "DMZ (Demilitarized Zone)"}
]
```
