# Day 21. Java 낚시 ① — 생성자·초기화 블록 호출 순서 및 정적 바인딩 vs 동적 바인딩

> **학습 목표:** Java 상속 계층에서의 `static`·인스턴스 초기화 블록 및 `super()`/`this()` 생성자 체이닝 순서를 정확히 추적하고, 정적 바인딩(필드·`static` 메서드)과 동적 바인딩(오버라이딩 인스턴스 메서드)의 차이를 100% 구분한다.  
> **권장 소요 시간:** 약 40분 (개념 및 필수 예제 20분 + 유제 및 최종 미션 20분)

---

## 1. 핵심 개념 정리 (기본 정석)

### 1-1. 클래스 로딩·초기화 블록·생성자 실행 순서 (상속 포함)

Java에서 자식 객체 `new Child()`를 처음 생성할 때, JVM(JLS §12.4~12.5)은 다음 **6단계 고정 순서**로 코드를 실행한다.

1. **부모 `static` 필드 초기화 및 `static { }` 블록** (클래스 로딩 시 최초 1회)
2. **자식 `static` 필드 초기화 및 `static { }` 블록** (클래스 로딩 시 최초 1회)
3. **부모 인스턴스 필드 초기화 및 `{ }` 인스턴스 블록**
4. **부모 생성자 본문**
5. **자식 인스턴스 필드 초기화 및 `{ }` 인스턴스 블록**
6. **자식 생성자 본문**

생성자 체이닝의 핵심 규칙:
- 생성자 첫 줄에 `super(...)`나 `this(...)`를 명시하지 않으면 컴파일러가 **자동으로 `super();`(부모 기본 생성자 호출)**를 삽입한다.
- `this(...)`로 같은 클래스의 다른 생성자를 호출하면, 최종 위임된 생성자에서 `super(...)`가 실행된 직후 **인스턴스 초기화 블록이 딱 1회** 실행되고, 위임된 생성자 본문 → 원래 호출된 생성자 본문 순으로 완료된다.

> **[필수 예제 1-1]**  
> 다음 Java 코드의 실행 결과를 쓰시오.
> ```java
> class Parent {
>     static { System.out.print("PS "); }
>     { System.out.print("PI "); }
>     Parent() { System.out.print("PC "); }
> }
>
> class Child extends Parent {
>     static { System.out.print("CS "); }
>     { System.out.print("CI "); }
>     Child() { this(1); System.out.print("CC0 "); }
>     Child(int x) { System.out.print("CC1 "); }
> }
>
> public class Main {
>     public static void main(String[] args) {
>         new Child();
>     }
> }
> ```

> **[모범 풀이]**  
> 1. 클래스 최초 로딩: 부모 `static` 블록 **`PS `** → 자식 `static` 블록 **`CS `**.  
> 2. `Child()` 호출 → 첫 줄 `this(1)`로 `Child(int x)` 위임 → 첫 줄 묵시적 `super()` 호출.  
> 3. 부모 인스턴스 초기화: 부모 `{ }` 블록 **`PI `** → `Parent()` 본문 **`PC `**.  
> 4. 자식 인스턴스 초기화: 자식 `{ }` 블록 **`CI `** (1회만 실행) → `Child(int x)` 본문 **`CC1 `** → `Child()` 본문 **`CC0 `**.  
> - **출력 결과:** `PS CS PI PC CI CC1 CC0`

---

### 1-2. 정적 바인딩(Static Binding) vs 동적 바인딩(Dynamic Binding)

업캐스팅 `Parent p = new Child();`에서 참조 변수 `p`의 **컴파일 타임(선언) 타입은 `Parent`**이고, 힙 메모리에 생성된 **런타임(실제) 객체 타입은 `Child`**이다. 이때 멤버의 종류에 따라 바인딩 시점이 완전히 갈린다.

| 대상 멤버 | 바인딩 방식 | 결정 시점 | 기준 타입 (`Parent p = new Child();`) | 비고 |
| :--- | :---: | :---: | :---: | :--- |
| **오버라이딩된 인스턴스 메서드** | **동적 바인딩** | 런타임 | **실제 객체 (`Child`)** | 다형성의 핵심 (`private`/`final`/`static` 제외) |
| **필드 (인스턴스·`static` 변수)** | **정적 바인딩** | 컴파일 타임 | **참조 변수 (`Parent`)** | 오버라이딩 불가, **숨김(Hiding)** |
| **`static` 메서드** | **정적 바인딩** | 컴파일 타임 | **참조 변수 (`Parent`)** | 오버라이딩 불가, **숨김(Hiding)** |
| **`private` 메서드 / 오버로딩** | **정적 바인딩** | 컴파일 타임 | **참조 변수 (`Parent`)** | 상속/동적 디스패치 대상 아님 |

