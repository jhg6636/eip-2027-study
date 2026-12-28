# Day 22. Java 낚시 ② — `try-catch-finally`, `String` 풀, 컬렉션·싱글톤·람다 코드

> **학습 목표:** Java 예외 처리의 `finally` 실행·`return` 확정 시점, `String` Constant Pool(`==` vs `.equals()`)과 불변성, 컬렉션(`List`/`Set`/`Map`)의 핵심 함정, 싱글톤·람다 코드를 정확히 추적한다.  
> **권장 소요 시간:** 약 40분 (개념 및 필수 예제 20분 + 유제 및 최종 미션 20분)

---

## 1. 핵심 개념 정리 (기본 정석)

### 1-1. 예외 처리(`try-catch-finally`)와 `return` 시점 낚시

Java 예외 처리에서 실기 시험이 노리는 함정은 세 가지다.

1. **`catch` 매칭 순서:** 위에서 아래로 검사하며 **가장 먼저 타입이 일치하는 `catch` 1개만** 실행된다. (하위 예외가 상위 예외 `Exception`보다 위에 와야 컴파일 가능)
2. **`finally` 무조건 실행:** `try`나 `catch`에서 예외가 발생하든, `return` 문을 만나든 **메서드가 호출자로 돌아가기 직전에 `finally`가 반드시 실행**된다(`System.exit()` 제외).
3. **`return` 값 확정 시점 (JLS §14.20.2):**
   - `try`나 `catch`에서 `return x;`를 만나면, **`x`의 현재 값을 반환값으로 먼저 복사·확정한 뒤 `finally`를 실행**한다. 따라서 `finally` 안에서 기본형 지역 변수 `x`를 수정해도 **반환값은 바뀌지 않는다**.
   - 단, `finally` 블록 안에 직접 `return` 문이 있다면 기존 반환값(및 던져진 예외)을 **덮어쓴다**.

> **[필수 예제 1-1]**  
> 다음 Java 코드의 실행 결과를 쓰시오.
> ```java
> public class Main {
>     static int test() {
>         int x = 10;
>         try {
>             int r = 5 / 0;
>             x += r;
>         } catch (ArithmeticException e) {
>             x += 5;
>             return x;
>         } finally {
>             x += 100;
>             System.out.print(x + " ");
>         }
>         return x;
>     }
>
>     public static void main(String[] args) {
>         System.out.println(test());
>     }
> }
> ```

> **[모범 풀이]**  
> 1. `try`에서 `5 / 0`으로 `ArithmeticException`이 발생해 `catch`로 이동한다.  
> 2. `catch`에서 `x = 10 + 5 = 15`가 되고, `return x;` 시점에 반환값 **`15`가 확정**된다.  
> 3. 반환 직전 `finally`가 실행되어 `x = 15 + 100 = 115`가 되고 **`115 `**가 먼저 출력된다.  
> 4. `finally` 종료 후 확정된 반환값 **`15`**가 `main`의 `println`에 전달되어 출력된다.  
> - **출력 결과:** `115 15`

---

### 1-2. `String` Constant Pool (`==` vs `.equals()`)과 불변성(Immutability)

Java에서 `==`는 **객체의 메모리 주소(참조) 비교**, `.equals()`는 **문자열 내용(값) 비교**이다.

| 생성 방식 | 메모리 위치 | `==` 비교 결과 |
| :--- | :--- | :--- |
| `String s1 = "JAVA";`<br>`String s2 = "JAVA";` | **String Constant Pool** (동일 객체 공유) | `s1 == s2` → **`true`** |
| `String s3 = new String("JAVA");` | 일반 **Heap 영역** (매번 새 객체 생성) | `s1 == s3` → **`false`** |
| `String s4 = "JA" + "VA";` | 컴파일 타임 상수 결합 → **Constant Pool 공유** | `s1 == s4` → **`true`** |
| `String s5 = s1 + "";` | 런타임 변수 결합 → 일반 **Heap 새 객체** | `s1 == s5` → **`false`** |

또한 `String`은 **불변(Immutable)** 객체다. `s1.concat("21")`, `s1.toLowerCase()`, `s1.replace(...)` 등은 새 `String`을 반환할 뿐, 반환값을 변수에 다시 대입하지 않으면 **원본 `s1`은 전혀 변하지 않는다**.

> **[필수 예제 1-2]**  
> 다음 Java 코드의 실행 결과를 쓰시오.
> ```java
> public class Main {
>     public static void main(String[] args) {
>         String s1 = "JAVA";
>         String s2 = "JAVA";
>         String s3 = new String("JAVA");
>         String s4 = "JA" + "VA";
>         s1.concat("21");
>         System.out.println((s1 == s2) + " " + (s1 == s3) + " " + (s1 == s4) + " " + s1.equals(s3) + " " + s1);
>     }
> }
> ```

