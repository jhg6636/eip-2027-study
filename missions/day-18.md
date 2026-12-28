# Day 18. SQL 함정 ② — DDL(ALTER/CASCADE), DCL(GRANT/REVOKE), 뷰/인덱스/트리거

> **학습 목표**: DDL(`ALTER`/`DROP`/`TRUNCATE`)과 DCL(`GRANT`/`REVOKE` + `CASCADE`) 문법을 정확히 암기하고, 뷰·인덱스·트리거의 제약사항 및 실기 단답형 포인트를 정복한다.  
> **권장 소요 시간**: 약 40분

---

## 1. 핵심 개념 정리 (기본 정석)

### 1-1. DDL (`CREATE`, `ALTER`, `DROP`, `TRUNCATE`)과 `CASCADE` vs `RESTRICT`

**DDL(Data Definition Language)**은 테이블·뷰·인덱스 등 데이터베이스 스키마 구조를 정의·변경·삭제하는 언어이며, 실행 시 자동 커밋(`AUTO COMMIT`)되어 `ROLLBACK`이 불가하다.

#### `ALTER TABLE` 핵심 문법
```sql
ALTER TABLE 테이블명 ADD 컬럼명 데이터타입 [제약조건];       -- 컬럼 추가
ALTER TABLE 테이블명 MODIFY 컬럼명 데이터타입 [제약조건];    -- 컬럼 변경 (Oracle/MySQL)
ALTER TABLE 테이블명 ALTER COLUMN 컬럼명 데이터타입;         -- 컬럼 변경 (SQL Server/PostgreSQL)
ALTER TABLE 테이블명 DROP COLUMN 컬럼명;                    -- 컬럼 삭제
```

#### `DROP TABLE` 참조 옵션
- `DROP TABLE 테이블명 CASCADE;` : 해당 테이블을 참조하는 다른 개체(외래키 제약, 뷰 등)까지 **연쇄 삭제**.
- `DROP TABLE 테이블명 RESTRICT;` : 다른 개체가 참조 중이면 **삭제 거부(취소)**.

#### `DELETE` vs `TRUNCATE` vs `DROP` (실기 단골 비교)
| 구분 | 분류 | `WHERE` 절 | 삭제 대상 | `ROLLBACK` 가능 여부 | 테이블 구조·저장공간 |
| :--- | :---: | :---: | :--- | :---: | :--- |
| **`DELETE`** | DML | **가능** | 조건에 맞는 행(데이터) | **가능** | 구조·할당 공간 모두 유지 |
| **`TRUNCATE`** | DDL | **불가** | 테이블의 **모든 행** 즉시 삭제 | **불가** | 구조 유지, **할당 공간 반납** |
| **`DROP`** | DDL | **불가** | **테이블 자체**(구조 + 데이터) | **불가** | 구조·공간 모두 완전 삭제 |

> **채점 키워드**: `ALTER TABLE ADD/MODIFY/DROP`, `CASCADE(연쇄 삭제)`, `RESTRICT(참조 시 거부)`, `TRUNCATE(DDL, ROLLBACK 불가, 구조 유지)`

---

**[필수 예제 1-1]**  
다음 요구사항에 알맞은 SQL DDL 문을 각각 작성하시오.

1. `MEMBER` 테이블에 `VARCHAR(50)` 타입의 `email` 컬럼을 추가한다.
2. `ORDER_ITEM` 테이블을 삭제하되, 이 테이블을 참조하는 다른 제약조건이나 뷰가 존재하더라도 모두 연쇄 삭제한다.

**[모범 풀이]**  
1. `ALTER TABLE MEMBER ADD email VARCHAR(50);`
2. `DROP TABLE ORDER_ITEM CASCADE;`

---

### 1-2. DCL (`GRANT`, `REVOKE`)과 `WITH GRANT OPTION` / `CASCADE`

**DCL(Data Control Language)**은 데이터베이스 사용자의 접근 권한을 부여(`GRANT`)하거나 회수(`REVOKE`)하는 언어이다. (전치사 **`TO`** vs **`FROM`** 혼동 주의!)

#### `GRANT` (권한 부여)
```sql
GRANT 권한리스트 ON 테이블명 TO 사용자 [WITH GRANT OPTION];
```
- **`WITH GRANT OPTION`**: 권한을 부여받은 사용자가 다른 사용자에게 그 권한을 **다시 부여(위임)**할 수 있는 권한까지 함께 부여한다.

#### `REVOKE` (권한 회수)
```sql
REVOKE [GRANT OPTION FOR] 권한리스트 ON 테이블명 FROM 사용자 [CASCADE | RESTRICT];
```
- **`GRANT OPTION FOR`**: 사용자의 기본 권한은 유지한 채 **타인에게 재부여할 수 있는 권한만 회수**한다.
- **`CASCADE`**: 권한을 회수당하는 사용자가 `WITH GRANT OPTION`으로 **다른 사용자에게 넘겨준 권한까지 연쇄 회수**한다.

