# Day 17. SQL 함정 ① — OUTER JOIN, NULL 3치 논리(NOT IN+NULL), COUNT(*)/COUNT(col), GROUP BY/ROLLUP/CUBE

> **학습 목표**: 정보처리기사 실기 SQL 문제에서 백엔드 실무자도 가장 많이 틀리는 `OUTER JOIN`, `NULL` 3치 논리(`NOT IN`), `COUNT(*)` vs `COUNT(col)`, `ROLLUP/CUBE` 함정을 완벽히 정복한다.  
> **권장 소요 시간**: 약 40분

---

## 1. 핵심 개념 정리 (기본 정석)

### 1-1. `OUTER JOIN`과 `ON` 절 vs `WHERE` 절 필터링 함정

`INNER JOIN`은 양쪽 테이블에 매칭되는 행만 반환하지만, **`LEFT OUTER JOIN`**은 왼쪽 테이블의 모든 행을 유지하며 오른쪽 테이블에 매칭되는 행이 없으면 오른쪽 컬럼을 모두 **`NULL`**로 채워 1행을 생성한다.

#### `OUTER JOIN` 2대 실전 함정
1. **`LEFT OUTER JOIN` 후 `COUNT(*)` vs `COUNT(오른쪽_컬럼)`**:
   - 매칭이 없어 오른쪽 컬럼이 `NULL`로 채워진 행도 **엄연히 1개의 행**이다.
   - 따라서 `COUNT(*)`는 그 행을 **1로 센다**. 매칭된 실제 건수(`0`)를 세려면 반드시 **`COUNT(오른쪽_컬럼)`**을 써야 한다.
2. **`ON` 절 조건 vs `WHERE` 절 조건**:
   - `ON` 절에 오른쪽 테이블 조건을 쓰면: 조인 매칭 시에만 필터링하고, 매칭 안 된 왼쪽 행은 **`NULL`로 채워 유지**한다.
   - `WHERE` 절에 오른쪽 테이블 조건(`WHERE B.col = 'Y'`)을 쓰면: 조인 완료 후 `B.col`이 `NULL`인 행이 탈락하여 **사실상 `INNER JOIN`으로 변질**된다.

> **채점 키워드**: `LEFT OUTER JOIN(매칭 없으면 NULL 행 유지)`, `COUNT(*)(NULL 행 포함)`, `COUNT(col)(NULL 제외)`, `WHERE 절 필터링 시 INNER JOIN화`

---

**[필수 예제 1-1]**  
다음 두 테이블 `DEPT`와 `EMP`에 대해 아래 SQL 쿼리를 실행한 결과를 쓰시오.

- `DEPT(dept_id, dname)`: `(10, '개발')`, `(20, '기획')`, `(30, '인사')`
- `EMP(emp_id, dept_id)`: `(1, 10)`, `(2, 10)`, `(3, 20)`

```sql
SELECT D.dept_id, COUNT(*) AS c1, COUNT(E.emp_id) AS c2
FROM DEPT D
LEFT OUTER JOIN EMP E ON D.dept_id = E.dept_id
GROUP BY D.dept_id
ORDER BY D.dept_id;
```

**[모범 풀이]**  
1. `LEFT OUTER JOIN` 중간 결과 (총 4행):
   - `(10, '개발', 1, 10)`
   - `(10, '개발', 2, 10)`
   - `(20, '기획', 3, 20)`
   - `(30, '인사', NULL, NULL)`  $\leftarrow$ 매칭 없으나 왼쪽 `30` 유지!
2. `GROUP BY D.dept_id` 집계:
   - `dept_id = 10`: 2행 모두 `emp_id` 존재 $\implies$ `c1 = 2, c2 = 2`
   - `dept_id = 20`: 1행 `emp_id` 존재 $\implies$ `c1 = 1, c2 = 1`
   - `dept_id = 30`: 1행 존재하지만 `E.emp_id`는 `NULL` $\implies$ `c1 = 1`, `c2 = 0`

| dept_id | c1 | c2 |
| :---: | :---: | :---: |
| 10 | 2 | 2 |
| 20 | 1 | 1 |
| 30 | **1** | **0** |