> **[필수 예제 1-2]**  
> 다음 Java 코드의 실행 결과를 쓰시오.
> ```java
> class Parent {
>     int x = 10;
>     static String s() { return "P_static"; }
>     String m() { return "P_inst"; }
> }
>
> class Child extends Parent {
>     int x = 20;
>     static String s() { return "C_static"; }
>     @Override
>     String m() { return "C_inst"; }
> }
>
> public class Main {
>     public static void main(String[] args) {
>         Parent p = new Child();
>         System.out.println(p.x + " " + p.s() + " " + p.m());
>     }
> }
> ```

> **[모범 풀이]**  
> - `p.x` : 필드는 정적 바인딩(참조 타입 `Parent`) → **`10`**  
> - `p.s()` : `static` 메서드는 정적 바인딩(참조 타입 `Parent`) → **`P_static`**  
> - `p.m()` : 오버라이딩된 인스턴스 메서드는 동적 바인딩(실제 객체 `Child`) → **`C_inst`**  
> - **출력 결과:** `10 P_static C_inst`

---

### 1-3. 생성자 내부 동적 바인딩 낚시 (초기화 전 필드 기본값 `0` / `null`)

정보처리기사 실기에서 실무자도 가장 많이 틀리는 최고난도 함정이다.  
부모 생성자 내부에서 오버라이딩 가능한 인스턴스 메서드를 호출하면, **아직 자식 생성자와 자식 필드 초기화가 실행되기 전임에도 불구하고 동적 바인딩에 의해 자식의 오버라이딩 메서드가 실행**된다!

이 시점에서 자식의 인스턴스 필드는 **초기화 식(`int x = 20;`)이 실행되기 전**이므로, JVM이 객체 메모리 할당 시 부여한 **타입별 기본값(`int`는 `0`, `boolean`은 `false`, 참조형은 `null`)**이 그대로 읽힌다.

> **[필수 예제 1-3]**  
> 다음 Java 코드의 실행 결과를 쓰시오.
> ```java
> class Parent {
>     int x = 10;
>     Parent() { show(); }
>     void show() { System.out.print("P:" + x + " "); }
> }
>
> class Child extends Parent {
>     int x = 20;
>     Child() { show(); }
>     @Override
>     void show() { System.out.print("C:" + x + " "); }
> }
>
> public class Main {
>     public static void main(String[] args) {
>         new Child();
>     }
> }
> ```

> **[모범 풀이]**  
> 1. `new Child()` 실행 시 먼저 묵시적 `super()`로 `Parent` 인스턴스 초기화(`Parent.x = 10`) 후 `Parent()` 본문이 실행된다.  
> 2. `Parent()` 안에서 `show()`를 호출하면 실제 객체가 `Child`이므로 동적 바인딩되어 **`Child.show()`**가 실행된다.  
> 3. 이때 `Child.x = 20` 초기화는 아직 실행되지 않았으므로 `Child.x`는 기본값 **`0`**이다. 따라서 **`C:0 `**이 출력된다.  
> 4. `Parent()`가 끝난 뒤 비로소 `Child.x = 20`이 초기화되고 `Child()` 본문의 `show()`가 호출되어 **`C:20 `**이 출력된다.  
> - **출력 결과:** `C:0 C:20`

---

### 1-4. `super` 키워드와 부모 메서드 내부의 `this` 동적 바인딩

자식 클래스에서 `super.method()`를 호출하면 부모의 메서드가 정적으로 호출된다. 하지만 **그 부모 메서드 내부에서 또 다른 인스턴스 메서드(`val()`, 즉 `this.val()`)를 호출하면, `this`는 여전히 `Child` 인스턴스이므로 동적 바인딩으로 자식의 메서드가 호출**된다! 반대로 부모 메서드 내부에서 필드 `x`를 직접 읽으면 정적 바인딩으로 **부모의 필드 `Parent.x`**가 읽힌다.

> **[필수 예제 1-4]**  
> 다음 Java 코드의 실행 결과를 쓰시오.
> ```java
> class Parent {
>     int compute() { return val() + 10; }
>     int val() { return 1; }
> }
>
> class Child extends Parent {
>     @Override
>     int val() { return 5; }
>     int total() { return super.compute() + super.val(); }
> }
>
> public class Main {
>     public static void main(String[] args) {
>         Child c = new Child();
>         System.out.println(c.total());
>     }
> }
> ```

