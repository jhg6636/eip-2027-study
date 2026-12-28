# Unit 22: Java 낚시 ② — `try-catch-finally`, String 풀, 컬렉션/싱글톤/람다 코드

> **소요 시간:** 35분 | **출제 빈도:** ★★★★☆ | **실무자 주의도:** 높음

## 1. 핵심 요약 & 채점 키워드

### 1) `try-catch-finally` 예외 흐름
- `finally` 블록은 예외 발생 여부 및 `try`/`catch` 내부의 `return` 여부와 무관하게 **무조건 실행**된다 (`System.exit(0)` 제외).
- **`return`과 `finally`의 상호작용:**
  - `try { return x; } finally { x = 99; }`: 기본형(primitive) 반환값은 `return x;` 시점에 이미 스택에 복사되므로 **변경 전 `x`가 반환**된다.
  - `finally` 내부에 `return`이 있으면 `try`/`catch`의 반환값이나 예외를 **덮어쓴다**.
- 다중 `catch`는 **하위(구체적) 예외 → 상위(일반적) 예외** 순으로 배치해야 한다 (역순 시 컴파일 에러).

### 2) `String` 상수 풀(String Constant Pool) & 불변성
- **리터럴 생성** (`String a = "abc"; String b = "abc";`): 상수 풀에서 동일 객체 공유 → `a == b`는 **`true`**.
- **`new` 생성** (`String c = new String("abc");`): 힙(Heap)에 새 객체 할당 → `a == c`는 **`false`**, `a.equals(c)`는 **`true`**.
- **컴파일 타임 상수 폴딩:** `"ab" + "c"`는 컴파일 시 `"abc"` 리터럴로 합쳐져 `==` 비교 시 `true`. 반면 변수 결합 `s + "c"`는 런타임에 `StringBuilder`로 새 객체를 생성하므로 `==` 비교 시 `false`.
- **불변(Immutable):** `s.toUpperCase()`, `s.concat("!")` 등은 새 문자열을 반환할 뿐 원본 `s`를 바꾸지 않는다.

### 3) 컬렉션(Collection) & 싱글톤(Singleton) & 람다(Lambda)
- **`ArrayList<Integer>` 함정:** `remove(int index)`가 `remove(Object o)`보다 우선 매칭된다. `list.remove(1)`은 값 `1`이 아니라 **인덱스 `1`**을 삭제한다.
- **`Set` / `Map`:** `HashSet`은 중복 제거, `HashMap.put(k, v)`는 동일 키가 있으면 값을 덮어쓴다.
- **싱글톤 패턴(Singleton):** `private static` 인스턴스 + `private` 생성자 + `public static getInstance()`. 여러 참조 변수가 **단일 객체와 그 필드 상태를 공유**(`s1 == s2`는 `true`).
- **람다 & 함수형 인터페이스:** 추상 메서드가 정확히 1개인 인터페이스(`@FunctionalInterface`)를 `(args) -> body`로 구현.

---

## 2. 실무자 낚시/오답 포인트

1. **`finally`에서 지역 변수 수정해도 반환값 안 바뀜:** `try { return x; } finally { x += 10; }`에서 `x += 10`이 실행되기는 하지만, 반환값은 이미 확정된 원래 `x`다. (반면 `finally` 안에 `return`이 있으면 덮어씀)
2. **`Integer` 리스트의 `remove(1)`:** 값 `1`을 지운다고 착각하기 쉽다. 값 `1`을 지우려면 `remove(Integer.valueOf(1))`이어야 한다.
3. **싱글톤 상태 누적:** 기출에서 `Singleton a = Singleton.getInstance(); Singleton b = Singleton.getInstance();` 후 `a.inc(); b.inc();`를 호출해 두 변수가 같은 `count`를 공유하는지 묻는 패턴이 단골이다.
4. **Java `boolean` 출력 형식:** `System.out.println(a == b)`는 소문자 `true`/`false`를 출력한다 (Python의 `True`/`False`와 혼동 금지).

---

## 3. 확인 문제 (3문항)

### 문제 1
다음 Java 프로그램의 실행 결과를 쓰시오.

```java
public class Main {
    static int test() {
        int x = 10;
        try {
            int y = x / 0;
            return y;
        } catch (ArithmeticException e) {
            x += 5;
            return x;
        } finally {
            x += 100;
            System.out.println("F:" + x);
        }
    }

    public static void main(String[] args) {
        System.out.println("R:" + test());
    }
}
```