---

### 1-2. `NULL`의 3치 논리(Three-Valued Logic)와 `NOT IN` + `NULL` 함정

SQL에서 `NULL`은 "알 수 없는 값(Unknown)"을 의미하며, 논리 연산 결과는 `TRUE`, `FALSE`, **`UNKNOWN`**의 3가지 값을 가진다. `WHERE` 절은 오직 **`TRUE`인 행만 통과**시킨다(`FALSE`와 `UNKNOWN`은 모두 탈락).

#### 3치 논리 핵심 진리표
| 연산 | 결과 |
| :--- | :--- |
| `NULL = NULL`, `NULL <> 10`, `10 > NULL` | 모두 **`UNKNOWN`** (`IS NULL` / `IS NOT NULL`만 사용 가능) |
| `TRUE AND UNKNOWN` | **`UNKNOWN`** |
| `FALSE AND UNKNOWN` | **`FALSE`** |
| `TRUE OR UNKNOWN` | **`TRUE`** |
| `FALSE OR UNKNOWN` | **`UNKNOWN`** |

#### `NOT IN` + `NULL` 폭탄 원리 (실기 최빈출 함정)
서브쿼리 결과에 `NULL`이 **단 하나라도 포함**되어 있으면:
- **`x IN (1, 2, NULL)`** $\equiv$ `x = 1 OR x = 2 OR x = NULL`
  - `x = 1`이면 `TRUE OR FALSE OR UNKNOWN` = **`TRUE`** (정상 반환!)
  - `x = 3`이면 `FALSE OR FALSE OR UNKNOWN` = `UNKNOWN` (탈락)
- **`x NOT IN (1, 2, NULL)`** $\equiv$ `x <> 1 AND x <> 2 AND x <> NULL`
  - `x = 1`이면 `FALSE AND TRUE AND UNKNOWN` = `FALSE` (탈락)
  - `x = 3`이면 `TRUE AND TRUE AND UNKNOWN` = **`UNKNOWN`** (탈락!)
  - **결론**: 어떤 값이든 `TRUE`가 될 수 없으므로 **무조건 0건(공집합) 반환!** (대안: `NOT EXISTS` 사용 또는 서브쿼리에 `WHERE col IS NOT NULL` 추가)

> **채점 키워드**: `3치 논리(TRUE/FALSE/UNKNOWN)`, `NOT IN + NULL = 0건 반환`, `IS NULL`, `NOT EXISTS`

---

**[필수 예제 1-2]**  
테이블 `T1(a)`에 `{1, 2, 3}`, 테이블 `T2(b)`에 `{1, NULL}`이 저장되어 있다. 다음 두 쿼리의 실행 결과를 각각 구하시오.

```sql
-- [쿼리 1]
SELECT COUNT(*) FROM T1 WHERE a IN (SELECT b FROM T2);

-- [쿼리 2]
SELECT COUNT(*) FROM T1 WHERE a NOT IN (SELECT b FROM T2);
```

**[모범 풀이]**  
- **[쿼리 1]**: `a = 1 OR a = NULL`과 같다. `a = 1`일 때 `TRUE OR UNKNOWN = TRUE`가 되어 1행이 통과한다. 결과: **`1`**
- **[쿼리 2]**: `a <> 1 AND a <> NULL`과 같다. `a = 1`은 `FALSE`, `a = 2, 3`은 `TRUE AND UNKNOWN = UNKNOWN`이 되어 단 한 행도 `WHERE` 절을 통과하지 못한다. 결과: **`0`**

---

### 1-3. 집계 함수 `NULL` 처리와 `GROUP BY` / `ROLLUP` / `CUBE`

#### 집계 함수와 산술 연산의 `NULL` 처리 규칙
- **행 내부 산술 연산**: `10 + NULL = NULL` (피연산자 중 하나라도 `NULL`이면 결과는 `NULL`).
- **집계 함수**:
  - `COUNT(*)`: **`NULL` 포함** 전체 행 개수.
  - `COUNT(col)`, `SUM(col)`, `AVG(col)`, `MAX(col)`, `MIN(col)`: **`NULL` 제외** 후 계산!
  - 특히 **`AVG(col)`**은 전체 행 수가 아니라 **`NULL`이 아닌 행 수로 나눈다**.
  - 집계 대상이 0건(또는 모두 `NULL`)일 때: `COUNT(*)` = `0`, `SUM/AVG/MAX/MIN` = **`NULL`**.

