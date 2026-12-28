# Unit 21: Java 낚시 ① — 생성자/초기화 블록 순서, 정적 바인딩 vs 동적 바인딩

> **소요 시간:** 35분 | **출제 빈도:** ★★★★★ | **실무자 주의도:** 높음

## 1. 핵심 요약 & 채점 키워드

### 1) 클래스 로딩 및 객체 생성 실행 순서
`new Child()` 실행 시 엄격한 초기화 순서:
1. **부모 `static` 필드 & `static` 초기화 블록** (클래스 최초 로딩 시 1회)
2. **자식 `static` 필드 & `static` 초기화 블록** (클래스 최초 로딩 시 1회)
3. **부모 인스턴스 필드 & 인스턴스 초기화 블록 `{}`**
4. **부모 생성자 본문**
5. **자식 인스턴스 필드 & 인스턴스 초기화 블록 `{}`**
6. **자식 생성자 본문**

- 자식 생성자 첫 줄에 `super(...)` 또는 `this(...)`가 없으면 컴파일러가 **`super()`(부모 기본 생성자)**를 자동 삽입한다.
- `this(...)`는 같은 클래스의 다른 생성자를 호출하며, 결국 체인의 끝 생성자에서 `super(...)`가 1회 실행된다.

### 2) 정적 바인딩(Static Binding) vs 동적 바인딩(Dynamic Binding)
`Parent p = new Child();` (업캐스팅) 상황에서 결정 기준:

| 대상 | 바인딩 방식 | 결정 시점 | 기준 타입 | 비고 |
| :--- | :--- | :--- | :--- | :--- |
| **인스턴스 메서드 (오버라이딩)** | **동적 바인딩** (Dynamic Binding) | 런타임 | **실제 인스턴스 타입 (`Child`)** | 다형성의 핵심 |
| **필드 (멤버 변수)** | **정적 바인딩** (Static Binding) | 컴파일 타임 | **참조 변수 타입 (`Parent`)** | 오버라이딩 불가 (**하이딩, Hiding**) |
| **`static` 메서드** | **정적 바인딩** | 컴파일 타임 | **참조 변수 타입 (`Parent`)** | 오버라이딩 불가 (**하이딩**) |
| **`private` / `final` 메서드** | **정적 바인딩** | 컴파일 타임 | **참조 변수 타입** | 상속/재정의 불가 |
| **메서드 오버로딩 (Overloading)** | **정적 바인딩** | 컴파일 타임 | **인자의 선언 타입** | 매개변수 시그니처 기준 |

---

## 2. 실무자 낚시/오답 포인트

1. **필드는 오버라이딩되지 않는다 (Variable Hiding):** `Parent p = new Child();`일 때 `p.x`는 무조건 `Parent`의 `x`를 읽고, `p.getX()`(오버라이딩된 메서드)는 `Child`의 메서드를 실행해 `Child`의 `x`를 읽는다.
2. **`static` 메서드는 참조 타입을 따른다:** `Parent p = new Child(); p.show();`에서 `show()`가 `static`이면 실제 객체가 `Child`여도 `Parent.show()`가 호출된다.
3. **부모 생성자 안에서 오버라이딩 메서드 호출 함정 (단골 기출):** 부모 생성자 실행 시점에 동적 바인딩으로 자식 메서드가 호출되지만, **자식 인스턴스 필드는 아직 초기화 전이므로 기본값(`0`, `null`, `false`)**이 사용된다.
4. **`super()` 호출 위치 착각:** `Child(int x)` 생성자에서 `this()`를 호출하면 `Child()` 기본 생성자로 이동한 뒤 거기서 `super()`가 호출된다. `super()`가 두 번 호출되지 않는다.

---

## 3. 확인 문제 (3문항)

### 문제 1
다음 Java 프로그램의 실행 결과를 쓰시오.

```java
class Parent {
    int x = 10;
    static void sMethod() { System.out.print("P-static "); }
    void iMethod() { System.out.print("P-inst:" + x + " "); }
}

class Child extends Parent {
    int x = 20;
    static void sMethod() { System.out.print("C-static "); }
    @Override
    void iMethod() { System.out.print("C-inst:" + x + " "); }
}

public class Main {
    public static void main(String[] args) {
        Parent p = new Child();
        System.out.print(p.x + " ");
        p.sMethod();
        p.iMethod();
    }
}
```

