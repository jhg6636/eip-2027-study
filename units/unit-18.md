# Unit 18: SQL 함정 ② — DDL(ALTER/CASCADE), DCL(GRANT/REVOKE), 뷰/인덱스/트리거

> **소요 시간:** 30~35분 | **출제 빈도:** ★★★★☆ | **실무자 주의도:** 높음

## 1. 핵심 요약 & 채점 키워드

### 1.1 SQL 분류 & DDL vs DML
| 분류 | 대표 명령어 | 트랜잭션 특성 |
| :--- | :--- | :--- |
| **DDL** (정의어) | `CREATE`, `ALTER`, `DROP`, `TRUNCATE` | **Auto Commit** (ROLLBACK 불가) |
| **DML** (조작어) | `SELECT`, `INSERT`, `UPDATE`, `DELETE` | ROLLBACK 가능 |
| **DCL** (제어어) | `GRANT`, `REVOKE` | 권한 부여/회수 |
| **TCL** (트랜잭션 제어) | `COMMIT`, `ROLLBACK`, `SAVEPOINT` | 트랜잭션 제어 (교재에 따라 DCL에 포함) |

- **`DELETE` vs `TRUNCATE` vs `DROP`:**
  - `DELETE`: 행 단위 삭제, `WHERE` 가능, **로그 기록(ROLLBACK 가능)**, 저장 공간(구조) 유지
  - `TRUNCATE`: 전체 행 즉시 삭제, `WHERE` 불가, **ROLLBACK 불가**, 테이블 구조 유지·저장 공간 회수
  - `DROP`: 테이블 데이터 + **구조(스키마) 자체를 완전 삭제**, ROLLBACK 불가
- **`ALTER TABLE` 핵심 문법:**
  - 컬럼 추가: `ALTER TABLE 테이블명 ADD 컬럼명 타입 [제약];`
  - 컬럼 수정: `ALTER TABLE 테이블명 MODIFY 컬럼명 타입;` (Oracle/MySQL) / `ALTER COLUMN` (표준/PostgreSQL)
  - 컬럼 삭제: `ALTER TABLE 테이블명 DROP COLUMN 컬럼명 [CASCADE | RESTRICT];`
- **참조 무결성 옵션 (`ON DELETE` / `ON UPDATE`):**
  - `CASCADE`: 부모 삭제/수정 시 자식도 연쇄 삭제/수정
  - `RESTRICT` (또는 `NO ACTION`): 참조하는 자식이 있으면 삭제/수정 거부
  - `SET NULL` / `SET DEFAULT`: 자식의 외래키를 `NULL` 또는 기본값으로 변경

### 1.2 DCL (`GRANT` / `REVOKE`)
```sql
GRANT 권한리스트 ON 객체명 TO 사용자 [WITH GRANT OPTION];
REVOKE [GRANT OPTION FOR] 권한리스트 ON 객체명 FROM 사용자 [CASCADE | RESTRICT];
```
- **`WITH GRANT OPTION`:** 부여받은 권한을 **다른 사용자에게 재부여**할 수 있는 권한 포함
- **`REVOKE ... CASCADE`:** 해당 사용자가 다른 사용자에게 재부여한 권한까지 **연쇄 회수**
- **`REVOKE GRANT OPTION FOR ...`:** 권한 자체는 유지하고 **재부여 권한(GRANT OPTION)만 회수**

### 1.3 뷰 (VIEW) / 인덱스 (INDEX) / 트리거 (TRIGGER)
- **뷰 (VIEW):** 논리적 가상 테이블 (물리적 저장 X → `ALTER VIEW`로 구조 변경 불가, `CREATE OR REPLACE VIEW` 또는 `DROP VIEW` 후 재생성)
  - **`WITH CHECK OPTION`:** 뷰의 `WHERE` 조건에 위배되는 `INSERT`/`UPDATE`를 차단
  - **뷰를 통한 갱신(INSERT/UPDATE/DELETE) 불가 조건:** 집계 함수, `GROUP BY`, `HAVING`, `DISTINCT`, `JOIN`(다중 테이블), 계산식 컬럼 포함 시
- **인덱스 (INDEX):** 검색(`SELECT`) 성능 향상, 쓰기(`INSERT`/`UPDATE`/`DELETE`) 시 인덱스 재구성 오버헤드 발생
  - 유형: **B-Tree 인덱스**(범위 검색 유리), **비트맵 인덱스**(카디널리티 낮은 컬럼), **클러스터드 인덱스**(물리적 정렬, 테이블당 1개)
- **트리거 (TRIGGER):** `INSERT`/`UPDATE`/`DELETE` 이벤트 발생 시 DBMS가 **자동 실행**하는 프로시저
  - 시점: `BEFORE` / `AFTER`, 참조 변수: `:NEW`(신규 값), `:OLD`(기존 값)
  - **핵심 제약:** 트리거 내부에서는 **`COMMIT`, `ROLLBACK` 등 TCL 사용 불가**!

---

## 2. 실무자 낚시/오답 포인트

1. **`GRANT` / `REVOKE` 전치사(`TO` vs `FROM`) 혼동:**
   - 부여는 `GRANT 권한 ON 테이블 TO 사용자`, 회수는 `REVOKE 권한 ON 테이블 FROM 사용자`. (`FROM`을 `TO`로 쓰면 감점/오답)
2. **`DROP TABLE ... CASCADE` vs `RESTRICT`:**
   - 시험에서 "참조하는 뷰나 제약조건이 존재할 경우 삭제를 취소한다" → **`RESTRICT`**, "참조하는 객체까지 연쇄 삭제한다" → **`CASCADE`**.