> **[모범 풀이]**  
> 1. `super.compute()`는 `Parent.compute()`를 실행한다.  
> 2. `Parent.compute()` 내부의 `val()`은 `this.val()`이며 `this`는 `Child` 객체이므로 동적 바인딩으로 `Child.val()`(`5`)이 호출된다. 따라서 `super.compute()`는 `5 + 10 = 15`를 반환한다.  
> 3. `super.val()`은 `super`를 통해 직접 `Parent.val()`을 호출하므로 `1`을 반환한다.  
> 4. `15 + 1 =` **`16`**.  
> - **출력 결과:** `16`

---

## 2. 실무자 오답 포인트 (정석 주의)

1. **`Parent p = new Child();`에서 `p.x`나 `p.staticMethod()`를 `Child` 값으로 적는 함정**  
   실무에서는 필드를 `private`으로 숨기고 `static` 메서드는 클래스명으로 호출하므로 이 차이를 마주칠 일이 드물다. 시험에서는 의도적으로 `p.x`와 `p.staticMethod()`를 섞어 출제한다. **"오직 오버라이딩된 인스턴스 메서드만 동적 바인딩, 나머지는 전부 선언 타입(정적 바인딩)"** 원칙을 기계적으로 적용하라.
2. **부모 생성자에서 `show()` 호출 시 `Child.x = 20`이 이미 초기화됐다고 착각하는 함정**  
   `Parent()`가 끝나기 전에는 `Child`의 필드 초기화 식(`int x = 20;`)이 절대 실행되지 않는다. `Child`의 필드는 `0`(또는 `null`)이다.
3. **`this(...)` 호출 시 `super()`가 두 번 호출되거나 인스턴스 블록이 두 번 실행된다고 착각하는 함정**  
   `this(...)`를 가진 생성자에는 컴파일러가 `super()`를 넣지 않는다. 위임 체인의 **맨 끝 생성자에서 `super()`가 1회**, 그 직후 **인스턴스 초기화 블록도 1회**만 실행된다.
4. **부모 메서드 내부의 `f() + v`에서 `v`까지 자식 필드로 착각하는 함정**  
   `Parent.calc()` 안에서 `f()`는 동적 바인딩(`Child.f()`), `v`는 정적 바인딩(`Parent.v`)이다. 한 줄 안에서도 메서드와 필드의 바인딩 규칙이 다르게 적용된다.

---

## 3. 기본 유제 (연습문제)

### 유제 1 (기초)
다음 Java 코드의 실행 결과를 쓰시오.
```java
class Parent {
    Parent() { System.out.print("A"); }
    Parent(int x) { this(); System.out.print("B"); }
}

class Child extends Parent {
    Child() { this(5); System.out.print("C"); }
    Child(int x) { super(x); System.out.print("D"); }
}

public class Main {
    public static void main(String[] args) {
        new Child();
    }
}
```

### 유제 2 (표준)
다음 Java 코드의 실행 결과를 쓰시오.
```java
class Parent {
    int n = 3;
    static int getS() { return 10; }
    int getI() { return n * 2; }
}

class Child extends Parent {
    int n = 7;
    static int getS() { return 20; }
    @Override
    int getI() { return n * 2; }
}

public class Main {
    public static void main(String[] args) {
        Parent y = new Child();
        System.out.println(y.n + " " + y.getS() + " " + y.getI());
    }
}
```

### 유제 3 (응용)
다음 Java 코드의 실행 결과를 쓰시오.
```java
class Parent {
    int a = 5;
    Parent() { print(); }
    void print() { System.out.print(a + " "); }
}

class Child extends Parent {
    int a = 15;
    Child() { a += 5; print(); }
    @Override
    void print() { System.out.print(a + " "); }
}

public class Main {
    public static void main(String[] args) {
        new Child();
    }
}
```

---

## 4. 오늘의 최종 미션 (실전 기출형 종합)

### 최종 미션 1 (5점)
다음 Java 코드의 실행 결과를 쓰시오.
```java
class Parent {
    int x = 100;
    static { System.out.print("1"); }
    Parent() { System.out.print("2"); }
    static void tag() { System.out.print("P"); }
    void run() { System.out.print(x); }
}

class Child extends Parent {
    int x = 200;
    static { System.out.print("3"); }
    Child() { System.out.print("4"); }
    static void tag() { System.out.print("C"); }
    @Override
    void run() { System.out.print(x); }
}

public class Main {
    public static void main(String[] args) {
        Parent m = new Child();
        m.tag();
        m.run();
        System.out.println(" " + m.x);
    }
}
```