#### 다차원 집계 함수 (`ROLLUP`, `CUBE`, `GROUPING SETS`)
$N$개 컬럼 기준 그룹핑 조합 비교:

| 함수 | 생성되는 그룹핑 조합 (2개 컬럼 `A, B` 기준) | 조합 수 | 특징 |
| :--- | :--- | :---: | :--- |
| **`ROLLUP(A, B)`** | `(A, B)`, `(A)`, `()` | $N + 1$ | 계층적 소계. **인수 순서에 따라 결과 달라짐** |
| **`CUBE(A, B)`** | `(A, B)`, `(A)`, `(B)`, `()` | $2^N$ | 가능한 모든 조합의 다차원 소계. **인수 순서 무관** |
| **`GROUPING SETS(A, B)`** | `(A)`, `(B)` | 지정 개수 | 지정된 개별 그룹핑 결과를 `UNION ALL`로 결합 |

- SQL 논리적 실행 순서: **`FROM` $\to$ `WHERE` $\to$ `GROUP BY` $\to$ `HAVING` $\to$ `SELECT` $\to$ `ORDER BY`**

> **채점 키워드**: `AVG(NULL 제외 분모)`, `ROLLUP(계층적 소계, N+1)`, `CUBE(모든 조합, 2^N)`, `GROUPING SETS`, `FROM-WHERE-GROUP BY-HAVING-SELECT-ORDER BY`

---

**[필수 예제 1-3]**  
테이블 `SCORE(id, val)`에 `(1, 10), (2, 20), (3, NULL), (4, 30)` 4행이 저장되어 있을 때, 다음 쿼리의 실행 결과를 구하시오.

```sql
SELECT COUNT(*) AS c1, COUNT(val) AS c2, SUM(val) AS s1, AVG(val) AS a1, AVG(COALESCE(val, 0)) AS a2
FROM SCORE;
```

**[모범 풀이]**  
- `c1 = COUNT(*)` = `NULL` 포함 4행 $\implies$ **`4`**
- `c2 = COUNT(val)` = `NULL` 제외 3행 (`10, 20, 30`) $\implies$ **`3`**
- `s1 = SUM(val)` = $10 + 20 + 30$ $\implies$ **`60`**
- `a1 = AVG(val)` = `NULL` 제외 3개로 나눔 $\implies \frac{60}{3} = \mathbf{20}$
- `a2 = AVG(COALESCE(val, 0))` = `NULL`을 `0`으로 치환 후 4개로 나눔 $\implies \frac{60}{4} = \mathbf{15}$

---

## 2. 실무자 오답 포인트 (정석 주의)

1. **`SUM(col + 10)`을 `SUM(col) + 10 * 전체행수`로 암산하는 실수**  
   - 행 내부의 `col + 10` 연산이 먼저 수행된다. `col`이 `NULL`인 행은 `NULL + 10 = NULL`이 되어 `SUM`에서 제외되므로, **`10`은 `NULL`이 아닌 행 수만큼만 더해진다**.
2. **`GROUP BY` 없이 집계 함수만 쓸 때 빈 테이블의 `SUM` 결과를 `0`으로 적는 실수**  
   - `WHERE` 조건에 맞는 행이 0건일 때 `SELECT COUNT(*)`는 `0`을 반환하지만, `SELECT SUM(val)`은 **`NULL`**을 반환한다. (단, `GROUP BY`가 있으면 빈 결과 집합 0행을 반환한다.)
3. **`WHERE` 절에 `SELECT` 절의 별칭(Alias)을 쓸 수 있다고 착각하는 실수**  
   - 실행 순서상 `WHERE`가 `SELECT`보다 먼저 실행되므로, `WHERE` 절에서는 `SELECT`의 별칭을 참조할 수 없다. (`ORDER BY`에서만 참조 가능).