> **채점 키워드**: `GRANT ... ON ... TO ...`, `REVOKE ... ON ... FROM ...`, `WITH GRANT OPTION`, `GRANT OPTION FOR`, `REVOKE ... CASCADE`

---

**[필수 예제 1-2]**  
관리자 `DBA`가 사용자 `KIM`에게 `EMP` 테이블의 `SELECT`, `INSERT` 권한과 다른 사용자에게 권한을 재부여할 수 있는 권한을 함께 주었다. 이후 `KIM`은 `LEE`에게 `EMP`의 `SELECT` 권한을 부여하였다.

1. `DBA`가 `KIM`에게 실행한 `GRANT` 문을 작성하시오.
2. 이후 `DBA`가 `KIM`의 `SELECT` 권한을 회수하면서 `LEE`에게 넘어간 `SELECT` 권한도 함께 연쇄 회수하는 `REVOKE` 문을 작성하시오.

**[모범 풀이]**  
1. `GRANT SELECT, INSERT ON EMP TO KIM WITH GRANT OPTION;`
2. `REVOKE SELECT ON EMP FROM KIM CASCADE;`

---

### 1-3. 뷰(View), 인덱스(Index), 트리거(Trigger)

#### 1) 뷰(View)
- 하나 이상의 기본 테이블로부터 유도되는 **가상 테이블**(물리적 데이터를 저장하지 않고 `SELECT` 정의만 저장).
- **장점**: **논리적 데이터 독립성** 제공, 민감 컬럼 숨김(**보안성**), 복잡한 쿼리 단순화.
- **문법**: `CREATE VIEW 뷰명 AS SELECT ... [WITH CHECK OPTION];`
- **시험 단골 함정**:
  - 뷰는 **`ALTER VIEW`로 구조를 변경할 수 없으며**, 변경이 필요하면 `DROP VIEW` 후 재생성(또는 `CREATE OR REPLACE VIEW`)해야 한다.
  - **`WITH CHECK OPTION`**: 뷰를 통해 `INSERT`/`UPDATE`를 수행할 때 뷰의 `WHERE` 조건을 위배하는 데이터 변경을 차단한다.
  - 집계 함수(`SUM`, `COUNT` 등), `GROUP BY`, `DISTINCT`, `JOIN`이 포함된 뷰는 갱신(`INSERT/UPDATE/DELETE`)이 제한된다.

#### 2) 인덱스(Index)
- 검색(`SELECT`) 속도를 높이기 위해 B+Tree 등의 자료구조로 키 값과 레코드 위치(포인터)를 매핑해 둔 객체.
- **문법**: `CREATE [UNIQUE] INDEX 인덱스명 ON 테이블명(컬럼명 [ASC|DESC]);`
- **트레이드오프**: 조회 성능은 향상되지만, `INSERT/UPDATE/DELETE` 시 인덱스도 함께 갱신해야 하므로 **쓰기 성능 저하 및 추가 저장공간 필요**.

#### 3) 트리거(Trigger)
- 테이블에 특정 이벤트(`INSERT`, `UPDATE`, `DELETE`)가 발생했을 때 DBMS가 **자동으로 실행**하는 절차형 SQL.
- **핵심 구성**: `BEFORE | AFTER`, 이벤트(`INSERT/UPDATE/DELETE`), `FOR EACH ROW`(행 트리거), 변경 전/후 레코드 참조(`OLD` / `NEW`).
- **시험 단골 함정**: 트리거 내부에서는 **`COMMIT`, `ROLLBACK`, `SAVEPOINT` 같은 TCL 문을 사용할 수 없다**.

> **채점 키워드**: `뷰(가상 테이블, 논리적 독립성, ALTER 불가)`, `WITH CHECK OPTION`, `인덱스(검색 향상, 갱신 오버헤드)`, `트리거(자동 실행, TCL 불가)`

---

**[필수 예제 1-3]**  
다음 설명의 빈칸 `(1) ~ (3)`에 알맞은 키워드를 쓰시오.

1. `CREATE VIEW HIGH_EMP AS SELECT * FROM EMP WHERE sal >= 5000 ( 1 );` — 이 옵션을 추가하면 `HIGH_EMP` 뷰를 통해 `sal = 3000`인 행을 `INSERT`하려 할 때 오류가 발생한다.
2. `CREATE ( 2 ) idx_emp_name ON EMP(name ASC);` — `EMP` 테이블의 `name` 컬럼에 오름차순 인덱스를 생성한다.
3. 트리거 내부에서는 데이터 일관성 유지를 위해 `COMMIT`, `ROLLBACK`과 같은 `( 3 )` 명령어를 사용할 수 없다.