> **[모범 풀이]**  
> - `s1 == s2`: 같은 문자열 풀 참조 → **`true`**  
> - `s1 == s3`: `new String`은 힙에 새 객체 생성 → **`false`**  
> - `s1 == s4`: `"JA" + "VA"`는 컴파일 타임 상수식으로 `"JAVA"`와 동일 풀 참조 → **`true`**  
> - `s1.equals(s3)`: 내용 비교 → **`true`**  
> - `s1`: `s1.concat("21")`의 결과를 대입하지 않았으므로 불변 객체 `s1`은 그대로 **`JAVA`**  
> - **출력 결과:** `true false true true JAVA`

---

### 1-3. 컬렉션 프레임워크 (`List` / `Set` / `Map`) 핵심 함정

| 인터페이스 | 대표 구현체 | 순서 유지 | 중복 허용 | 실기 핵심 포인트 |
| :---: | :--- | :---: | :---: | :--- |
| **`List`** | `ArrayList`, `LinkedList` | O | O | `List<Integer>`에서 `remove(1)`은 **인덱스 1** 삭제! |
| **`Set`** | `HashSet`, `TreeSet` | X (`TreeSet`은 정렬) | **X** | 중복 원소 `add` 시 무시됨 (크기 변화 없음) |
| **`Map`** | `HashMap`, `TreeMap` | X (`TreeMap`은 Key 정렬) | Key **X**, Value O | 동일 Key로 `put` 시 **기존 Value 덮어쓰기** |

- **`ArrayList.remove()` 오버로딩 함정:** `List<Integer>`에는 `remove(int index)`와 `remove(Object o)`가 공존한다. `list.remove(1)`을 호출하면 오토박싱보다 기본형 `int` 매칭이 우선하므로 **값 `1`이 아니라 1번 인덱스 원소가 삭제**된다.

> **[필수 예제 1-3]**  
> 다음 Java 코드의 실행 결과를 쓰시오.
> ```java
> import java.util.*;
>
> public class Main {
>     public static void main(String[] args) {
>         List<Integer> list = new ArrayList<>();
>         list.add(10);
>         list.add(1);
>         list.add(20);
>         list.remove(1);
>
>         Map<String, Integer> map = new HashMap<>();
>         map.put("A", 1);
>         map.put("B", 2);
>         map.put("A", 5);
>
>         System.out.println(list.get(1) + " " + map.get("A") + " " + map.size());
>     }
> }
> ```

> **[모범 풀이]**  
> 1. `list`는 `[10, 1, 20]`에서 `list.remove(1)`로 인덱스 1(`1`)이 삭제되어 `[10, 20]`이 된다. 따라서 `list.get(1)`은 **`20`**이다.  
> 2. `map`에서 `"A"`를 다시 `put("A", 5)`하면 기존 값 `1`이 `5`로 덮어쓰기된다. 키는 `"A"`, `"B"` 2개뿐이므로 `map.get("A")`는 **`5`**, `map.size()`는 **`2`**이다.  
> - **출력 결과:** `20 5 2`

---

### 1-4. 싱글톤(Singleton) 패턴과 람다(Lambda) 식

1. **싱글톤 패턴:** 생성자를 `private`으로 막고 `private static` 필드에 단 하나의 인스턴스만 생성해 `public static getInstance()`로 공유한다. 따라서 `c1 = Counter.getInstance(); c2 = Counter.getInstance();`일 때 **`c1 == c2`는 `true`**이며, `c1`에서 변경한 인스턴스 필드는 `c2`에서도 그대로 보인다.
2. **람다(Lambda) 식:** 추상 메서드가 **정확히 1개**인 **함수형 인터페이스(`@FunctionalInterface`)**를 `(매개변수) -> 식` 형태로 간결하게 구현한다.

> **[필수 예제 1-4]**  
> 다음 Java 코드의 실행 결과를 쓰시오.
> ```java
> @FunctionalInterface
> interface Op {
>     int apply(int a, int b);
> }
>
> class Counter {
>     private static Counter instance = new Counter();
>     private int count = 0;
>     private Counter() {}
>     public static Counter getInstance() { return instance; }
>     public void add(int v) { count += v; }
>     public int get() { return count; }
> }
>
> public class Main {
>     public static void main(String[] args) {
>         Counter c1 = Counter.getInstance();
>         Counter c2 = Counter.getInstance();
>         c1.add(3);
>         c2.add(4);
>         Op op = (a, b) -> a * 2 + b;
>         System.out.println((c1 == c2) + " " + op.apply(c1.get(), 1));
>     }
> }
> ```