4. **`ROLLUP(A, B)`와 `ROLLUP(B, A)`의 결과가 같다고 오해하는 실수**  
   - `CUBE(A, B)`는 순서가 무관하지만, `ROLLUP(A, B)`는 `(A, B), (A), ()`를 만들고 `ROLLUP(B, A)`는 `(B, A), (B), ()`를 만들므로 **소계 기준이 완전히 달라진다**.

---

## 3. 기본 유제 (연습문제)

### 유제 1 (기초) — `NULL` 산술 연산과 집계 함수
테이블 `T(a, b)`에 `(1, 10), (2, NULL), (3, 30)` 3행이 저장되어 있다. 다음 쿼리의 출력 결과(`r1, r2, r3`)를 구하시오.

```sql
SELECT SUM(b) AS r1, AVG(b) AS r2, SUM(b + 10) AS r3 FROM T;
```

---

### 유제 2 (표준) — `LEFT OUTER JOIN`의 `ON` 절 vs `WHERE` 절
테이블 `A(id)`에 `{1, 2, 3}`, 테이블 `B(id, flag)`에 `{(1, 'Y'), (2, 'N')}`이 저장되어 있다. 다음 두 쿼리의 반환값을 각각 구하시오.

```sql
-- [쿼리 1]
SELECT COUNT(*) FROM A LEFT OUTER JOIN B ON A.id = B.id AND B.flag = 'Y';

-- [쿼리 2]
SELECT COUNT(*) FROM A LEFT OUTER JOIN B ON A.id = B.id WHERE B.flag = 'Y';
```

---

### 유제 3 (응용) — `ROLLUP`과 `CUBE` 결과 행 수 계산
테이블 `SALES(region, item, amt)`에 아래 3행이 저장되어 있다.

| region | item | amt |
| :---: | :---: | :---: |
| 서울 | A | 100 |
| 서울 | B | 200 |
| 부산 | A | 150 |

1. `SELECT region, item, SUM(amt) FROM SALES GROUP BY ROLLUP(region, item);`의 **결과 행 수**를 구하시오.
2. `SELECT region, item, SUM(amt) FROM SALES GROUP BY CUBE(region, item);`의 **결과 행 수**를 구하시오.

---

## 4. 오늘의 최종 미션 (실전 기출형 종합)

### 최종 미션 1 (배점 5점) — `OUTER JOIN` + `NOT IN(NULL)` 복합 쿼리
다음 두 테이블 `USER_T`와 `LOG_T`가 주어졌다.

- `USER_T(uid)`: `{1, 2, 3, 4}`
- `LOG_T(lid, uid)`: `{(10, 1), (20, 1), (30, 2), (40, NULL)}`

다음 두 쿼리의 실행 결과를 각각 구하시오.

```sql
-- (1)
SELECT COUNT(*) AS cnt
FROM USER_T
WHERE uid NOT IN (SELECT uid FROM LOG_T);

-- (2)
SELECT COUNT(L.lid) AS c_lid, COUNT(*) AS c_all
FROM USER_T U LEFT OUTER JOIN LOG_T L ON U.uid = L.uid;
```

---

### 최종 미션 2 (배점 5점) — `GROUP BY` + `HAVING` + `ROLLUP`
테이블 `ORDER_T(dept, amt)`에 아래 5행이 저장되어 있다.

| dept | amt |
| :---: | :---: |
| A | 100 |
| A | 200 |
| B | 50 |
| B | NULL |
| C | 400 |

다음 쿼리의 실행 결과(행과 값)를 모두 쓰시오.

```sql
SELECT dept, SUM(amt) AS total
FROM ORDER_T
GROUP BY dept
HAVING COUNT(amt) >= 1 AND SUM(amt) >= 100
ORDER BY total DESC;
```

---

### 최종 미션 3 (배점 5점, 누적 복습 — 관계대수 & 트랜잭션)
1. 관계대수에서 조건에 맞는 **튜플(행)**을 추출하는 수평 연산 기호와, 지정한 **속성(열)**을 추출하는 수직 연산 기호의 명칭을 각각 쓰시오.
2. 즉시 갱신(Immediate Update) 회복 기법에서 체크포인트 이후에 시작해 장애 발생 전에 `COMMIT`을 완료한 트랜잭션에 대해 수행해야 하는 회복 연산(`UNDO` / `REDO` 중 선택)을 쓰시오.