**[모범 풀이]**  
1. **`WITH CHECK OPTION`**
2. **`INDEX`**
3. **`TCL`** (또는 트랜잭션 제어어)

---

## 2. 실무자 오답 포인트 (정석 주의)

1. **`GRANT`와 `REVOKE`의 전치사(`TO` vs `FROM`)를 반대로 쓰는 실수**  
   - 시험장에서 긴장하면 `REVOKE SELECT ON EMP TO KIM;`처럼 쓰는 경우가 매우 많다. 반드시 **부여는 `GRANT ... TO`**, **회수는 `REVOKE ... FROM`**으로 입에 붙여야 한다.
2. **`TRUNCATE`를 DML로 분류하거나 `ROLLBACK`이 가능하다고 착각하는 실수**  
   - `TRUNCATE`는 전체 데이터를 지운다는 점에서 `DELETE`와 비슷해 보이지만, **DDL**이며 로그를 행 단위로 남기지 않아 **`ROLLBACK`이 불가능**하다.
3. **뷰(View)의 수정 시 `ALTER VIEW`가 가능하다고 답하는 실수**  
   - 일부 상용 DBMS에서 제한적으로 `ALTER VIEW`를 지원하지만, 정보처리기사 표준 이론에서는 **"뷰는 `ALTER` 문으로 변경할 수 없고 `DROP VIEW` 후 재생성해야 한다"**가 정답이다.
4. **트리거(Trigger)와 프로시저(Procedure)의 호출 방식 혼동**  
   - **프로시저**는 사용자/애플리케이션이 `EXEC`/`CALL`로 **직접 호출**하며 내부에서 `COMMIT/ROLLBACK`이 가능하다. 반면 **트리거**는 이벤트 발생 시 **자동 실행**되며 `COMMIT/ROLLBACK`이 불가하다.

---

## 3. 기본 유제 (연습문제)

### 유제 1 (기초) — `DELETE`, `TRUNCATE`, `DROP` 구분
다음 설명에 해당하는 SQL 명령어를 `DELETE`, `TRUNCATE`, `DROP` 중에서 각각 고르시오.

1. `WHERE` 절을 이용해 특정 조건을 만족하는 행만 삭제할 수 있으며, 실수했을 때 `ROLLBACK`으로 복구할 수 있다.
2. 테이블의 구조(스키마)는 그대로 남겨둔 채 모든 행을 한 번에 삭제하고 할당된 저장 공간을 반납하며, `ROLLBACK`이 불가능하다.
3. 테이블의 데이터뿐만 아니라 테이블 정의(구조) 자체를 데이터베이스에서 완전히 제거한다.

---

### 유제 2 (표준) — DCL `GRANT` / `REVOKE` 작성
1. 사용자 `PARK`에게 `PRODUCT` 테이블에 대한 `UPDATE` 권한을 부여하되, `PARK`이 다른 사용자에게 이 권한을 재부여할 수 있도록 하는 SQL 문을 작성하시오.
2. 사용자 `PARK`의 `PRODUCT` 테이블에 대한 `UPDATE` 권한 자체는 유지하면서, **다른 사용자에게 재부여할 수 있는 권한만** 회수하는 SQL 문을 작성하시오.

---

### 유제 3 (응용) — 뷰·인덱스·트리거 O/X 판별
다음 문장의 참/거짓(O/X)을 판별하고, 거짓이면 그 이유를 간략히 쓰시오.

1. 뷰(View)는 실제 데이터를 물리적으로 복제하여 저장하므로 조회 속도가 항상 기본 테이블보다 빠르다.
2. 테이블에 인덱스를 과도하게 많이 생성하면 `INSERT`, `UPDATE`, `DELETE` 성능이 저하될 수 있다.
3. 트리거 내부에서는 데이터 무결성을 확정하기 위해 마지막에 반드시 `COMMIT;`을 명시해야 한다.

---

## 4. 오늘의 최종 미션 (실전 기출형 종합)

### 최종 미션 1 (배점 5점) — DDL & DCL 실전 SQL 작성
다음 3가지 요구사항을 표준 SQL 문으로 각각 작성하시오.

1. `STUDENT` 테이블에서 `phone` 컬럼을 삭제하시오.
2. `STUDENT` 테이블의 `major` 컬럼 데이터 타입을 `VARCHAR(30)`으로 변경하시오. (Oracle/MySQL 기준 `MODIFY` 사용)
3. 사용자 `DEV_USER`에게 부여된 `STUDENT` 테이블의 `DELETE` 권한을 회수하되, `DEV_USER`가 다른 사용자에게 위임한 권한까지 연쇄 회수하시오.

---