### 문제 2
다음 Java 프로그램의 실행 결과를 쓰시오.

```java
class A {
    static { System.out.print("1"); }
    A() { System.out.print("2"); }
    A(int x) { this(); System.out.print("3"); }
}

class B extends A {
    static { System.out.print("4"); }
    B() { super(10); System.out.print("5"); }
    B(int x) { this(); System.out.print("6"); }
}

public class Main {
    public static void main(String[] args) {
        new B(5);
    }
}
```

### 문제 3
다음 Java 프로그램의 실행 결과를 쓰시오.

```java
class Base {
    int x = 3;
    Base() {
        draw();
    }
    void draw() {
        System.out.println("Base:" + x);
    }
}

class Sub extends Base {
    int x = 7;
    Sub() {
        draw();
    }
    @Override
    void draw() {
        System.out.println("Sub:" + x);
    }
}

public class Main {
    public static void main(String[] args) {
        Base b = new Sub();
        System.out.println("Field:" + b.x);
    }
}
```

---

## 4. 정답 및 해설

### 문제 1 정답
```text
10 P-static C-inst:20 
```
**해설:**
- `Parent p = new Child();`에서 참조 타입은 `Parent`, 실제 객체는 `Child`.
- `p.x`: 필드는 정적 바인딩 → `Parent.x` = `10`.
- `p.sMethod()`: `static` 메서드는 정적 바인딩 → `Parent.sMethod()` = `"P-static "`.
- `p.iMethod()`: 오버라이딩된 인스턴스 메서드는 동적 바인딩 → `Child.iMethod()` 실행, 내부의 `x`는 `Child.x`이므로 `"C-inst:20 "`.

### 문제 2 정답
```text
142356
```
**해설:**
- 클래스 로딩: 부모 `A`의 `static` 블록(`1`) → 자식 `B`의 `static` 블록(`4`).
- `new B(5)` → `this()` 호출로 `B()` 진입 → `super(10)` 호출로 `A(int)` 진입 → `this()` 호출로 `A()` 진입.
- 실행 완료 순서: `A()` 본문(`2`) → `A(int)` 본문(`3`) → `B()` 본문(`5`) → `B(int)` 본문(`6`).
- 최종 출력: `142356`.

### 문제 3 정답
```text
Sub:0
Sub:7
Field:3
```
**해설:**
- `new Sub()` 실행 시 먼저 `Base`의 인스턴스 필드(`Base.x = 3`)가 초기화되고 `Base()` 생성자가 실행된다.
- `Base()` 내부의 `draw()`는 동적 바인딩으로 `Sub.draw()`를 호출한다. 이때 아직 `Sub`의 인스턴스 필드(`Sub.x = 7`) 초기화 전이므로 `Sub.x`는 기본값 `0` → `Sub:0` 출력.
- 이어서 `Sub`의 인스턴스 필드(`Sub.x = 7`)가 초기화되고 `Sub()` 생성자 실행 → `Sub:7` 출력.
- `b.x`는 참조 타입 `Base`의 필드(정적 바인딩) → `Field:3` 출력.

---

## 5. 플래시카드 키워드 (JSON)

```json
[
  {
    "q": "Java 상속 관계에서 static 블록, 인스턴스 필드, 생성자의 실행 순서는?",
    "a": "부모 static → 자식 static → 부모 인스턴스 필드/블록 → 부모 생성자 → 자식 인스턴스 필드/블록 → 자식 생성자"
  },
  {
    "q": "Java에서 정적 바인딩(컴파일 타임, 참조 타입 기준)이 적용되는 대상 4가지는?",
    "a": "필드(멤버 변수), static 메서드, private/final 메서드, 오버로딩(Overloading)"
  },
  {
    "q": "Java에서 동적 바인딩(런타임, 실제 객체 타입 기준)이 적용되는 대상은?",
    "a": "오버라이딩(Overriding)된 인스턴스 메서드"
  },
  {
    "q": "부모 생성자 내부에서 오버라이딩된 자식 메서드를 호출할 때 자식 인스턴스 필드의 값은?",
    "a": "자식 필드 초기화 전이므로 타입별 기본값(0, null, false 등)이 읽힘"
  },
  {
    "q": "자식 생성자 첫 줄에 super()나 this()를 명시하지 않으면 컴파일러가 자동 삽입하는 코드는?",
    "a": "super() (부모 클래스의 기본 생성자 호출)"
  }
]
```