### 최종 미션 2 (5점)
다음 Java 코드의 실행 결과를 쓰시오.
```java
class Parent {
    int v = 10;
    int calc() { return f() + v; }
    int f() { return v + 1; }
}

class Child extends Parent {
    int v = 30;
    @Override
    int f() { return v + 2; }
}

public class Main {
    public static void main(String[] args) {
        Parent m = new Child();
        System.out.println(m.calc() + " " + m.v);
    }
}
```

### 최종 미션 3 (5점 — 누적 복습: C 구조체 / `static`)
다음 C 코드의 실행 결과를 쓰시오.
```c
#include <stdio.h>

struct Item {
    int code;
    int price;
};

int apply(struct Item *p) {
    static int bonus = 10;
    int total = p->price + bonus;
    bonus += p->code;
    return total;
}

int main(void) {
    struct Item arr[2] = {{5, 100}, {3, 200}};
    int a = apply(&arr[0]);
    int b = apply(&arr[1]);
    printf("%d %d\n", a, b);
    return 0;
}
```

---

## 정답 및 해설

### 유제 1
- **정답:** `ABDC`
- **해설:**
  1. `new Child()` → `Child()` 호출 → `this(5)`로 `Child(int x)` 호출.
  2. `Child(int x)` → `super(x)`로 `Parent(int x)` 호출.
  3. `Parent(int x)` → `this()`로 `Parent()` 호출 → **`A`** 출력 후 반환.
  4. `Parent(int x)` 본문 실행 → **`B`** 출력 후 반환.
  5. `Child(int x)` 본문 실행 → **`D`** 출력 후 반환.
  6. `Child()` 본문 실행 → **`C`** 출력 후 종료.
  - 최종 출력: `ABDC`.

### 유제 2
- **정답:** `3 10 14`
- **해설:**
  - `y.n`: 필드는 정적 바인딩(`Parent.n`) → **`3`**.
  - `y.getS()`: `static` 메서드는 정적 바인딩(`Parent.getS()`) → **`10`**.
  - `y.getI()`: 오버라이딩 인스턴스 메서드는 동적 바인딩(`Child.getI()`) → `Child` 내부의 `n`은 `Child.n`(`7`)이므로 `7 * 2 =` **`14`**.

### 유제 3
- **정답:** `0 20` (공백 포함 `0 20 `)
- **해설:**
  1. `new Child()` → 묵시적 `super()`로 `Parent()` 실행.
  2. `Parent()` 내부 `print()` 호출 시 동적 바인딩으로 `Child.print()` 실행. 아직 `Child.a = 15` 초기화 전이므로 기본값 **`0`** 출력.
  3. `Parent()` 종료 후 `Child.a = 15` 초기화, 이어서 `Child()` 본문에서 `a += 5` (`a = 20`) 후 `print()` 호출하여 **`20`** 출력.

### 최종 미션 1
- **정답:** `1324P200 100`
- **해설:**
  1. `new Child()` 시 클래스 로딩: `Parent` static 블록(`1`) → `Child` static 블록(`3`).
  2. 생성자 실행: `Parent()`(`2`) → `Child()`(`4`).
  3. `m.tag()`: `static` 메서드는 참조 타입 `Parent` 기준 정적 바인딩 → **`P`**.
  4. `m.run()`: 인스턴스 메서드는 실제 객체 `Child` 기준 동적 바인딩 → `Child.x`인 **`200`** 출력.
  5. `" " + m.x`: 필드는 참조 타입 `Parent` 기준 정적 바인딩 → **` 100`** 출력.
  - 이어 붙이면 `1324P200 100`.

### 최종 미션 2
- **정답:** `42 10`
- **해설:**
  1. `m.calc()`는 `Parent.calc()`(`return f() + v;`)를 실행한다.
  2. `f()`는 동적 바인딩으로 `Child.f()`가 호출되어 `Child.v + 2 = 30 + 2 = 32`를 반환한다.
  3. `+ v`는 `Parent.calc()` 코드 내에서 접근하는 필드이므로 정적 바인딩으로 `Parent.v`인 `10`이 사용된다.
  4. 따라서 `m.calc()`는 `32 + 10 =` **`42`**를 반환하며, `m.v` 역시 정적 바인딩으로 **`10`**이다.

### 최종 미션 3 (누적 복습: C 구조체 / `static`)
- **정답:** `110 215`
- **해설:**
  1. `apply(&arr[0])`: `p->code = 5`, `p->price = 100`. `bonus` 최초 `10` → `total = 100 + 10 = 110`. 이후 `bonus = 10 + 5 = 15`.
  2. `apply(&arr[1])`: `p->code = 3`, `p->price = 200`. `bonus`는 `15` 유지 → `total = 200 + 15 = 215`. 이후 `bonus = 15 + 3 = 18`.
  3. 최종 출력: `110 215`.