### 최종 미션 2 (배점 5점) — 트리거(Trigger) 빈칸 채우기
`ORDERS` 테이블에 새 주문이 삽입된 **직후**, 각 행마다 `AUDIT_LOG` 테이블에 삽입된 주문의 `oid`를 자동 기록하는 트리거이다. 빈칸 `( 1 ) ~ ( 4 )`에 알맞은 키워드를 쓰시오.

```sql
CREATE ( 1 ) trg_order_insert
( 2 ) INSERT ON ORDERS
FOR EACH ( 3 )
BEGIN
    INSERT INTO AUDIT_LOG(order_id) VALUES (( 4 ).oid);
END;
```

---

### 최종 미션 3 (배점 5점, 누적 복습 — SQL `OUTER JOIN` & `NULL`)
다음 두 테이블 `MEMBER`와 `ORDERS`가 주어졌다.

- `MEMBER(id, name)`: `(1, 'Kim')`, `(2, 'Lee')`, `(3, 'Park')`
- `ORDERS(oid, mid, price)`: `(101, 1, 500)`, `(102, 1, NULL)`, `(103, 2, 300)`

1. 다음 쿼리의 실행 결과(모든 행)를 쓰시오.
   ```sql
   SELECT M.id, COUNT(*) AS cnt_all, COUNT(O.price) AS cnt_price
   FROM MEMBER M LEFT OUTER JOIN ORDERS O ON M.id = O.mid
   GROUP BY M.id
   ORDER BY M.id;
   ```
2. `SELECT AVG(price) FROM ORDERS;`의 실행 결과를 구하시오.

---

## 정답 및 해설

### 유제 1 정답 및 해설
- **정답**: (1) **`DELETE`**, (2) **`TRUNCATE`**, (3) **`DROP`**
- **풀이**: `DELETE`는 DML(WHERE/ROLLBACK 가능), `TRUNCATE`는 DDL(전체 행 삭제·구조 유지·ROLLBACK 불가), `DROP`은 DDL(테이블 자체 삭제).

### 유제 2 정답 및 해설
- **정답**:
  1. `GRANT UPDATE ON PRODUCT TO PARK WITH GRANT OPTION;`
  2. `REVOKE GRANT OPTION FOR UPDATE ON PRODUCT FROM PARK;`
- **풀이**: 권한 자체를 남기고 위임 권한만 회수할 때는 `REVOKE GRANT OPTION FOR ...` 구문을 사용한다.

### 유제 3 정답 및 해설
- **정답**: (1) **X**, (2) **O**, (3) **X**
- **풀이**:
  1. 뷰는 물리적으로 데이터를 저장하지 않는 **가상 테이블**이다.
  2. 인덱스가 많으면 데이터 변경(DML) 시 모든 인덱스를 갱신해야 하므로 쓰기 성능이 저하된다.
  3. 트리거 내부에서는 `COMMIT`, `ROLLBACK` 등의 TCL 문을 사용할 수 없다.

---

### 최종 미션 1 정답 및 해설
- **정답**:
  1. `ALTER TABLE STUDENT DROP COLUMN phone;`
  2. `ALTER TABLE STUDENT MODIFY major VARCHAR(30);`
  3. `REVOKE DELETE ON STUDENT FROM DEV_USER CASCADE;`
- **풀이**: 컬럼 삭제는 `ALTER TABLE ... DROP COLUMN`, 타입 변경은 `MODIFY`, 연쇄 권한 회수는 `REVOKE ... FROM ... CASCADE`를 사용한다.

### 최종 미션 2 정답 및 해설
- **정답**: (1) **`TRIGGER`**, (2) **`AFTER`**, (3) **`ROW`**, (4) **`NEW`** (또는 `:NEW`)
- **풀이**: 삽입 **직후**이므로 `AFTER`, 각 행마다 실행하는 행 트리거는 `FOR EACH ROW`, 새로 삽입된 행의 컬럼을 참조할 때는 `NEW` (Oracle 표기 `:NEW`)를 사용한다.

### 최종 미션 3 정답 및 해설
- **정답**:
  1. 실행 결과:
     | id | cnt_all | cnt_price |
     | :---: | :---: | :---: |
     | 1 | 2 | 1 |
     | 2 | 1 | 1 |
     | 3 | 1 | 0 |
  2. **`400`**
- **풀이**:
  1. `LEFT OUTER JOIN` 결과:
     - `id=1`: `(1, 101, 500)`, `(1, 102, NULL)` $\implies$ `cnt_all = 2`, `cnt_price = 1` (`NULL` 제외)
     - `id=2`: `(2, 103, 300)` $\implies$ `cnt_all = 1`, `cnt_price = 1`
     - `id=3`: `(3, NULL, NULL)` $\implies$ `cnt_all = 1` (`COUNT(*)`는 `NULL` 행도 카운트), `cnt_price = 0`
  2. `AVG(price)`는 `NULL`을 제외하고 `(500 + 300) / 2 = 400`을 계산한다.
