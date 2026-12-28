# Unit 17: SQL 함정 ① — OUTER JOIN, NULL 3치 논리(NOT IN+NULL), COUNT(*)/COUNT(col), GROUP BY/ROLLUP/CUBE

> **소요 시간:** 35~40분 | **출제 빈도:** ★★★★★ | **실무자 주의도:** 매우 높음

## 1. 핵심 요약 & 채점 키워드

### 1.1 NULL의 3치 논리 (Three-Valued Logic: TRUE / FALSE / UNKNOWN)
- `NULL`과의 모든 비교 연산(`=`, `<>`, `<`, `>`) 및 산술 연산(`+`, `-`, `*`, `/`)의 결과는 **`NULL` (논리식에서는 `UNKNOWN`)**이다.
- `WHERE` 절은 오직 **`TRUE`**인 행만 통과시킨다 (`FALSE`와 `UNKNOWN` 모두 탈락).
- **`NOT IN` + `NULL` 필살 함정:**
  - `x NOT IN (1, NULL)` ≡ `x <> 1 AND x <> NULL` ≡ `TRUE/FALSE AND UNKNOWN` → 절대 `TRUE`가 될 수 없어 **결과 0건**!
  - 반면 `x IN (1, NULL)` ≡ `x = 1 OR x = NULL` → `x = 1`이면 `TRUE OR UNKNOWN` = `TRUE`이므로 정상 조회됨.

### 1.2 집계 함수와 NULL
- **`COUNT(*)`:** `NULL`을 포함한 **모든 행 수** 반환
- **`COUNT(col)` / `SUM(col)` / `AVG(col)` / `MAX(col)` / `MIN(col)`:** `NULL`인 행을 **제외**하고 계산
- **빈 집합(0건)에 대한 집계:**
  - `COUNT(*)` / `COUNT(col)` → **`0`** 반환 (GROUP BY 없을 때)
  - `SUM` / `AVG` / `MAX` / `MIN` → **`NULL`** 반환
- **`AVG(col)` 주의:** `NULL`은 분모에서도 제외된다! (`(10, 20, NULL)`의 `AVG`는 `30/3=10`이 아니라 `30/2=15`)

### 1.3 OUTER JOIN의 `ON` vs `WHERE`
- **`LEFT OUTER JOIN ... ON (조건)`:** 조인 조건이 맞지 않는 왼쪽 행도 유지(오른쪽은 `NULL` 패딩).
- **`WHERE` 절에 오른쪽 테이블 조건을 쓰면:** `NULL` 패딩된 행이 필터링되어 **사실상 `INNER JOIN`과 동일**해진다.

### 1.4 다차원 집계 (`ROLLUP`, `CUBE`, `GROUPING SETS`)
| 절 | 생성되는 그룹화 조합 (인자 `A, B` 기준) | 특징 |
| :--- | :--- | :--- |
| **`ROLLUP(A, B)`** | `(A, B)`, `(A)`, `()` — 총 `n+1`단계 | **순서 중요** (계층적 소계 + 총계) |
| **`CUBE(A, B)`** | `(A, B)`, `(A)`, `(B)`, `()` — 총 `2^n`단계 | **순서 무관** (모든 가능한 조합의 소계 + 총계) |
| **`GROUPING SETS(A, B)`** | `(A)`, `(B)` | 명시한 그룹만 각각 집계 (총계 미포함) |

- SQL 실행 순서: `FROM` → `WHERE` → `GROUP BY` → `HAVING` → `SELECT` → `ORDER BY`

---

## 2. 실무자 낚시/오답 포인트

1. **`LEFT OUTER JOIN` 후 `COUNT(*)` vs `COUNT(오른쪽.컬럼)`:**
   - 오른쪽 테이블에 매칭되는 행이 없어도 `LEFT OUTER JOIN`은 `NULL`로 채워진 **1개의 행**을 만든다.
   - 따라서 매칭 0건인 그룹에서 `COUNT(*)`는 `0`이 아니라 **`1`**이 나오고, `COUNT(오른쪽.컬럼)`을 써야 **`0`**이 나온다!
2. **`GROUP BY` 없는 집계 쿼리 vs `GROUP BY` 있는 쿼리의 0건 반환 차이:**
   - `SELECT COUNT(*) FROM EMP WHERE 1=0;` → 결과 **1행 (`0`)**
   - `SELECT dno, COUNT(*) FROM EMP WHERE 1=0 GROUP BY dno;` → 결과 **0행** (그룹 자체가 없음)
3. **`HAVING` 절의 오용:**
   - `HAVING`은 `GROUP BY` 이후 그룹에 대한 필터링이지만, `GROUP BY` 없이 집계 함수 조건으로 단독 사용할 수도 있다. 단, `SELECT` 절의 별칭(Alias)은 표준 SQL에서 `WHERE`/`GROUP BY`/`HAVING`에서 참조할 수 없다 (`ORDER BY`에서만 가능).
4. **`NATURAL JOIN` 및 `USING`:**
   - `NATURAL JOIN`은 이름이 같은 **모든** 컬럼을 자동 등가 조인하며, 조인 컬럼에 **테이블 별칭(`a.id`)을 붙이면 오류**가 발생한다.

---

## 3. 확인 문제 (3문항)

### 문제 1 (`NOT IN` + `NULL` 함정)
테이블 `T1`과 `T2`의 데이터가 다음과 같을 때, 아래 두 SQL의 실행 결과(정수)를 각각 쓰시오.