---

## 정답 및 해설

### 유제 1 정답 및 해설
- **정답**: **`r1 = 40, r2 = 20, r3 = 60`**
- **풀이**:
  - `SUM(b)` = $10 + 30 = 40$ (`NULL` 제외)
  - `AVG(b)` = $\frac{10 + 30}{2} = 20$ (`NULL` 제외 2개로 나눔)
  - `b + 10`의 각 행 값은 `20, NULL, 40`이므로 `SUM(b + 10)` = $20 + 40 = 60$ (`70`이 아님에 주의!).

### 유제 2 정답 및 해설
- **정답**: **[쿼리 1] = `3`**, **[쿼리 2] = `1`**
- **풀이**:
  - **[쿼리 1]**: `ON` 절 필터링이므로 `id=1`만 `(1, 'Y')`와 매칭되고, `id=2, 3`은 오른쪽이 `NULL`로 채워져 유지된다. 총 3행.
  - **[쿼리 2]**: `LEFT OUTER JOIN` 결과 `(1, 'Y'), (2, 'N'), (3, NULL)`에 `WHERE B.flag = 'Y'`를 적용하므로 `(1, 'Y')` 1행만 통과한다.

### 유제 3 정답 및 해설
- **정답**: (1) **`6`행**, (2) **`8`행**
- **풀이**:
  1. `ROLLUP(region, item)`:
     - `(region, item)` 상세: 3행 (`서울-A`, `서울-B`, `부산-A`)
     - `(region)` 소계: 2행 (`서울`, `부산`)
     - `()` 총계: 1행
     - 합계 = $3 + 2 + 1 = 6$행.
  2. `CUBE(region, item)`:
     - 위 6행에 `(item)` 소계 2행 (`A`, `B`)이 추가되어 $6 + 2 = 8$행.

---

### 최종 미션 1 정답 및 해설
- **정답**: (1) **`0`**, (2) **`c_lid = 3, c_all = 5`**
- **풀이**:
  1. `SELECT uid FROM LOG_T` 결과는 `{1, 2, NULL}`이다. `NULL`이 포함되어 있으므로 `uid NOT IN (1, 2, NULL)`은 모든 행에 대해 `FALSE` 또는 `UNKNOWN`이 되어 **0건**이 반환된다.
  2. `USER_T LEFT OUTER JOIN LOG_T` 결과 행들:
     - `uid=1`: `(1, 10)`, `(1, 20)` $\to$ 2행 (`lid` 2개)
     - `uid=2`: `(2, 30)` $\to$ 1행 (`lid` 1개)
     - `uid=3`: `(3, NULL)` $\to$ 1행 (`lid` NULL)
     - `uid=4`: `(4, NULL)` $\to$ 1행 (`lid` NULL)
     - 총 5행이므로 `COUNT(*)` = **`5`**, `NULL`을 제외한 `COUNT(L.lid)` = **`3`**이다.

### 최종 미션 2 정답 및 해설
- **정답**:
  | dept | total |
  | :---: | :---: |
  | C | 400 |
  | A | 300 |
- **풀이**:
  - `dept='A'`: `COUNT(amt)=2`, `SUM(amt)=300` $\to$ `HAVING` 통과
  - `dept='B'`: `COUNT(amt)=1`, `SUM(amt)=50` $\to$ `SUM(amt) >= 100` 탈락
  - `dept='C'`: `COUNT(amt)=1`, `SUM(amt)=400` $\to$ `HAVING` 통과
  - `total DESC` 정렬이므로 `C (400)` $\to$ `A (300)` 순으로 출력된다.

### 최종 미션 3 정답 및 해설
- **정답**:
  1. 수평 연산: **`셀렉트(Select, σ)`**, 수직 연산: **`프로젝트(Project, π)`**
  2. **`REDO`**
- **풀이**: 체크포인트 이후 장애 전에 이미 `COMMIT`된 트랜잭션은 영속성 보장을 위해 로그를 기반으로 재실행(`REDO`)한다.