> **[모범 풀이]**  
> 1. `c1`과 `c2`는 동일한 싱글톤 객체를 가리키므로 `c1 == c2`는 **`true`**이다.  
> 2. `c1.add(3)` 후 `c2.add(4)`가 같은 `count`에 누적되어 `c1.get()`은 `3 + 4 = 7`이다.  
> 3. `op.apply(7, 1)`은 `7 * 2 + 1 =` **`15`**이다.  
> - **출력 결과:** `true 15`

---

## 2. 실무자 오답 포인트 (정석 주의)

1. **`System.out.print(f(2))`에서 `finally` 출력과 반환값 출력 순서를 뒤바꾸는 함정**  
   `print(f(2))`는 인자 `f(2)`가 **완전히 종료되어 값을 반환한 뒤**에야 `print`가 실행된다. 따라서 `f(2)` 내부의 `finally`에서 출력하는 문자가 반환값보다 **먼저** 화면에 찍힌다.
2. **`"JA" + "VA"`를 새 객체로 착각하는 함정**  
   실무에서 문자열 `+`는 `StringBuilder`를 쓴다고 알고 있어서 `"JA" + "VA"`도 새 객체라고 오해하기 쉽다. **둘 다 리터럴(컴파일 타임 상수)**이면 컴파일러가 아예 `"JAVA"`로 합쳐버려 String Pool을 공유한다(`==`가 `true`).
3. **`String` 메서드 호출 후 대입 누락을 못 보는 함정**  
   `s.concat("!")`나 `s.trim()`만 적혀 있고 `s = ...` 대입이 없는 코드를 눈으로 대충 읽으면 원본이 바뀌었다고 착각한다. 반드시 대입문(`=`) 유무를 확인하라.
4. **`List<Integer>.remove(1)`을 값 `1` 삭제로 착각하는 함정**  
   매개변수가 `int` 리터럴이면 무조건 `remove(int index)`가 호출된다. 인덱스 1의 요소가 지워지고 뒤의 요소들이 왼쪽으로 한 칸씩 당겨진다.

---

## 3. 기본 유제 (연습문제)

### 유제 1 (기초)
다음 Java 코드의 실행 결과를 쓰시오.
```java
public class Main {
    public static void main(String[] args) {
        try {
            int[] a = new int[2];
            System.out.print("1");
            a[2] = 10;
            System.out.print("2");
        } catch (ArrayIndexOutOfBoundsException e) {
            System.out.print("3");
        } catch (Exception e) {
            System.out.print("4");
        } finally {
            System.out.print("5");
        }
        System.out.print("6");
    }
}
```

### 유제 2 (표준)
다음 Java 코드의 실행 결과를 쓰시오.
```java
public class Main {
    public static void main(String[] args) {
        String a = "EIP";
        String b = new String("EIP");
        String c = "E" + "IP";
        String d = a;
        d = d + "!";
        System.out.println((a == b) + " " + (a == c) + " " + a.equals(b) + " " + a + " " + d);
    }
}
```

### 유제 3 (응용)
다음 Java 코드의 실행 결과를 쓰시오.
```java
import java.util.*;

public class Main {
    public static void main(String[] args) {
        List<Integer> list = new ArrayList<>(Arrays.asList(3, 1, 2, 1));
        list.remove(1);
        Set<Integer> set = new HashSet<>(list);
        set.add(3);
        System.out.println(list.size() + " " + list.get(1) + " " + set.size());
    }
}
```

---

## 4. 오늘의 최종 미션 (실전 기출형 종합)

### 최종 미션 1 (5점)
다음 Java 코드의 실행 결과를 쓰시오.
```java
public class Main {
    static int f(int n) {
        try {
            if (n == 0) throw new IllegalArgumentException();
            return 10 / n;
        } catch (ArithmeticException e) {
            return -1;
        } catch (Exception e) {
            return -2;
        } finally {
            System.out.print("F");
        }
    }

    public static void main(String[] args) {
        System.out.print(f(2));
        System.out.print(f(0));
    }
}
```

### 최종 미션 2 (5점)
다음 Java 코드의 실행 결과를 쓰시오.
```java
import java.util.*;

@FunctionalInterface
interface Calc {
    int run(int x, int y);
}

class Store {
    private static Store inst = new Store();
    private Map<String, Integer> map = new HashMap<>();
    private Store() {}
    public static Store get() { return inst; }
    public void put(String k, int v) { map.put(k, v); }
    public int getVal(String k) { return map.get(k); }
    public int size() { return map.size(); }
}

public class Main {
    public static void main(String[] args) {
        Store s1 = Store.get();
        Store s2 = Store.get();
        s1.put("k1", 10);
        s2.put("k2", 20);
        s2.put("k1", 30);
        Calc c = (x, y) -> x + y * 2;
        System.out.println((s1 == s2) + " " + s1.size() + " " + c.run(s1.getVal("k1"), s2.getVal("k2")));
    }
}
```