- `T1(id)`: `1`, `2`, `3`
- `T2(id)`: `1`, `NULL`

```sql
-- [SQL 1]
SELECT COUNT(*) FROM T1 WHERE id IN (SELECT id FROM T2);

-- [SQL 2]
SELECT COUNT(*) FROM T1 WHERE id NOT IN (SELECT id FROM T2);
```

---

### 문제 2 (`LEFT OUTER JOIN` + `COUNT(*)` vs `COUNT(col)`)
다음 두 테이블에 대해 아래 SQL을 실행했을 때 출력되는 결과 테이블(모든 행과 열)을 작성하시오.

**DEPT**
| dno |
| :---: |
| 10 |
| 20 |
| 30 |

**EMP**
| eno | dno | sal |
| :---: | :---: | :---: |
| 1 | 10 | 100 |
| 2 | 10 | NULL |
| 3 | 20 | 200 |

```sql
SELECT d.dno, COUNT(*) AS cnt_all, COUNT(e.sal) AS cnt_sal, AVG(e.sal) AS avg_sal
FROM DEPT d
LEFT OUTER JOIN EMP e ON d.dno = e.dno
GROUP BY d.dno
ORDER BY d.dno;
```

---

### 문제 3 (`ROLLUP` vs `CUBE` vs `GROUPING SETS` 행 수)
테이블 `SALES(region, category, amt)`에서 `region`의 고유값이 2개(`서울`, `부산`), `category`의 고유값이 3개(`전자`, `의류`, `식품`)이며, 모든 `(region, category)` 조합 6개에 데이터가 최소 1건씩 존재한다. 다음 각 절을 `GROUP BY`에 적용했을 때 반환되는 **총 행 수**를 각각 구하시오.
1. `GROUP BY ROLLUP(region, category)`
2. `GROUP BY CUBE(region, category)`
3. `GROUP BY GROUPING SETS(region, category)`

---

## 4. 정답 및 해설

### 문제 1 정답
- **[SQL 1]:** `1`
- **[SQL 2]:** `0`

**해설:**
- `[SQL 1]`: `id IN (1, NULL)` ≡ `id = 1 OR id = NULL`. `id=1`일 때 `TRUE OR UNKNOWN = TRUE`이므로 1건 반환.
- `[SQL 2]`: `id NOT IN (1, NULL)` ≡ `id <> 1 AND id <> NULL`. 모든 행에 대해 `id <> NULL`이 `UNKNOWN`이므로 `AND` 결과가 `FALSE` 또는 `UNKNOWN`이 되어 **0건** 반환.

---

### 문제 2 정답
| dno | cnt_all | cnt_sal | avg_sal |
| :---: | :---: | :---: | :---: |
| 10 | 2 | 1 | 100 |
| 20 | 1 | 1 | 200 |
| 30 | 1 | 0 | NULL |

**해설:**
- `dno=10`: 조인 결과 2행 `(10, 100)`, `(10, NULL)`. `COUNT(*)=2`, `COUNT(e.sal)=1`(NULL 제외), `AVG(e.sal)=100/1=100`.
- `dno=20`: 조인 결과 1행 `(20, 200)`. `COUNT(*)=1`, `COUNT(e.sal)=1`, `AVG=200`.
- `dno=30`: `LEFT OUTER JOIN`으로 NULL 패딩된 1행 `(30, NULL)` 생성 → **`COUNT(*)=1`**, `COUNT(e.sal)=0`, `AVG(e.sal)=NULL`.

---

### 문제 3 정답
1. `ROLLUP`: **9행**
2. `CUBE`: **12행**
3. `GROUPING SETS`: **5행**

**해설:**
1. `ROLLUP(region, category)`: `(region, category)` 6행 + `(region)` 소계 2행 + `()` 총계 1행 = **9행**
2. `CUBE(region, category)`: `(region, category)` 6행 + `(region)` 2행 + `(category)` 3행 + `()` 1행 = **12행**
3. `GROUPING SETS(region, category)`: `(region)` 2행 + `(category)` 3행 = **5행**

---

## 5. 플래시카드 키워드 (JSON)

```json
[
  {
    "q": "서브쿼리 결과에 NULL이 포함된 경우 WHERE col NOT IN (서브쿼리)의 실행 결과는?",
    "a": "0건 (col <> NULL이 UNKNOWN이 되어 AND 연산 전체가 TRUE가 될 수 없음)"
  },
  {
    "q": "AVG(sal) 계산 시 sal 값이 (100, 200, NULL)이라면 결과는 얼마인가?",
    "a": "150 (NULL은 집계 대상과 분모 모두에서 제외됨)"
  },
  {
    "q": "LEFT OUTER JOIN에서 매칭되는 오른쪽 행이 없는 그룹에 대해 COUNT(*)와 COUNT(오른쪽.컬럼)의 결과는?",
    "a": "COUNT(*)는 1 (NULL 패딩 행 포함), COUNT(오른쪽.컬럼)은 0"
  },
  {
    "q": "GROUP BY ROLLUP(A, B)와 CUBE(A, B)가 생성하는 그룹화 조합의 차이는?",
    "a": "ROLLUP은 (A,B), (A), () 3단계(순서 중요), CUBE는 (A,B), (A), (B), () 4단계(모든 조합)"
  },
  {
    "q": "표준 SQL의 논리적 실행 순서는?",
    "a": "FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY"
  }
]
```