### 문제 2
다음 Java 프로그램의 실행 결과를 쓰시오.

```java
class Counter {
    private static Counter instance = null;
    private int count = 0;

    private Counter() {}

    public static Counter getInstance() {
        if (instance == null) {
            instance = new Counter();
        }
        return instance;
    }

    public void add(int n) { count += n; }
    public int get() { return count; }
}

public class Main {
    public static void main(String[] args) {
        String s1 = "Java";
        String s2 = "Ja" + "va";
        String s3 = new String("Java");
        s1.concat("21");

        Counter c1 = Counter.getInstance();
        Counter c2 = Counter.getInstance();
        c1.add(3);
        c2.add(4);

        System.out.println((s1 == s2) + " " + (s1 == s3) + " " + s1.equals(s3));
        System.out.println(s1 + " " + (c1 == c2) + " " + c1.get());
    }
}
```

### 문제 3
다음 Java 프로그램의 실행 결과를 쓰시오.

```java
import java.util.*;

@FunctionalInterface
interface Calc {
    int apply(int a, int b);
}

public class Main {
    public static void main(String[] args) {
        List<Integer> list = new ArrayList<>(Arrays.asList(10, 20, 30, 10));
        list.remove(1);
        Set<Integer> set = new HashSet<>(list);

        Calc op = (a, b) -> a * 2 + b;
        System.out.println(list.size() + " " + set.size() + " " + op.apply(list.get(1), set.size()));
    }
}
```

---

## 4. 정답 및 해설

### 문제 1 정답
```text
F:115
R:15
```
**해설:**
- `x / 0`에서 `ArithmeticException` 발생 → `catch` 블록 진입.
- `x += 5`로 `x`는 `15`가 되고 `return x;`의 반환값 `15`가 먼저 확정된다.
- 반환 직전 `finally` 실행: `x += 100`으로 지역 변수 `x`는 `115`가 되어 `F:115` 출력.
- 메서드는 앞서 확정된 `15`를 반환하므로 `R:15` 출력.

### 문제 2 정답
```text
true false true
Java true 7
```
**해설:**
- `s2 = "Ja" + "va"`는 컴파일 타임 상수 폴딩으로 `"Java"` 리터럴과 동일 객체 → `s1 == s2`는 `true`.
- `s3 = new String("Java")`는 힙에 새 객체 → `s1 == s3`는 `false`, 내용 비교 `s1.equals(s3)`는 `true`.
- `s1.concat("21")`은 결과를 대입하지 않았고 `String`은 불변이므로 `s1`은 그대로 `"Java"`.
- `Counter`는 싱글톤이므로 `c1 == c2`는 `true`이며 같은 `count`를 공유 → `3 + 4 = 7`.

### 문제 3 정답
```text
3 2 62
```
**해설:**
- 초기 `list` = `[10, 20, 30, 10]`.
- `list.remove(1)`은 **인덱스 1**의 요소 `20`을 삭제 → `list` = `[10, 30, 10]`, `list.size()` = `3`.
- `set = new HashSet<>(list)` → 중복 `10` 제거되어 `{10, 30}`, `set.size()` = `2`.
- `list.get(1)` = `30`, `set.size()` = `2` → `op.apply(30, 2)` = `30 * 2 + 2` = `62`.

---

## 5. 플래시카드 키워드 (JSON)

```json
[
  {
    "q": "Java try 블록에서 기본형 x를 return하고 finally에서 x를 수정하면 반환값은?",
    "a": "finally에서 수정하기 전, return 시점에 확정된 원래 x 값이 반환됨 (단, finally에 return이 있으면 덮어씀)"
  },
  {
    "q": "Java String 비교에서 == 와 .equals() 의 차이는?",
    "a": "==는 객체 참조(주소) 비교, .equals()는 문자열 내용(값) 비교"
  },
  {
    "q": "ArrayList<Integer>에서 list.remove(1) 을 호출하면 무엇이 삭제되는가?",
    "a": "값 1이 아니라 인덱스 1의 요소가 삭제됨 (remove(int)가 우선 매칭)"
  },
  {
    "q": "Java 싱글톤(Singleton) 패턴의 3가지 핵심 구현 요소는?",
    "a": "private static 인스턴스 변수, private 생성자, public static getInstance() 메서드"
  },
  {
    "q": "Java @FunctionalInterface 의 조건은?",
    "a": "추상 메서드를 정확히 1개만 가지는 인터페이스 (람다식으로 구현 가능)"
  }
]
```