### 최종 미션 3 (5점 — 누적 복습: Java 바인딩 / 생성자)
다음 Java 코드의 실행 결과를 쓰시오.
```java
class A {
    int x = 5;
    A() { show(); }
    void show() { System.out.print("A" + x); }
}

class B extends A {
    int x = 10;
    B() { show(); }
    @Override
    void show() { System.out.print("B" + x); }
}

public class Main {
    public static void main(String[] args) {
        A obj = new B();
        System.out.println(" " + obj.x);
    }
}
```

---

## 정답 및 해설

### 유제 1
- **정답:** `1356`
- **해설:**
  1. `try`에서 `"1"` 출력 후 `a[2] = 10;`에서 인덱스 범위 초과(`ArrayIndexOutOfBoundsException`) 발생 → `"2"`는 실행되지 않음.
  2. 첫 번째 `catch (ArrayIndexOutOfBoundsException e)`가 매칭되어 `"3"` 출력 (`Exception` catch는 건너뜀).
  3. `finally`가 무조건 실행되어 `"5"` 출력.
  4. 예외가 정상 처리되었으므로 `try-catch-finally` 이후의 `"6"`이 출력된다.

### 유제 2
- **정답:** `false true true EIP EIP!`
- **해설:**
  - `a == b`: 리터럴(풀) vs `new String`(힙 새 객체) → **`false`**.
  - `a == c`: `"E" + "IP"`는 컴파일 타임 상수 결합으로 풀의 `"EIP"` 공유 → **`true`**.
  - `a.equals(b)`: 내용 동일 → **`true`**.
  - `d = d + "!"`은 새 문자열 `"EIP!"`를 만들어 `d`에 대입하므로, `a`는 그대로 **`EIP`**, `d`는 **`EIP!`**.

### 유제 3
- **정답:** `3 2 3`
- **해설:**
  1. `list`는 `[3, 1, 2, 1]`에서 `list.remove(1)`로 인덱스 1(`1`)이 삭제되어 `[3, 2, 1]`이 된다.
  2. 따라서 `list.size()`는 **`3`**, `list.get(1)`은 **`2`**이다.
  3. `set`은 `[3, 2, 1]`로부터 `{1, 2, 3}`으로 생성되며, 이미 존재하는 `3`을 `add(3)`해도 무시되므로 `set.size()`는 **`3`**이다.

### 최종 미션 1
- **정답:** `F5F-2`
- **해설:**
  1. `System.out.print(f(2))`를 위해 먼저 `f(2)`가 실행된다:
     - `n = 2`이므로 예외 없이 `return 10 / 2;` (`5` 확정).
     - 반환 직전 `finally`가 실행되어 **`F`**가 먼저 출력된다.
     - `f(2)`가 `5`를 반환하면 `main`의 `print`가 **`5`**를 출력한다. (현재 출력: `F5`)
  2. 다음으로 `f(0)`이 실행된다:
     - `IllegalArgumentException` 발생 → `ArithmeticException`이 아니므로 두 번째 `catch (Exception e)`로 이동해 `return -2;` 확정.
     - 반환 직전 `finally`가 실행되어 **`F`** 출력.
     - `f(0)`이 `-2`를 반환하면 `main`의 `print`가 **`-2`**를 출력한다.
  - 최종 출력: `F5F-2`.

### 최종 미션 2
- **정답:** `true 2 70`
- **해설:**
  1. 싱글톤 패턴이므로 `s1`과 `s2`는 같은 `Store` 인스턴스를 가리킨다 (`s1 == s2` → **`true`**).
  2. 같은 `map`에 `"k1"=10`, `"k2"=20` 저장 후 `"k1"=30`으로 덮어쓰기하므로 키 개수는 **`2`**개이다.
  3. `c.run(30, 20)`은 람다식 `30 + 20 * 2 =` **`70`**을 반환한다.

### 최종 미션 3 (누적 복습: Java 바인딩 / 생성자)
- **정답:** `B0B10 5`
- **해설:**
  1. `new B()` 호출 시 묵시적 `super()`로 `A()`가 먼저 실행된다.
  2. `A()` 내부 `show()` 호출은 동적 바인딩되어 `B.show()`가 실행되지만, 아직 `B.x = 10` 초기화 전이므로 기본값 `0`이 출력된다(**`B0`**).
  3. `A()` 종료 후 `B.x = 10` 초기화, 이어서 `B()` 본문의 `show()`가 실행되어 **`B10`**이 출력된다.
  4. `obj.x`는 필드이므로 참조 타입 `A` 기준 정적 바인딩되어 `A.x`인 **`5`**가 출력된다.