3. **`TRUNCATE`를 DML로 분류하는 실수:**
   - 데이터를 지운다고 DML로 착각하기 쉽지만, `TRUNCATE`는 내부적으로 저장 공간을 초기화하는 **DDL**이며 **ROLLBACK이 불가능**하다.
4. **뷰(VIEW)의 `ALTER` 불가:**
   - 뷰의 정의(컬럼 등)를 변경할 때 `ALTER VIEW`가 아니라 **`DROP VIEW` 후 재정의**하거나 `CREATE OR REPLACE VIEW`를 사용한다. (정처기 이론 기준: "뷰는 `ALTER` 문으로 변경할 수 없다"가 정설!)

---

## 3. 확인 문제 (3문항)

### 문제 1 (DCL — `WITH GRANT OPTION`과 `CASCADE`)
DBA가 사용자 `Kim`에게 다음 SQL을 실행한 뒤, `Kim`이 사용자 `Lee`에게 `SELECT` 권한을 다시 부여하였다.
```sql
-- 1) DBA 실행
GRANT SELECT ON EMP TO Kim WITH GRANT OPTION;

-- 2) Kim 실행
GRANT SELECT ON EMP TO Lee;
```
이후 DBA가 **`REVOKE SELECT ON EMP FROM Kim CASCADE;`**를 실행했을 때, **(1) `Kim`과 `Lee`의 `EMP` 테이블 `SELECT` 권한 보유 여부**를 각각 쓰시오.
또한 만약 DBA가 `Kim`의 `SELECT` 권한은 유지하되 **재부여 권한만 회수**하고 싶을 때 사용하는 키워드 구문을 쓰시오.

---

### 문제 2 (DDL — `DELETE` vs `TRUNCATE` vs `DROP` & `ALTER TABLE`)
다음 빈칸 (가), (나), (다)에 알맞은 SQL 키워드를 쓰시오.
1. `STUDENT` 테이블의 모든 데이터를 삭제하되 테이블 구조는 유지하고, `ROLLBACK`이 불가능하도록 하려면 `( 가 ) TABLE STUDENT;`를 실행한다.
2. `STUDENT` 테이블에 `email VARCHAR(50)` 컬럼을 추가하려면 `ALTER TABLE STUDENT ( 나 ) email VARCHAR(50);`를 실행한다.
3. 부모 테이블의 행이 삭제될 때 이를 참조하는 자식 테이블의 외래키 값을 `NULL`로 변경하려면 외래키 정의 시 `ON DELETE ( 다 )` 옵션을 지정한다.

---

### 문제 3 (VIEW의 `WITH CHECK OPTION` & TRIGGER 제약)
다음 뷰 `V_HIGH_EMP`가 생성되어 있다.
```sql
CREATE VIEW V_HIGH_EMP AS
SELECT eno, ename, sal
FROM EMP
WHERE sal >= 3000
WITH CHECK OPTION;
```
1. `UPDATE V_HIGH_EMP SET sal = 2500 WHERE eno = 101;` 실행 시 성공/실패 여부와 그 이유를 간략히 쓰시오.
2. 트리거(Trigger) 내부에서 사용할 수 없는 트랜잭션 제어 명령어 2가지를 쓰시오.

---

## 4. 정답 및 해설

### 문제 1 정답
- **(1) 권한 보유 여부:** `Kim` = **권한 없음(회수됨)**, `Lee` = **권한 없음(연쇄 회수됨)**
- **(2) 재부여 권한만 회수하는 구문:** `REVOKE GRANT OPTION FOR SELECT ON EMP FROM Kim;` (핵심 키워드: **`GRANT OPTION FOR`**)

**해설:**
- `CASCADE` 옵션은 `Kim`으로부터 권한을 전파받은 `Lee`의 권한까지 연쇄적으로 회수한다.

---

### 문제 2 정답
- **(가):** `TRUNCATE`
- **(나):** `ADD`
- **(다):** `SET NULL`

---

### 문제 3 정답
1. **실패(오류 발생).** `WITH CHECK OPTION`이 설정되어 있으므로, 뷰의 `WHERE` 조건(`sal >= 3000`)을 위배하는 `sal = 2500`으로의 수정이 차단된다.
2. `COMMIT`, `ROLLBACK`

---

## 5. 플래시카드 키워드 (JSON)

```json
[
  {
    "q": "DELETE, TRUNCATE, DROP 중 테이블 구조는 유지하면서 모든 행을 삭제하고 ROLLBACK이 불가능한 DDL 명령어는?",
    "a": "TRUNCATE"
  },
  {
    "q": "GRANT 문에서 부여받은 권한을 다른 사용자에게 다시 부여할 수 있게 하는 옵션은?",
    "a": "WITH GRANT OPTION"
  },
  {
    "q": "REVOKE 문에서 해당 사용자가 다른 사용자에게 전파한 권한까지 연쇄적으로 회수하는 옵션은?",
    "a": "CASCADE"
  },
  {
    "q": "뷰(VIEW) 생성 시 WHERE 조건에 위배되는 INSERT/UPDATE를 차단하는 옵션은?",
    "a": "WITH CHECK OPTION"
  },
  {
    "q": "트리거(TRIGGER) 내부에서 사용이 금지된 트랜잭션 제어(TCL) 명령어 2가지는?",
    "a": "COMMIT, ROLLBACK"
  }
]
```
