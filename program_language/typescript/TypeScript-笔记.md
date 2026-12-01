# TypeScript-笔记

[TOC]

沿用 [Rust-笔记](../rust/Rust-笔记.md) 的学习主线：背景与对比、语言学习、常用工具、高级机制、系统实践。重点理解“代码为什么能通过检查、运行时实际做了什么、哪些错误仍需自己处理”。

**阅读约定**：

- 先具备变量、函数、集合等编程基础；JavaScript 特有的执行机制会单独解释。
- 示例默认开启 `strict`、`noUncheckedIndexedAccess` 和 `exactOptionalPropertyTypes`，完整配置见 2.1。
- 除明确标注文件关系的例子外，各代码块独立阅读，不需要把同名的 `User`、`Result` 等定义拼接起来。
- `// @ts-expect-error` 标出故意保留的类型错误。它要求下一行确实产生诊断；这些反例用于类型检查，不应直接运行。
- 类型写法、工具版本与运行平台是三件事。本文不把“某版本可运行”当作所有环境的默认能力。

示例验证环境（2026-12-01）：TypeScript 7.0.2、Node.js 24.18.0；这只是本次验证使用的版本，不代表学习本篇必须使用这些版本。

## 1. 背景

### 1.1 简介

TypeScript（TS）在 JavaScript（JS）上增加静态类型描述和检查能力。其主要价值是：在执行前检查接口约定，让跨文件导航、补全和重构更可靠。

关键词：**JavaScript 运行语义、静态类型、结构类型、类型推导、渐进迁移**。

#### 1.1.1 编译期与运行时

理解 TypeScript，先分清下面三层：

| 层次 | 负责什么 | 例子 |
| --- | --- | --- |
| JavaScript 语言 | 值、对象、函数、原型、Promise 等执行规则 | 数字相加、调用方法 |
| TypeScript 类型系统 | 描述和检查值之间的约束 | `User`、`T`、联合类型 |
| 宿主环境 | 提供 I/O、调度和平台 API | 浏览器 DOM、Node.js 文件系统 |

```ts
interface User {
  name: string;
}

function greet(user: User): string {
  return `你好，${user.name}`;
}

console.log(greet({ name: "小林" })); // 你好，小林
```

编译为 JavaScript 后，核心执行代码相当于：

```js
function greet(user) {
  return `你好，${user.name}`;
}

console.log(greet({ name: "小林" }));
```

`interface`、参数类型和返回类型消失了。运行时不会因为声明过 `User` 就自动检查服务器返回的数据。

```mermaid
flowchart LR
    A[TypeScript 源码] --> B[类型检查]
    B --> C[诊断信息]
    A --> D[移除类型并转换必要语法]
    D --> E[JavaScript]
    E --> F[浏览器或 Node.js 执行]
    G[网络或文件中的外部数据] --> H[运行时解析与校验]
    H --> F
```

类型检查与代码转换可以由不同工具完成。某个工具能运行 `.ts`，不代表它做了类型检查；有类型错误时是否阻止输出，也取决于构建配置。

并非所有 TS 语法都只是擦除：普通 `enum`、参数属性等可能生成运行时代码。参考 [TypeScript 类型系统与类型擦除](https://www.typescriptlang.org/docs/handbook/typescript-in-5-minutes-oop.html)。

#### 1.1.2 优势与边界

**优势**：

- 用类型说明函数需要什么、会返回什么，调用方更容易正确使用。
- 重命名属性、调整返回值时，可以沿依赖关系发现受影响的代码。
- 用联合类型表达业务状态，减少“几个布尔值互相矛盾”的情况。
- 可以逐步迁移已有 JavaScript 项目，而不必一次重写。

**边界**：

- TS 不提供 Rust 的所有权、借用检查和数据竞争保证。
- 类型注解不改变 JS 的 GC、对象引用、数值精度和事件循环。
- `any`、类型断言、错误的声明文件都可能让检查通过而运行失败。
- TS 为兼容常见 JS 写法，接受一些不完全健全的类型关系；`strict` 也不是正确性证明。

判断一个保证是否成立，可以问：**它在编译后的 JavaScript 中还存在吗？它需要运行时输入参与吗？**

### 1.2 与其他语言对比

#### 1.2.1 TypeScript 与 JavaScript

| 关注点 | JavaScript | TypeScript |
| --- | --- | --- |
| 执行时的对象、函数、Promise | 原生语义 | 使用同样的语义 |
| 类型描述 | 动态值；也可用 JSDoc 辅助检查 | 专门的类型语法和编译器检查 |
| 外部数据校验 | 需要运行时代码 | 同样需要运行时代码 |
| 发布产物 | JS | 常见为 JS，库还可以附带 `.d.ts` |
| 迁移成本 | 不需要 TS 编译配置 | 需要处理类型、模块和构建配置 |

TypeScript 的类型标注通常不会让一段 JS 自动更快。性能首先取决于算法、分配、I/O 和执行引擎。

#### 1.2.2 TypeScript 与 Rust

| 概念 | Rust | TypeScript |
| --- | --- | --- |
| 典型执行方式 | 编译为机器码，也可面向 Wasm 等目标 | 转换为 JS 后由 JS 引擎执行 |
| 内存管理 | 所有权、借用及显式资源管理 | 对象由运行时 GC 管理 |
| 泛型 | 常见为单态化；也有 trait 对象动态分发 | 类型参数擦除，通常共用同一份 JS 实现 |
| 接口约束 | `trait` 与 `impl` | `interface`、对象类型与结构兼容 |
| 代数数据类型 | `enum` 携带不同分支的数据 | 判别联合 |
| 空值 | 常用 `Option<T>` | 常用 `T \| undefined` 或 `T \| null` |
| 可恢复错误 | 常用 `Result<T, E>` 和 `?` | 异常或自定义判别联合 |
| 不可变性 | 借用与所有权规则参与约束 | `readonly` 主要约束静态访问路径 |
| 异步结果 | `Future`；通常需被轮询推进 | `Promise`；调用异步操作时通常已经启动 |

不能简单把 Rust 的 `&T` 翻译为 `Readonly<T>`。后者没有独占性和生命周期约束，对象仍可能被另一个别名修改。

也不能把 TS 的 `enum` 当成 Rust 的带数据枚举。表达“成功带结果，失败带原因”，更适合用判别联合。

#### 1.2.3 TypeScript 与 Java / Go

- 与 Java 相比：对象不必显式声明 `implements`，只要结构满足要求，就可以传给相应接口；也不要求所有业务逻辑都放进类。
- 与 Go 相比：两者都能表达隐式接口兼容，但 TS 的联合类型、映射类型、条件类型有不同的设计用途。
- TS 的 `number` 不是 Java 的 `int`，`async` 也不是 Go 的 goroutine；不要从相似的语法推断执行模型。

### 1.3 生态、应用与工具链

#### 1.3.1 常见应用

- 浏览器界面、前后端共享的数据契约。
- Node.js 服务、命令行程序、构建工具和插件。
- SDK、组件库及需要良好编辑器提示的公共接口。

共享类型能减少两端重复定义，但不能保证两个部署版本同步，也不能证明网络数据符合定义。协议版本和运行时校验仍然需要设计。

#### 1.3.2 工具的职责

| 工具或文件 | 主要职责 | 不要混淆的边界 |
| --- | --- | --- |
| Node.js / 浏览器 | 运行 JS，提供平台 API | 不等于 TypeScript 检查器 |
| `tsc` | 类型检查、按配置生成 JS / 声明 | 不是通用打包器 |
| npm / pnpm / Yarn | 包安装、依赖解析、脚本执行 | 不决定语言的类型规则 |
| `package.json` | 包信息、脚本、依赖与模块约定 | 不是编译器配置 |
| 锁文件 | 记录依赖解析结果 | 不自动约束运行时版本 |
| `tsconfig.json` | 编译与检查选项、输入范围 | 不自动改变宿主加载规则 |
| ESLint | 可配置的代码规则检查 | 不替代编译器或业务测试 |
| Prettier | 统一代码排版 | 不证明行为正确 |
| Vite / esbuild 等 | 开发构建、转换或打包 | 是否完整检查类型须看具体工具和流程 |

先弄清楚“谁检查类型、谁生成产物、谁执行产物”，再排查工具链问题。

## 2. 语言学习

### 2.1 Hello World 与工程起步

#### 2.1.1 创建最小 Node.js 项目

以下命令在单独的练习目录执行。需要可用的 Node.js 和 npm。

```bash
mkdir hello-typescript
cd hello-typescript
npm init -y
npm install --save-dev typescript @types/node
npm pkg set type=module
npm pkg set 'scripts.check=tsc --noEmit'
npm pkg set 'scripts.build=tsc'
npm pkg set 'scripts.start=node --enable-source-maps dist/main.js'
mkdir src
```

结构：

```text
hello-typescript/
├── package.json
├── package-lock.json
├── tsconfig.json
└── src/
    └── main.ts
```

创建 `tsconfig.json`：

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "NodeNext",
    "moduleResolution": "NodeNext",
    "lib": ["ES2022"],
    "types": ["node"],
    "rootDir": "src",
    "outDir": "dist",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "exactOptionalPropertyTypes": true,
    "noImplicitOverride": true,
    "verbatimModuleSyntax": true,
    "noEmitOnError": true,
    "sourceMap": true
  },
  "include": ["src/**/*.ts"]
}
```

创建 `src/main.ts`：

```ts
const language: string = "TypeScript";
console.log(`Hello, ${language}!`);
```

检查、构建与执行分别是：

```bash
npm run check
npm run build
npm start
# 输出：Hello, TypeScript!
```

- `check`：只检查，不生成 JS。
- `build`：检查并生成 `dist/main.js` 和 source map；这里配置为出错不输出。
- `start`：执行上一次构建的产物。修改源码后需要重新构建。

安装 TypeScript 为项目开发依赖，可以让团队和 CI 使用锁文件固定的工具版本。`npm ci` 适合已有同步锁文件的环境，不用于首次生成锁文件。

#### 2.1.2 关键编译选项

| 选项 | 含义 |
| --- | --- |
| `target` | JS 输出语法的目标等级；不安装运行时 API |
| `lib` | 编译器可见的内置 API 类型声明 |
| `types` | 自动纳入的 `@types` 包；这里是 Node 环境 |
| `module` | 模块输出及相关检查规则 |
| `moduleResolution` | 编译器如何解析导入的路径和包 |
| `strict` | 启用一组严格检查；具体集合随版本演进 |
| `noUncheckedIndexedAccess` | 未被证明存在的索引访问加入 `undefined` |
| `exactOptionalPropertyTypes` | 区分可选属性缺失与显式写入 `undefined` |
| `noImplicitOverride` | 重写基类成员时要求显式写 `override` |
| `verbatimModuleSyntax` | 明确区分类型导入与值导入，减少隐式改写 |
| `noEmitOnError` | 检查有错误时不生成新产物 |
| `sourceMap` | 为从 JS 调试回 TS 提供位置映射 |

`noUncheckedIndexedAccess` 和 `exactOptionalPropertyTypes` 需要单独启用，不能只看到 `strict: true` 就假定全部打开。各选项定义见 [TSConfig Reference](https://www.typescriptlang.org/tsconfig/)。

`lib: ["ES2022", "DOM"]` 只让编译器知道 `document` 等名字；不会在 Node.js 中创建 DOM，也不会给老环境补齐 API。

#### 2.1.3 直接运行 `.ts` 的边界

部分 Node.js 版本支持移除类型后直接执行 `.ts`，但这种路径不进行类型检查，也不按 `tsconfig.json` 做所有转换；可擦除语法、导入后缀和模块规则均有限制。应按实际 Node 版本核对 [Node.js TypeScript 支持](https://nodejs.org/api/typescript.html)。

本文的主路径使用 `tsc → .js → node`，因此示例中的 Node ESM 相对导入会使用 `.js` 后缀。不能把这套约定直接复制到“Node 直接执行 `.ts`”的项目中。

#### 2.1.4 注释、文档和输出

```ts
// 单行注释
/* 多行注释 */

/**
 * 把毫秒转换为秒。
 * @param milliseconds 非负的毫秒数；范围需要调用方或实现自行检查。
 */
function toSeconds(milliseconds: number): number {
  return milliseconds / 1000;
}

console.log(`耗时 ${toSeconds(1500)} 秒`); // 耗时 1.5 秒
console.error("错误信息输出到标准错误流");
```

JSDoc 可以帮助编辑器展示说明。注释中的“非负”不会自动成为可执行校验。

### 2.2 基础语法与类型

#### 2.2.1 变量绑定：`const`、`let`、`var`

优先使用 `const`，需要重新赋值时使用 `let`。两者都有块级作用域。旧代码中的 `var` 是函数作用域，理解它的提升规则后再维护。

```ts
const name = "小林";
let count = 0;
count += 1;

const user = { name, count };
user.count += 1; // 合法：修改对象属性，没有重新绑定 user

// @ts-expect-error const 不允许重新赋值
user = { name: "小周", count: 3 };
```

**`const` 约束绑定，不冻结对象。** `let` 允许在已推导出的类型内重新赋值，不意味着变量可以任意变换类型。

```ts
let retries = 3; // 推导为 number

// @ts-expect-error string 不能赋给 number
retries = "三次";

let id: string | number = 1;
id = "user-1"; // 类型本来就允许这两种情况
```

与 Rust 的 shadowing 不同，同一个块里不能用 `let` 再声明一个同名绑定。内层块可以遮蔽外层变量。

#### 2.2.2 原始类型与数值

| 类型 | 示例 | 注意点 |
| --- | --- | --- |
| `boolean` | `true` | 不用 `Boolean` 包装对象作为一般类型 |
| `number` | `42`、`3.14`、`NaN` | 双精度浮点数；没有独立的普通 `int` 类型 |
| `bigint` | `42n` | 任意精度整数，不和 `number` 隐式混算 |
| `string` | `"你好"` | 没有独立的 `char` 类型 |
| `symbol` | `Symbol("id")` | 创建唯一标识，可作属性键 |
| `null` | `null` | 显式空值 |
| `undefined` | `undefined` | 常见于缺失属性、未提供参数、无返回值 |

使用小写的 `string`、`number`、`boolean`，避免把包装对象类型 `String`、`Number`、`Boolean` 用于普通值。

```ts
console.log(0.1 + 0.2 === 0.3); // false
console.log(Number.MAX_SAFE_INTEGER); // 9007199254740991

const precise = 9007199254740993n;
console.log(precise + 1n); // 9007199254740994n

// @ts-expect-error bigint 和 number 不能直接相加
const mixed = precise + 1;
```

数据库的大整数 ID 可考虑在协议中使用字符串。把已经丢失精度的 `number` 再转换成 `bigint`，无法恢复原始值。默认 `JSON.stringify` 也不能直接序列化 `bigint`。

#### 2.2.3 类型注解、推导与字面量

```ts
const method = "GET"; // 常量绑定，类型为字面量 "GET"
let mutableMethod = "GET"; // 之后可赋其他字符串，类型为 string

const request = { method: "GET" }; // 属性可变，method 通常推导为 string
const fixedRequest = { method: "GET" } as const; // readonly method: "GET"

type HttpMethod = "GET" | "POST";

function send(method: HttpMethod): string {
  return `发送 ${method} 请求`;
}

console.log(send(fixedRequest.method)); // 发送 GET 请求

// @ts-expect-error 任意 string 不一定属于 HttpMethod
send(request.method);
```

字面量类型表示一个具体的值。`"GET" | "POST"` 表示允许值的集合，可用于协议和状态建模。

局部变量可以依赖推导；公共接口和复杂函数适合显式标注，让边界更清楚。基础类型规则见 [Everyday Types](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html)。

#### 2.2.4 数组、元组与解构

```ts
const scores: number[] = [80, 90];
const names: Array<string> = ["小林", "小周"];

const first = scores[0]; // number | undefined
if (first !== undefined) {
  console.log(first + 1); // 81
}

const coordinate: [x: number, y: number] = [10, 20];
const [x, y] = coordinate;
console.log(x + y); // 30

const readonlyNames: readonly string[] = names;
// @ts-expect-error 只读数组接口没有 push
readonlyNames.push("小王");
```

数组描述元素类型；元组还描述已知位置的类型和长度约束。元组在运行时仍是 JS 数组，没有独立的内存布局保证。

开启索引检查后，即使 `scores` 是 `number[]`，任意下标访问也需要考虑不存在。不要用 `!` 把每次越界风险抹掉。参考 [noUncheckedIndexedAccess](https://www.typescriptlang.org/tsconfig/noUncheckedIndexedAccess.html)。

#### 2.2.5 对象类型、可选属性和只读属性

```ts
interface User {
  readonly id: string;
  name: string;
  nickname?: string;
}

const user: User = { id: "u-1", name: "小林" };
console.log(user.nickname ?? user.name); // 小林

// @ts-expect-error readonly 属性不允许通过该类型写入
user.id = "u-2";

// @ts-expect-error 开启 exactOptionalPropertyTypes 后不允许显式写 undefined
user.nickname = undefined;

delete user.nickname; // 删除可选属性合法
```

下面两个类型的意思不同：

```ts
type OptionalName = { name?: string }; // 属性可以缺失
type RequiredMaybeName = { name: string | undefined }; // 属性必须存在

const a: OptionalName = {};
const b: RequiredMaybeName = { name: undefined };

console.log("name" in a); // false
console.log("name" in b); // true
```

读取可选属性依然要考虑 `undefined`。若业务确实允许显式写入它，声明 `name?: string | undefined`。参考 [精确可选属性](https://www.typescriptlang.org/docs/handbook/release-notes/typescript-4-4.html#exact-optional-property-types)。

#### 2.2.6 `type` 与 `interface`

| 能力 | `type` | `interface` |
| --- | --- | --- |
| 描述对象结构 | 支持 | 支持 |
| 描述联合、元组、基本类型别名 | 支持 | 不能直接表达这些别名 |
| 组合 | 常用 `&`、类型操作 | 常用 `extends` |
| 同名声明合并 | 不支持 | 支持 |
| 运行时生成对象 | 不会 | 不会 |

```ts
interface Named {
  name: string;
}

interface User extends Named {
  id: string;
}

type UserId = string;
type FetchState = "idle" | "loading" | "done";
type NamedWithTime = Named & { createdAt: Date };
```

`type UserId = string` 只是别名，不会把用户 ID 和普通字符串隔离。需要区分不同 ID 时，可使用 2.5 中的品牌类型。

类型名不会凭空产生构造函数；不能写 `new User()`，除非另外定义了同名的运行时值。

#### 2.2.7 结构类型与多余属性检查

```ts
interface Named {
  name: string;
}

function display(value: Named): string {
  return value.name;
}

const account = { name: "小林", level: 3 };
console.log(display(account)); // 小林：结构满足即可

// @ts-expect-error 直接传入对象字面量时会做多余属性检查
display({ name: "小林", level: 3 });
```

赋值兼容主要检查目标需要的成员。新鲜对象字面量的多余属性检查可以发现拼写错误，但不意味着 TS 有普遍的“精确对象类型”。

把对象先放进变量，可能绕过多余属性检查；缺少必需成员或成员类型不兼容仍然会报错。类的私有/受保护成员还会带来额外的兼容限制。参考 [Type Compatibility](https://www.typescriptlang.org/docs/handbook/type-compatibility.html)。

#### 2.2.8 联合类型与交叉类型

```ts
type Id = string | number;

function formatId(id: Id): string {
  if (typeof id === "number") {
    return `#${id.toFixed(0)}`;
  }
  return id.toUpperCase();
}

type WithId = { id: string };
type WithName = { name: string };
type User = WithId & WithName;

const user: User = { id: "u-1", name: "小林" };
console.log(formatId(12)); // #12
```

- `A | B`：值属于至少一个分支；使用分支特有能力前，需要先收窄。
- `A & B`：同时满足两组约束；不是“让右边的属性覆盖左边”。

例如 `{ value: string } & { value: number }` 要求 `value` 同时是两种类型，得到无法正常构造的 `never` 属性。对象展开 `{ ...a, ...b }` 的运行时覆盖规则与此不同。

#### 2.2.9 `any`、`unknown`、`never`、`void`

| 类型 | 表达的意思 | 典型用途 |
| --- | --- | --- |
| `any` | 放弃相关检查，危险操作可继续传播 | 临时迁移边界，应控制范围 |
| `unknown` | 尚不知道是什么值，使用前必须证明 | JSON、外部输入、捕获的错误 |
| `never` | 不可能出现的值；没有正常返回路径 | 穷尽检查、过滤联合成员 |
| `void` | 调用方不使用函数的返回结果 | 回调契约 |

```ts
function describe(value: unknown): string {
  if (typeof value === "string") {
    return value.trim();
  }
  if (typeof value === "number") {
    return value.toFixed(2);
  }
  return "暂不支持的输入";
}

function fail(message: string): never {
  throw new Error(message);
}
```

`any` 常把错误推迟到运行期；`unknown` 把“还没有证据”明确暴露出来。`never` 也不是 `null`：`null` 是一个实际的值，而 `never` 表示不存在可用值。

#### 2.2.10 空值、可选链与空值合并

```ts
type Settings = {
  profile?: { nickname?: string };
  retries?: number;
};

function summarize(settings: Settings): string {
  const name = settings.profile?.nickname ?? "匿名";
  const retries = settings.retries ?? 3;
  return `${name}:${retries}`;
}

console.log(summarize({ retries: 0 })); // 匿名:0

function compareDefaults(retries: number | undefined): void {
  console.log(retries || 3);
  console.log(retries ?? 3);
}

compareDefaults(0); // 依次输出 3、0
```

- `?.`：当前接收者是 `null` 或 `undefined` 时短路。
- `??`：只有左侧为空值时才选默认值，保留 `0`、`false`、`""`。
- `||`：依据真假值，可能误替换合法的 `0` 或空字符串。

可选链不会校验外部对象，也不会吞掉 getter 或函数内部抛出的异常。

#### 2.2.11 类型断言与真正的转换

```ts
const text = "42";
const asserted = text as unknown as number;
const converted = Number(text);

console.log(typeof asserted); // string
console.log(asserted + 1); // 421：运行时仍然是字符串拼接
console.log(converted + 1); // 43
```

`as T` 是对检查器的声明，不是数据转换，也不做验证。双重断言只是更彻底地绕过检查。

`value!` 同样只删除类型里的空值可能性，不会在运行时替你检查。与 Rust 的 `unwrap()` 不同，TS 的非空断言本身不会生成检查与失败逻辑。

真正的转换需要执行 `Number()`、解析日期、构造对象等代码，并检查失败结果，如 `Number.isFinite()`。

#### 2.2.12 `as const`、类型注解与 `satisfies`

```ts
type Route = { method: "GET" | "POST"; path: string };

const routes = {
  list: { method: "GET", path: "/tasks" },
  create: { method: "POST", path: "/tasks" },
} as const satisfies Record<string, Route>;

type RouteName = keyof typeof routes; // "list" | "create"
const method: "GET" = routes.list.method;
```

| 写法 | 主要目的 |
| --- | --- |
| `const x: T = value` | 检查赋值，并把变量对外暴露为 `T` |
| `value as T` | 要求检查器按 `T` 对待，可能掩盖真实问题 |
| `value satisfies T` | 检查兼容性，同时保留表达式自身更具体的类型信息 |
| `value as const` | 保留字面量，并为字面量中的属性/元组提供只读类型 |

`satisfies` 不是运行时校验，也不是冻结操作；上下文类型仍可能影响字面量推导。`as const` 对已有可变引用也不是深冻结。参考 [`satisfies`](https://www.typescriptlang.org/docs/handbook/release-notes/typescript-4-9.html#the-satisfies-operator)。

#### 2.2.13 控制流程

```ts
const numbers = [1, 2, 3];
let sum = 0;

for (const value of numbers) {
  sum += value;
}

let remaining = 2;
while (remaining > 0) {
  remaining -= 1;
}

const result = sum > 5 ? "大于五" : "不超过五";
console.log(sum, result); // 6 大于五
```

`for...of` 遍历可迭代对象的值；`for...in` 遍历可枚举的字符串属性键，还可能包含继承属性。遍历数组通常选择 `for...of`，需要下标时用 `entries()`。

`if` 使用 JS 的真假值规则。若空字符串或 `0` 有业务含义，不要用 `if (value)` 代替精确的空值判断。

### 2.3 函数、面向对象与泛型

#### 2.3.1 函数签名

```ts
function greet(name: string, prefix = "你好"): string {
  return `${prefix}，${name}`;
}

function sum(...values: number[]): number {
  return values.reduce((total, value) => total + value, 0);
}

type Formatter = (value: number) => string;
const format: Formatter = value => value.toFixed(2);

console.log(greet("小林")); // 你好，小林
console.log(sum(1, 2, 3)); // 6
console.log(format(1.5)); // 1.50
```

`name?: string` 允许不传参数；函数体内需要考虑 `undefined`。默认参数在没有传值或传入 `undefined` 时使用默认值，不会把 `null` 当成缺省。

#### 2.3.2 闭包、高阶函数与 `this`

闭包可以访问创建它时的词法环境。高阶函数接受函数，或返回函数。

```ts
function createCounter(start: number): () => number {
  let value = start;
  return () => ++value;
}

const next = createCounter(10);
console.log(next(), next()); // 11 12

const doubled = [1, 2, 3].map(value => value * 2);
console.log(doubled.join(",")); // 2,4,6
```

普通函数的 `this` 与调用方式有关；箭头函数捕获外层的 `this`。

```ts
class Counter {
  value = 0;

  increment(this: Counter): number {
    return ++this.value;
  }

  incrementBound = (): number => ++this.value;
}

const counter = new Counter();
const detached = counter.increment;

// @ts-expect-error 脱离对象调用，缺少要求的 this
detached();

const bound = counter.increment.bind(counter);
console.log(bound()); // 单独执行这条合法路径时为 1
```

`this: Counter` 是类型层面的特殊参数，不会成为实际调用参数。箭头函数字段可以避免丢失 `this`，但每个实例通常都会拥有自己的函数对象。

#### 2.3.3 重载与 `void` 回调

重载把输入形态与输出类型关联起来。外部调用只看到重载签名，宽泛的实现签名不是额外的公开签名。

```ts
function normalize(value: string): string;
function normalize(value: string[]): string[];
function normalize(value: string | string[]): string | string[] {
  return typeof value === "string"
    ? value.trim()
    : value.map(item => item.trim());
}

console.log(normalize(" a ")); // a
console.log(normalize([" a ", " b "]).join(",")); // a,b
```

若两种输入返回同一种类型，通常直接用联合参数更简单。不要为了写重载而写重载。

```ts
const values: number[] = [];
const callback: (value: number) => void = value => values.push(value);

callback(10);
console.log(values); // [10]
```

这里 `push` 实际返回新长度，但 `void` 回调契约表示调用方不使用它，不要求实现一定返回 `undefined`。因此，把 `async` 函数交给不等待返回值的回调时，尤其要检查 Promise 是否有人处理。参考 [More on Functions](https://www.typescriptlang.org/docs/handbook/2/functions.html)。

#### 2.3.4 类、接口与组合

```ts
interface Area {
  area(): number;
}

class Rectangle implements Area {
  constructor(
    public readonly width: number,
    public readonly height: number,
  ) {}

  area(): number {
    return this.width * this.height;
  }
}

function describe(shape: Area): string {
  return `面积=${shape.area()}`;
}

console.log(describe(new Rectangle(3, 4))); // 面积=12
console.log(describe({ area: () => 20 })); // 面积=20
```

构造函数中的 `public readonly width` 是参数属性：声明成员并进行初始化，不是只擦除类型就能执行的语法。

`implements` 检查类的实例是否满足接口，不会给类注入方法实现，也不会自动为实现中的参数补上类型。

普通实例方法通过原型共享，实例字段通常归各实例所有。类名还同时参与两个层次：在类型位置表示实例类型，在值位置表示运行时构造函数；`interface` 则只有类型层面的含义。

纯数据可以使用对象类型，状态与行为需要共同维护时再考虑类。把依赖声明为小接口，有助于使用不同实现。

#### 2.3.5 可见性、继承与抽象类

```ts
abstract class Store {
  abstract load(key: string): string | undefined;

  describe(): string {
    return "通用存储";
  }
}

class MemoryStore extends Store {
  #data = new Map<string, string>();

  save(key: string, value: string): void {
    this.#data.set(key, value);
  }

  load(key: string): string | undefined {
    return this.#data.get(key);
  }

  override describe(): string {
    return "内存存储";
  }
}

const store = new MemoryStore();
store.save("language", "TypeScript");
console.log(store.load("language")); // TypeScript
```

- `public`：默认可见。
- `protected`：TS 检查器允许类和子类访问。
- `private`：TS 层面的访问限制，不能当成运行时隔离。
- `#data`：JavaScript 私有字段，运行时也限制外部通过该字段名直接访问。
- `abstract`：不能直接实例化的抽象约定；具体子类提供实现。

`override` 可以表明重写意图，配合配置发现基类改名后子类方法“悄悄变成新方法”的问题。参考 [Classes](https://www.typescriptlang.org/docs/handbook/2/classes.html)。

#### 2.3.6 泛型：保留输入输出的类型关系

```ts
function first<T>(values: readonly T[]): T | undefined {
  return values[0];
}

const numberValue = first([1, 2]); // number | undefined
const stringValue = first(["a", "b"]); // string | undefined

interface Page<T> {
  items: T[];
  total: number;
}

const page: Page<{ id: string }> = {
  items: [{ id: "u-1" }],
  total: 1,
};
```

`T` 的价值在于让多处类型保持关联。换成 `any`，函数虽然看起来也能接收所有值，但输入输出关系丢失了。

TS 泛型通常不会像 Rust 泛型那样按每种类型生成不同机器码；运行时也无法写 `new T()` 来实例化类型参数。需要构造能力时，应传入构造函数或工厂值。

#### 2.3.7 泛型约束、默认参数与工厂

```ts
function getProperty<T, K extends keyof T>(object: T, key: K): T[K] {
  return object[key];
}

const user = { id: "u-1", age: 20 };
const age = getProperty(user, "age"); // number

// @ts-expect-error user 没有 missing 属性
getProperty(user, "missing");

interface Box<T = string> {
  value: T;
}

function create<T>(factory: () => T): T {
  return factory();
}

const box: Box = create(() => ({ value: "hello" }));
```

`extends` 在这里表示类型约束，不是类继承。`K extends keyof T` 将可选键与传入对象绑定，返回值 `T[K]` 又与所选键绑定。

设计泛型时检查：这个类型参数是否真的连接了两个位置？如果只出现一次，很多情况下不需要泛型。参考 [Generics](https://www.typescriptlang.org/docs/handbook/2/generics.html)。

#### 2.3.8 模块与包系统

模块是代码的导入、导出单元；包是发布和依赖管理单元。一个 npm 包通常包含多个模块，不能把“一个文件”和“一个包”等同起来。

以下两个文件使用 2.1 的 Node ESM 编译配置。

`src/user.ts`：

```ts
export interface User {
  id: string;
  name: string;
}

export function displayName(user: User): string {
  return `${user.name}(${user.id})`;
}
```

`src/main.ts`：

```ts
import { displayName } from "./user.js";
import type { User } from "./user.js";

const user: User = { id: "u-1", name: "小林" };
console.log(displayName(user)); // 小林(u-1)
```

虽然源文件叫 `user.ts`，这里的导入写 `.js`：编译器能解析回 TS 源码，生成的导入则对应 Node 实际加载的 JS 文件。

`import type` 只建立类型依赖，输出时会移除。如果模块必须执行初始化副作用，应通过显式的运行时导入表达，不能依赖类型导入。

```ts
export {}; // 让这个文件成为不导出任何成员的模块
```

没有导入/导出的文件是否被视为脚本，还与 `moduleDetection`、模块配置及包上下文有关。需要明确隔离文件作用域时，显式模块语法最直观。参考 [Modules](https://www.typescriptlang.org/docs/handbook/2/modules.html)。

##### ESM 与 CommonJS

| 项目 | ESM | CommonJS |
| --- | --- | --- |
| 常见写法 | `import` / `export` | `require` / `module.exports` |
| Node 中的显式后缀 | `.mjs` | `.cjs` |
| TS 对应显式后缀 | `.mts`，通常输出 `.mjs` | `.cts`，通常输出 `.cjs` |
| 普通 `.js` 的解释 | 受最近的 `package.json` 等规则影响 | 同左 |

Node 同时支持两套模块系统，互操作受版本和导出形态影响。排查时一起看源文件后缀、`package.json` 的 `type`、编译选项和实际输出，不要只反复切换 `esModuleInterop`。

##### Node 与打包器的配置要对应

Node 编译后直接运行的例子使用 `NodeNext`。由打包器处理模块的前端项目，可以使用下面的独立起点，再按框架要求补全：

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "lib": ["ES2022", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "moduleResolution": "Bundler",
    "noEmit": true,
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "exactOptionalPropertyTypes": true,
    "verbatimModuleSyntax": true
  },
  "include": ["src"]
}
```

`Bundler` 允许的导入方式可能不能被裸 Node 直接执行。`paths` 主要指导 TS 找文件，通常不会改写输出导入；运行时或打包器也要认识同一映射。选择依据是最终负责加载模块的宿主，见 [Choosing Compiler Options](https://www.typescriptlang.org/docs/handbook/modules/guides/choosing-compiler-options.html)。

#### 2.3.9 声明文件 `.d.ts`

`.ts` 可以同时包含类型与实现；`.d.ts` 描述已经存在的实现，不生成实现本身。

例如一个库的 `index.d.ts`：

```ts
export interface ParseOptions {
  trim?: boolean;
}

export declare function parseLines(
  text: string,
  options?: ParseOptions,
): string[];
```

这只是契约。必须有匹配的 JS 实现和正确的包入口，使用者才能运行它。`declare const value: T` 也不会分配变量。

类型声明可能来自：

1. 依赖包自身附带的声明。
2. 社区维护的 `@types/包名`。
3. 项目自行编写的声明。

不要把“编辑器不报错”误认为库的行为已经被验证；不准确的 `.d.ts` 会让调用方得到错误的保证。参考 [Type Declarations](https://www.typescriptlang.org/docs/handbook/2/type-declarations.html)。

### 2.4 常用工具箱、标准库与错误处理

#### 2.4.1 字符串与 Unicode

```ts
const language = " TypeScript ";
console.log(language.trim().toLowerCase()); // typescript
console.log("a,b,c".split(",").join(" / ")); // a / b / c
console.log("typescript".includes("script")); // true

const emoji = "😀";
console.log(emoji.length); // 2：UTF-16 码元数量
console.log([...emoji].length); // 1：按码点迭代
```

JS 字符串不可变，`slice`、`replace` 等返回新字符串。`length`、下标和很多切片操作按 UTF-16 码元工作，不是按 UTF-8 字节数，也不一定是用户看到的字符数。

`for...of` 可以按码点遍历，但组合字符和连字 emoji 还可能由多个码点构成。做用户界面字符计数时，需要考虑字素簇；做协议长度计算时，应显式编码为字节。

```ts
const bytes = new TextEncoder().encode("你好");
console.log(bytes.length); // 6：UTF-8 字节数
console.log(new TextDecoder().decode(bytes)); // 你好
```

#### 2.4.2 数组与常用操作

```ts
const values = [3, 1, 20, 2];

const doubled = values.map(value => value * 2);
const even = values.filter(value => value % 2 === 0);
const total = values.reduce((sum, value) => sum + value, 0);
const firstLarge = values.find(value => value > 10); // number | undefined
const sorted = [...values].sort((a, b) => a - b);

console.log(sorted.join(",")); // 1,2,3,20
console.log(values.join(",")); // 3,1,20,2：原数组没有被排序
console.log(total, firstLarge); // 26 20
```

常见陷阱：

- `sort()` 默认按字符串比较；数值排序提供比较器。
- `sort()`、`reverse()`、`splice()` 会修改原数组。
- 展开运算符只复制数组容器，里面的对象仍可能共享。
- `map` 返回新数组，`forEach` 用于副作用且不收集回调返回值。
- 数组的 `includes` 比较对象时按身份，不会自动比较各个属性。

队列高频删除头部时，不要忽视 `shift()` 搬移元素的成本；大量操作可以改用游标或专门的数据结构。

#### 2.4.3 `Map`、`Set` 与 `Record`

```ts
const counts = new Map<string, number>();
for (const word of ["rust", "ts", "ts"]) {
  counts.set(word, (counts.get(word) ?? 0) + 1);
}

console.log(counts.get("ts")); // 2
console.log(counts.get("java")); // undefined

const names = new Set(["小林", "小林", "小周"]);
console.log(names.size); // 2

const labels: Record<"todo" | "done", string> = {
  todo: "待完成",
  done: "已完成",
};

console.log(labels.done); // 已完成
```

| 需求 | 常用选择 |
| --- | --- |
| 固定字段的数据结构 | 对象、`interface` 或对象类型 |
| 为有限的键集合提供完整映射 | `Record<Keys, Value>` |
| 动态增删任意键，需要 `size` 与直接迭代 | `Map<K, V>` |
| 去重、成员判断 | `Set<T>` |

`Record` 是类型工具，不是新的运行时容器。`Record<string, V>` 不能证明任意字符串键已经被写入。

`Map` 的对象键按对象身份比较：两个分别创建的 `{ id: 1 }` 是不同键。`Map`、`Set` 都保持插入顺序，但常规 JSON 序列化不会自动保存它们的全部语义。

#### 2.4.4 对象复制、相等性与 JSON

```ts
const source = { profile: { name: "小林" }, tags: ["ts"] };
const shallow = { ...source };
shallow.profile.name = "小周";
console.log(source.profile.name); // 小周：共享嵌套对象

const independent = structuredClone(source);
independent.profile.name = "小王";
console.log(source.profile.name); // 小周

const left = { id: 1 };
const right = { id: 1 };
console.log(left === right); // false
```

`structuredClone` 适合其支持的数据类型，但并非任意对象的通用克隆：函数不能这样复制，也不要依赖它保留自定义类的行为。

JSON 是数据交换格式，不能无损表达所有 JS 值：日期通常变为字符串，对象中的 `undefined` 字段会被省略，循环引用会失败，`bigint` 需要单独处理。

“用 `JSON.parse(JSON.stringify(x))` 深拷贝一切”会改变数据语义。

#### 2.4.5 Option 风格的空值处理

JS/TS 标准库没有 Rust 同款的通用 `Option<T>`。常用返回类型是 `T | undefined`。

```ts
interface User {
  id: string;
  name: string;
}

const users: User[] = [{ id: "u-1", name: "小林" }];

function findUser(id: string): User | undefined {
  return users.find(user => user.id === id);
}

const user = findUser("u-2");
if (user === undefined) {
  console.log("没有找到用户");
} else {
  console.log(user.name);
}
```

若“不存在”和“存在但值为 `undefined`”都具有不同业务含义，可以使用显式标签包装。决定用 `null` 还是 `undefined` 时，应统一接口约定，不要随机混用。

#### 2.4.6 异常与 `unknown`

```ts
function parseJson(text: string): unknown {
  // JSON.parse 的返回值通常被声明为 any，这里主动收紧边界。
  return JSON.parse(text);
}

try {
  const value = parseJson("{bad json}");
  console.log(value);
} catch (error: unknown) {
  const message = error instanceof Error ? error.message : String(error);
  console.error(`解析失败：${message}`);
}
```

JS 可以抛出任意值，不保证都是 `Error`。使用 `strict` 下的 `unknown` 可以避免直接假定 `error.message` 存在。

TS 没有受检查异常声明。`function f(): User` 不表示这个函数绝不会抛错；`Promise<User>` 也只描述成功值，没有编码拒绝原因的类型。

#### 2.4.7 Result 风格的错误建模

```ts
type Result<T, E> =
  | { ok: true; value: T }
  | { ok: false; error: E };

type ParseError =
  | { kind: "empty" }
  | { kind: "invalid_integer"; input: string };

function parsePositiveInteger(text: string): Result<number, ParseError> {
  if (text.trim() === "") {
    return { ok: false, error: { kind: "empty" } };
  }

  const value = Number(text);
  if (!Number.isSafeInteger(value) || value <= 0) {
    return { ok: false, error: { kind: "invalid_integer", input: text } };
  }

  return { ok: true, value };
}

const result = parsePositiveInteger("12");
if (result.ok) {
  console.log(result.value * 2); // 24
} else {
  console.log(result.error.kind);
}
```

此例接受 `Number()` 可识别且结果为正安全整数的表示，包括 `"1e2"`。如果协议只允许十进制数字文本，还要先校验格式。

`Result` 适合预期内、需要调用方明确分支的业务失败。它不自动拦截函数内部的异常，也没有内置的 Rust `?` 传播语法。

错误策略要保持一致：例如领域失败返回 `Result`，网络中断或不可预期失败在边界统一转换/记录，避免同一个分支有时返回、有时抛出而没有说明。

#### 2.4.8 迭代器与生成器

```ts
function* range(end: number): Generator<number, void, unknown> {
  for (let i = 0; i < end; i += 1) {
    yield i;
  }
}

console.log([...range(4)].join(",")); // 0,1,2,3
```

调用生成器函数得到一个迭代器，执行由 `next()` 或遍历推进。它不同于普通函数调用，也不同于调用后立即开始执行函数体的 `async` 函数。

`Iterable<T>` 表示能获取迭代器；`Iterator<T>` 表示具有 `next()` 协议的对象。`for...of`、数组展开等基于可迭代协议工作。

### 2.5 高级特性：类型收窄与类型运算

#### 2.5.1 控制流分析与类型守卫

检查器会沿控制流跟踪变量可能的类型。常见依据包括 `typeof`、`instanceof`、`in`、相等判断和提前返回。

```ts
function describe(value: string | number | null): string {
  if (value === null) {
    return "空值";
  }

  if (typeof value === "number") {
    return value.toFixed(1);
  }

  return value.toUpperCase(); // 剩下的只能是 string
}

function readName(value: unknown): string | undefined {
  if (
    typeof value === "object" &&
    value !== null &&
    "name" in value &&
    typeof value.name === "string"
  ) {
    return value.name;
  }
  return undefined;
}
```

`typeof null === "object"`，所以对象检查不能省略 `null` 分支。`"name" in value` 证明属性可被查到，不证明属性值已经是字符串，也不限定它必须是自有属性。

收窄得到的是当前路径上的静态知识。跨回调、别名修改或异步操作时，不要假定复杂可变对象的所有状态都一直保持不变。参考 [Narrowing](https://www.typescriptlang.org/docs/handbook/2/narrowing.html)。

#### 2.5.2 判别联合：让非法状态难以构造

下面这种结构允许矛盾状态：

```ts
type LooseTask = {
  done: boolean;
  completedAt?: string;
};

const inconsistent: LooseTask = { done: true }; // 编译器接受，但缺少完成时间
```

把状态与专属数据放在同一分支：

```ts
type Task =
  | { status: "todo"; title: string }
  | { status: "done"; title: string; completedAt: string };

function describeTask(task: Task): string {
  if (task.status === "done") {
    return `${task.title} 完成于 ${task.completedAt}`;
  }
  return `${task.title} 待完成`;
}

const task: Task = { status: "todo", title: "学习泛型" };
console.log(describeTask(task)); // 学习泛型 待完成

// @ts-expect-error done 分支必须有 completedAt
const invalid: Task = { status: "done", title: "学习泛型" };
```

共同的字面量字段 `status` 是判别字段。先检查它，检查器就能把其他字段一起收窄。

这与 Rust 带数据 `enum` 的建模目标相近。但外部 JSON 不会自动变成合法分支，仍需解析。

#### 2.5.3 `never` 与穷尽检查

```ts
type State =
  | { kind: "idle" }
  | { kind: "loading" }
  | { kind: "failed"; message: string };

function assertNever(value: never): never {
  throw new Error(`未处理的状态：${JSON.stringify(value)}`);
}

function label(state: State): string {
  switch (state.kind) {
    case "idle":
      return "空闲";
    case "loading":
      return "加载中";
    case "failed":
      return state.message;
    default:
      return assertNever(state);
  }
}
```

当所有分支都被排除，`state` 的类型是 `never`。若后来新增 `{ kind: "done" }` 却忘了处理，传给 `assertNever` 的参数就不再是 `never`，编译器会报错。

这里显式抛错也能应对绕过类型检查的运行时输入。类型穷尽不代表外部输入已经可信。

#### 2.5.4 自定义类型谓词与断言函数

```ts
interface User {
  id: string;
  name: string;
}

function isUser(value: unknown): value is User {
  return (
    typeof value === "object" &&
    value !== null &&
    "id" in value &&
    typeof value.id === "string" &&
    "name" in value &&
    typeof value.name === "string"
  );
}

function assertUser(value: unknown): asserts value is User {
  if (!isUser(value)) {
    throw new Error("用户数据格式错误");
  }
}

const input: unknown = JSON.parse('{"id":"u-1","name":"小林"}');
assertUser(input);
console.log(input.name); // 小林
```

- `value is User`：函数返回 `true` 时，调用方将值收窄为 `User`。
- `asserts value is User`：函数正常返回后，调用方将值收窄为 `User`。

检查器不会证明谓词实现真的覆盖了 `User` 的所有要求。如果把函数体错误地写成 `return true`，仍可能编译通过。因此谓词也需要用反例验证，不能只写返回类型就当作校验已经完成。

输入复杂时，可以使用运行时 schema 统一描述结构，并从 schema 推导类型；它的价值来自实际执行的验证逻辑，而非 `as User`。

#### 2.5.5 `keyof`、`typeof` 与索引访问类型

```ts
const defaults = {
  host: "localhost",
  port: 3000,
  secure: false,
};

type Config = typeof defaults;
type ConfigKey = keyof Config; // "host" | "port" | "secure"
type Port = Config["port"]; // number
type ConfigValue = Config[ConfigKey]; // string | number | boolean

const routes = ["/tasks", "/users"] as const;
type Route = (typeof routes)[number]; // "/tasks" | "/users"
```

这里的 `typeof defaults` 位于类型位置，是“取得这个值的静态类型”。表达式位置的 `typeof defaults` 才会在运行时得到 `"object"`。

`keyof T` 取属性键的类型，不会生成可遍历的数组；需要运行时键列表时，用相应的值或 `Object.keys`。

`Object.keys(object)` 通常返回 `string[]`，因为结构类型不保证实际对象没有额外字段。不要把所有动态键列表都无条件断言为 `(keyof T)[]`。

#### 2.5.6 映射类型与工具类型

```ts
interface User {
  readonly id: string;
  name: string;
  email?: string;
}

type OptionalFields<T> = { [K in keyof T]?: T[K] };
type Mutable<T> = { -readonly [K in keyof T]: T[K] };
type RequiredFields<T> = { [K in keyof T]-?: T[K] };

type UserPatch = Partial<Pick<User, "name" | "email">>;
type UserSummary = Pick<User, "id" | "name">;
type UserWithoutId = Omit<User, "id">;

const patch: UserPatch = { name: "小周" };
```

映射类型在类型层遍历键集合，推导新结构，不会在运行时循环或创建对象。规则见 [Mapped Types](https://www.typescriptlang.org/docs/handbook/2/mapped-types.html)。

| 工具类型 | 作用 | 易错点 |
| --- | --- | --- |
| `Partial<T>` | 顶层属性变可选 | 不递归，也不自动校验更新权限 |
| `Required<T>` | 顶层属性变必选 | 不补出实际缺失的数据 |
| `Readonly<T>` | 顶层属性变只读 | 不冻结运行时对象 |
| `Pick<T, K>` | 保留指定属性类型 | 不从实际对象删除其他字段 |
| `Omit<T, K>` | 排除指定属性类型 | 不等于运行时脱敏 |
| `Record<K, V>` | 为键集合构造对象类型 | 不是 `Map` |
| `Exclude<U, E>` | 从联合中排除可赋给 `E` 的成员 | 不按对象属性名删除字段 |
| `Extract<U, E>` | 从联合中保留可赋给 `E` 的成员 | 依据类型兼容性筛选 |
| `NonNullable<T>` | 排除 `null` 与 `undefined` | 不执行空值判断 |
| `Parameters<F>` | 取函数参数元组 | 复杂重载通常看最后的签名 |
| `ReturnType<F>` | 取返回类型 | 不执行函数 |
| `Awaited<T>` | 模拟 `await` 解包得到的类型 | 不启动异步操作 |

```ts
async function loadUser() {
  return { id: "u-1", name: "小林" };
}

type LoadResult = ReturnType<typeof loadUser>; // Promise<{ id: string; name: string }>
type LoadedUser = Awaited<LoadResult>; // { id: string; name: string }
```

工具类型适合派生接口，减少重复定义。不要用一个无限扩张的 `Partial<整个领域对象>` 代替经过设计的更新命令。参考 [Utility Types](https://www.typescriptlang.org/docs/handbook/utility-types.html)。

#### 2.5.7 条件类型、`infer` 与分布式条件类型

```ts
type ElementOf<T> = T extends readonly (infer E)[] ? E : T;

type A = ElementOf<readonly string[]>; // string
type B = ElementOf<number>; // number

type ToArray<T> = T extends unknown ? T[] : never;
type Distributed = ToArray<string | number>; // string[] | number[]

type ToArrayTogether<T> = [T] extends [unknown] ? T[] : never;
type Together = ToArrayTogether<string | number>; // (string | number)[]

type IsNever<T> = [T] extends [never] ? true : false;
type Check = IsNever<never>; // true
```

读法：

1. `T extends U ? X : Y`：按类型可赋值关系选择结果。
2. `infer E`：在匹配结构时提取其中的类型。
3. 条件左侧是“裸类型参数”时，传入联合类型会逐个成员计算，再合并结果。
4. 用 `[T]` 包装可以阻止这种分布行为。

因此 `string[] | number[]` 表示“纯字符串数组或纯数字数组”，而 `(string | number)[]` 允许同一个数组混合两种元素。

`never` 在分布式条件类型中相当于没有成员可遍历，所以检测它时常用元组包装。避免把类型层 `extends` 理解为一次运行时 `instanceof`。参考 [Conditional Types](https://www.typescriptlang.org/docs/handbook/2/conditional-types.html)。

#### 2.5.8 模板字面量类型与键重映射

```ts
type Entity = "task" | "user";
type Action = "created" | "deleted";
type EventName = `${Entity}:${Action}`;
// "task:created" | "task:deleted" | "user:created" | "user:deleted"

type ChangeEvents<T> = {
  [K in keyof T as `${string & K}Changed`]: (value: T[K]) => void;
};

type UserEvents = ChangeEvents<{ name: string; age: number }>;

const handlers: UserEvents = {
  nameChanged: name => console.log(name.toUpperCase()),
  ageChanged: age => console.log(age.toFixed(0)),
};

handlers.ageChanged(20); // 20
```

这里将字段名变成事件名，并保留载荷类型。`string & K` 限制参与字符串拼接的键。

类型运算可以帮助接口保持一致，但它不会生成事件系统的运行时实现。联合组合过多、递归层次过深也会增加检查成本，应先看实际收益。

#### 2.5.9 品牌类型：区分相同表示的不同概念

```ts
declare const userIdBrand: unique symbol;
type UserId = string & { readonly [userIdBrand]: true };

function parseUserId(value: string): UserId {
  if (!/^u-[0-9]+$/.test(value)) {
    throw new Error("非法用户 ID");
  }
  // 在已经完成运行时校验的边界内集中使用断言。
  return value as UserId;
}

function userPath(id: UserId): string {
  return `/users/${id}`;
}

console.log(userPath(parseUserId("u-12"))); // /users/u-12

// @ts-expect-error 普通字符串尚未通过约定的构造边界
userPath("u-12");
```

这个品牌只存在于类型层，运行时仍是字符串。它能防止正常调用中的混用，不能阻止有人主动用断言伪造；反序列化后也需要重新校验。

品牌类型模拟了一部分名义区分，适合用户 ID、订单 ID、已验证字符串等容易混淆的边界。

#### 2.5.10 `readonly`、别名与可变性

```ts
const original = { count: 1, nested: { count: 1 } };
const view: Readonly<typeof original> = original;

original.count = 2;
view.nested.count = 3;

console.log(view.count); // 2：另一个别名修改了对象
console.log(original.nested.count); // 3：Readonly 不是递归只读
```

`readonly` 表达“不能通过这个类型直接赋值”，不提供 Rust 的借用排他性。`as const` 不会执行冻结；`Object.freeze` 才有运行时效果，但默认也只冻结当前对象一层。

共享数组还可能暴露 TS 为兼容性接受的类型漏洞：

```ts
interface Animal {
  name: string;
}

interface Dog extends Animal {
  bark(): void;
}

const dogs: Dog[] = [{ name: "小黑", bark: () => console.log("汪") }];
const animals: Animal[] = dogs;
animals.push({ name: "一只猫" }); // 类型检查可以通过，但修改了同一个数组

// dogs[1]?.bark(); // 若执行会失败：新放入的对象没有 bark 方法
```

只需要读取的 API 应接收 `readonly Animal[]`，减少通过这个入口写入的机会。这改善了接口约束，但不会冻结调用方持有的原始数组。相关兼容性权衡见 [Type Compatibility](https://www.typescriptlang.org/docs/handbook/type-compatibility.html)。

#### 2.5.11 函数参数兼容与变型

如果一个回调承诺能处理所有 `Animal`，就不能只会处理 `Dog`。

```ts
interface Animal {
  name: string;
}

interface Dog extends Animal {
  bark(): void;
}

const onlyDog = (dog: Dog): void => dog.bark();

// @ts-expect-error strictFunctionTypes 下，输入范围更窄的函数不能替代此回调
const handleAnimal: (animal: Animal) => void = onlyDog;

const acceptAnyAnimal = (animal: Animal): void => console.log(animal.name);
const handleDog: (dog: Dog) => void = acceptAnyAnimal; // 合法
```

直观判断方法：调用者有权传入什么？被替换的函数能否处理这些输入？输出则要保证调用者需要的能力仍然存在。

`strictFunctionTypes` 对函数类型参数更严格，但方法声明有兼容性例外。公共回调若需要严格的输入约束，可以采用 `handler: (value: T) => void` 形式，而不是依赖方法参数的宽松兼容规则。

#### 2.5.12 `enum`、常量对象与装饰器

普通 `enum` 是既有类型又有运行时值的特性：

```ts
enum TaskStatus {
  Todo = "todo",
  Done = "done",
}

console.log(TaskStatus.Todo); // todo

const Status = {
  Todo: "todo",
  Done: "done",
} as const;

type StatusValue = (typeof Status)[keyof typeof Status]; // "todo" | "done"
const status: StatusValue = "done";
```

只需要协议字符串和一个值集合时，常量对象加联合类型往往足够。需要普通枚举时，应理解其输出；不要假设 `enum` 会完全擦除。跨包发布的 `const enum` 还有内联和版本一致性问题，应先理解消费方构建方式。参考 [Enums](https://www.typescriptlang.org/docs/handbook/enums.html)。

装饰器用于为类或成员附加、替换行为，不能等同于 Rust 的通用宏系统。阅读代码时先区分：

- TS 5.0 引入支持的新装饰器语义。
- `experimentalDecorators` 所选择的旧实验语义。

两者的参数、检查和输出约定不同；新语义不能直接复用旧式 `emitDecoratorMetadata` 假设。依赖注入框架常依赖其中一种模式，应按框架要求配置。参考 [TypeScript 5.0 Decorators](https://www.typescriptlang.org/docs/handbook/release-notes/typescript-5-0.html#decorators)。

### 2.6 异步、并发与运行时性能

#### 2.6.1 Promise 与执行时序

`Promise<T>` 表示一个异步结果，成功值类型为 `T`。它有 pending、fulfilled、rejected 三种状态；成功或失败一旦确定，就不会反复切换。

`resolve(otherPromise)` 会采用对方的最终结果，不一定立即进入 fulfilled。因此“调用了 resolve”和“已经成功完成”不完全等价。

```ts
console.log("A");

const promise = new Promise<void>(resolve => {
  console.log("B");
  resolve();
});

promise.then(() => console.log("C"));
setTimeout(() => console.log("D"), 0);
console.log("E");

// 输出顺序：A B E C D
```

原因：

1. 当前同步代码开始执行，输出 A。
2. Promise 的 executor 立即同步执行，输出 B。
3. `then` 注册后续反应，不立即调用回调。
4. 注册定时器后继续同步输出 E。
5. 当前同步工作结束后，Promise 回调先输出 C，随后该定时器回调输出 D。

Promise executor 不是后台线程；把重计算放进它仍会占用当前线程。机制见 [Promise 构造函数](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Promise/Promise)。

#### 2.6.2 `async` / `await`

```ts
async function calculate(): Promise<number> {
  console.log("开始计算");
  const value = await Promise.resolve(21);
  console.log("继续计算");
  return value * 2;
}

const result = calculate();
console.log("调用方继续执行");
result.then(value => console.log(value));

// 开始计算
// 调用方继续执行
// 继续计算
// 42
```

- 调用 `async` 函数会开始执行函数体，直到遇到第一个 `await` 挂起点。
- `await` 等待的是当前异步函数的后续进度，不会同步阻塞整个线程等待 I/O。
- 即使等待的 Promise 已经成功，`await` 后面的代码也不会在当前同步路径中立即继续。
- 函数返回的普通值会成为 Promise 的成功值，未捕获的异常会成为拒绝原因。

这与 Rust 中“创建 Future 后通常需由执行器轮询推进”不同。TS 的 `await` 并不是普遍的任务启动开关。参考 [async function](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/async_function)。

#### 2.6.3 顺序等待、并发等待与结果组合

```ts
function delayedValue(value: string, delayMs: number): Promise<string> {
  return new Promise(resolve => {
    setTimeout(() => resolve(value), delayMs);
  });
}

async function sequential(): Promise<string[]> {
  const a = await delayedValue("A", 20);
  const b = await delayedValue("B", 10);
  return [a, b];
}

async function concurrent(): Promise<string[]> {
  return Promise.all([
    delayedValue("A", 20),
    delayedValue("B", 10),
  ]);
}

console.log((await concurrent()).join(",")); // A,B：结果按输入顺序排列
```

顺序版本先等待 A，再启动 B；并发版本先启动两个操作，然后统一等待。若 B 依赖 A 的结果，就不能无条件并发化。

| 组合方法 | 成功/完成条件 | 失败语义 |
| --- | --- | --- |
| `Promise.all` | 全部成功，按输入顺序返回结果 | 任一拒绝则组合结果拒绝 |
| `Promise.allSettled` | 全部完成，逐项返回状态 | 每个失败作为结果中的 rejected 分支 |
| `Promise.race` | 最先完成的一项决定结果 | 最先完成的也可能是失败 |
| `Promise.any` | 最先成功的一项决定结果 | 全部失败才以 `AggregateError` 拒绝 |

这些方法都不会自动停止其他已启动的操作。空数组下，`all`/`allSettled` 返回成功的空结果，`any` 拒绝，`race` 则一直 pending。完成状态和取消的区别可对照 [Promise.race](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Promise/race)。

```ts
const results = await Promise.allSettled([
  Promise.resolve("成功结果"),
  Promise.reject(new Error("模拟失败")),
]);

for (const result of results) {
  if (result.status === "fulfilled") {
    console.log(result.value);
  } else {
    const reason: unknown = result.reason;
    console.log(reason instanceof Error ? reason.message : String(reason));
  }
}
// 成功结果
// 模拟失败
```

不要先创建多个可能失败的 Promise，再用分散的 `await` 延后绑定错误处理。需要一起等待的独立操作，尽早交给 `all` 或 `allSettled`。

#### 2.6.4 限制并发量

`Promise.all(items.map(sendRequest))` 会立即启动所有请求。数据量大时，可能耗尽连接、内存或下游限额。

先用分批方式理解并发上限：

```ts
async function mapInBatches<T, R>(
  items: readonly T[],
  batchSize: number,
  operation: (item: T) => Promise<R>,
): Promise<R[]> {
  if (!Number.isSafeInteger(batchSize) || batchSize <= 0) {
    throw new Error("batchSize 必须为正安全整数");
  }

  const results: R[] = [];
  for (let start = 0; start < items.length; start += batchSize) {
    const batch = items.slice(start, start + batchSize);
    const current = await Promise.all(batch.map(item => operation(item)));
    results.push(...current);
  }
  return results;
}

const squares = await mapInBatches([1, 2, 3, 4], 2, async value => value * value);
console.log(squares.join(",")); // 1,4,9,16
```

这里每批结束后才启动下一批，所以并发数不超过 `batchSize`，但快任务完成后也要等待同批慢任务。持续补位的 worker pool 利用率更高，接口则需要进一步定义顺序、失败、取消等语义。

此实现会在某批失败时停止启动后续批次，但已启动的同批操作仍可能继续。处理超大结果集合时还要考虑输出流式消费，而不是一直累积数组。

#### 2.6.5 超时、取消与 `fetch`

超时至少有两层含义：停止等待结果，以及请求底层操作停止。只用 `Promise.race` 抢先返回，通常只实现了前者。

以下函数要求宿主支持 `fetch` 和 `AbortController`，只定义函数，不依赖一个实际在线的示例服务：

```ts
async function fetchJson(url: string, timeoutMs: number): Promise<unknown> {
  if (!Number.isFinite(timeoutMs) || timeoutMs <= 0 || timeoutMs > 2_147_483_647) {
    throw new Error("timeoutMs 超出支持范围");
  }

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);

  try {
    const response = await fetch(url, { signal: controller.signal });
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }

    const value: unknown = await response.json();
    return value;
  } finally {
    clearTimeout(timer);
  }
}
```

需要继续理解的边界：

- `fetch` 收到 404/500 响应不等于网络调用被拒绝，需要检查 `response.ok`。
- `response.json()` 只解析 JSON 语法，不验证领域结构，返回后继续按 `unknown` 处理。
- `abort()` 是取消请求信号，必须由底层 API 支持；服务端已经发生的写入不会因此自动回滚。
- 定时器不是实时调度保证，事件循环被阻塞时，超时回调也会延迟。

在库接口中还可以接收调用方的 `AbortSignal`，让用户取消、上游超时和请求生命周期统一传递。HTTP 状态与取消行为参考 [fetch](https://developer.mozilla.org/en-US/docs/Web/API/Window/fetch)。

#### 2.6.6 浮动 Promise 与异步回调

下面的写法不会等待每个任务完成：

```ts
async function show(id: number): Promise<void> {
  await Promise.resolve();
  console.log(`任务 ${id}`);
}

[1, 2].forEach(async id => {
  await show(id);
});
console.log("forEach 已返回");

// forEach 已返回
// 任务 1
// 任务 2
```

原因是 `forEach` 不等待回调的 Promise。要顺序执行，用 `for...of` 配合 `await`；要并发等待，用 `Promise.all(items.map(...))`。

有意后台执行时，也应处理错误：

```ts
async function save(): Promise<void> {
  throw new Error("模拟写入失败");
}

void save().catch((error: unknown) => {
  console.error(error instanceof Error ? error.message : String(error));
});
```

`void save()` 只表示丢弃表达式结果，不会处理拒绝，也不保证进程一直存活到任务结束。正确的责任分配是：每个 Promise 都明确由某处等待、返回或处理错误。

#### 2.6.7 事件循环、CPU 密集任务与 Worker

在一个 JS 执行线程中，同步代码会占住执行机会。网络 I/O 等待期间可以处理其他工作，但大的同步循环不会因为函数前写了 `async` 就自动让出线程。

```ts
async function sumSquares(limit: number): Promise<number> {
  let result = 0;
  for (let i = 0; i < limit; i += 1) {
    result += i * i;
  }
  return result; // 循环执行期间仍然占用当前 JS 线程
}
```

```mermaid
flowchart LR
    A[请求回调] --> B[JS 同步计算]
    B --> C[发起异步 I/O]
    C --> D[宿主等待 I/O]
    C --> E[JS 线程处理其他工作]
    D --> F[结果就绪]
    F --> G[调度后续回调]
    G --> B
```

Node 的事件循环和底层 worker pool 分工不同；不是每种 I/O 都进入同一个线程池，也不是每个 Promise 对应一个线程。参考 [Node.js Event Loop](https://nodejs.org/learn/asynchronous-work/event-loop-timers-and-nexttick)。

| 工作负载 | 常见处理方式 |
| --- | --- |
| 网络请求、数据库访问 | 异步 I/O，控制并发和队列长度 |
| 重型 JS 计算 | Worker、进程或专门的计算服务 |
| 超大 JSON 解析/序列化 | 控制输入规模，考虑分块、流式或任务转移 |
| 高频小任务 | 减少调度、复制和创建线程的开销 |

Node 的 `worker_threads` 可以并行运行 JS，适合 CPU 密集工作。通常应复用 Worker 池，而不是每个小请求都创建线程。消息传递有克隆/转移成本，共享内存还需要同步协议；TS 不提供 Rust `Send` / `Sync` 式证明。参考 [Worker threads](https://nodejs.org/api/worker_threads.html)。

#### 2.6.8 异步竞态仍然存在

即使只在一个 JS 线程执行，也可能在 `await` 两侧形成逻辑竞态：

```ts
let balance = 0;

async function increment(): Promise<void> {
  const previous = balance;
  await Promise.resolve();
  balance = previous + 1;
}

await Promise.all([increment(), increment()]);
console.log(balance); // 1，而非 2
```

两个调用都先读到 0，然后各自写回 1。这不是两个线程同时执行一条指令，却仍然丢失更新。

修复方式取决于状态所在位置：本地串行队列、数据库原子更新、事务或版本号检查。不能用“JS 是单线程的”推导出业务操作天然原子。

### 2.7 工程实践与排障

#### 2.7.1 前端、Node 与共享代码分开建模

浏览器代码需要 DOM 声明，Node 代码需要相应的 Node 类型，公共领域代码通常不该随意依赖两边的全局对象。

把所有平台的类型都塞入同一个配置，可能让 `document` 在服务端代码里也通过检查。项目变复杂后，可以拆分配置并用项目引用组织依赖。

TSX 还涉及 JSX 转换和框架自己的类型约定。`.tsx`、`jsx` 编译选项和渲染运行时要对应；TypeScript 本身不提供界面渲染器。

#### 2.7.2 从 JavaScript 渐进迁移

一种可控顺序：

1. 明确当前运行时、模块格式和构建入口，先保证原有行为可复现。
2. 用 `allowJs` 纳入 JS 文件，结合 `checkJs`、JSDoc 在选定范围增加检查。
3. 先改依赖少的工具函数和公共数据契约，再改上层调用。
4. 外部输入优先收敛到 `unknown` 加验证，避免扩散 `any`。
5. 持续检查并运行测试，再逐步收紧严格选项。

迁移不是把 `.js` 改成 `.ts` 后给每个报错加断言。断言应有明确的证据和集中边界。配置细节可查 [Migrating from JavaScript](https://www.typescriptlang.org/docs/handbook/migrating-from-javascript.html)。

#### 2.7.3 类型测试与运行测试分别证明什么

| 验证 | 能发现的典型问题 | 不能单独证明的事 |
| --- | --- | --- |
| `tsc --noEmit` | 参数、属性、联合分支、导入类型不匹配 | 外部数据正确、业务结果正确 |
| `@ts-expect-error` 反例 | 某个非法调用仍被拒绝 | 一定是预想的那一种错误；要看诊断 |
| 运行测试 | 输出、状态变化、异常、I/O 行为 | 所有调用方式都有正确类型约束 |
| 构建后执行 | 产物入口、模块解析、环境兼容 | 所有业务路径都正确 |

例如 `Promise.all` 返回数组类型正确，不代表并发上限和失败传播符合业务要求。`isUser` 的签名正确，不代表其函数体真的验证了输入。

#### 2.7.4 常见问题定位

| 现象 | 优先检查 | 处理方向 |
| --- | --- | --- |
| `Object is possibly undefined` | 空值来自可选字段、查找还是索引访问 | 补充分支，或修正接口的不变量 |
| `Type X is not assignable to Y` | 最内层不兼容字段，调用方和被调用方的约定 | 修正数据或类型，避免先用 `as` |
| 编辑器通过，命令行失败 | 编辑器使用的 TS 版本和实际配置 | 对齐项目编译器，检查文件所属项目 |
| 类型检查通过，运行时报找不到模块 | 输出导入路径、后缀、包入口和宿主规则 | 执行实际产物，检查解析链 |
| `Cannot find name 'document'` | 是否确实为浏览器代码 | 为正确的平台配置 `lib` |
| `process` 或 `node:fs` 没有类型 | Node 类型是否安装、被配置纳入 | 使用匹配目标运行时的声明 |
| 加了 `paths` 仍不能运行 | 实际加载器是否认识路径别名 | 配置加载器或使用真实可解析路径 |
| `as User` 后访问字段崩溃 | 是否真的验证了 JSON | 从 `unknown` 解析出领域值 |
| `async` 函数仍卡住服务 | 第一个 `await` 前及回调中的同步工作 | 测量 CPU、事件循环延迟与输入规模 |
| 程序没有等异步任务结束 | `forEach`、未返回的 Promise、进程生命周期 | 明确等待链与错误处理 |

可用于检查配置与解析的命令：

```bash
npx tsc -p tsconfig.json --showConfig
npx tsc -p tsconfig.json --noEmit --traceResolution
npx tsc -p tsconfig.json --noEmit --extendedDiagnostics
```

在项目已安装 TypeScript 的前提下使用上述命令。前两个分别用于有效配置和模块解析，第三个观察检查耗时等统计；不要把类型检查慢与程序运行慢当成同一个问题。

编译整个项目时显式使用 `-p`，避免把“检查某个临时单文件”与“使用项目配置检查”混在一起。

## 3. 系统学习与综合实践

### 3.1 学习顺序

| 阶段 | 关注点 | 能验证的练习 |
| --- | --- | --- |
| 第一遍：运行与值 | 2.1、2.2、2.4 | 建项目，完成数组统计与 JSON 读取 |
| 第二遍：接口约束 | 2.3、2.5.1～2.5.4 | 为任务状态建模，删除一条分支观察报错 |
| 第三遍：类型复用 | 2.5.5～2.5.9 | 从实体派生更新类型与事件类型 |
| 第四遍：运行机制 | 2.6 | 预测输出顺序，复现并发与丢失更新 |
| 第五遍：真实项目 | 2.7、3.2 | 检查、构建、执行，再替换一个实现 |

每遇到一个新语法，依次回答：它约束哪些值？编译后保留什么？有什么反例可以推翻我的理解？

### 3.2 综合例子：从不可信 JSON 创建任务

目标：把 `unknown`、判别联合、`Result`、接口、类和 Promise 放入同一条执行路径。

```mermaid
flowchart LR
    A[JSON 文本] --> B[解析为 unknown]
    B --> C[检查 id 和 title]
    C -->|失败| D[返回输入错误]
    C -->|成功| E[TaskInput]
    E --> F[TaskRepository]
    F --> G[todo 任务]
    G --> H[完成操作]
    H --> I[done 任务及完成时间]
```

以下是一个完整、无外部服务依赖的 `src/main.ts`，可使用 2.1 的配置构建执行：

```ts
type Result<T, E> =
  | { ok: true; value: T }
  | { ok: false; error: E };

type Task =
  | { readonly id: string; readonly title: string; readonly status: "todo" }
  | {
      readonly id: string;
      readonly title: string;
      readonly status: "done";
      readonly completedAt: string;
    };

interface TaskInput {
  id: string;
  title: string;
}

type InputError = "invalid_json" | "invalid_input";
type CreateError = InputError | "duplicate_id";
type CompleteError = "not_found" | "already_done";

function parseTaskInput(text: string): Result<TaskInput, InputError> {
  let input: unknown;
  try {
    input = JSON.parse(text);
  } catch {
    return { ok: false, error: "invalid_json" };
  }

  if (
    typeof input !== "object" ||
    input === null ||
    !("id" in input) ||
    typeof input.id !== "string" ||
    !/^t-[0-9]+$/.test(input.id) ||
    !("title" in input) ||
    typeof input.title !== "string" ||
    input.title.trim() === ""
  ) {
    return { ok: false, error: "invalid_input" };
  }

  // 只提取已验证的字段，不把未知字段直接扩散到领域对象。
  return { ok: true, value: { id: input.id, title: input.title.trim() } };
}

interface TaskRepository {
  add(input: TaskInput): Promise<Result<Task, "duplicate_id">>;
  complete(id: string): Promise<Result<Task, CompleteError>>;
}

class MemoryTaskRepository implements TaskRepository {
  #tasks = new Map<string, Task>();

  async add(input: TaskInput): Promise<Result<Task, "duplicate_id">> {
    if (this.#tasks.has(input.id)) {
      return { ok: false, error: "duplicate_id" };
    }

    const task: Task = { id: input.id, title: input.title, status: "todo" };
    this.#tasks.set(task.id, task);
    return { ok: true, value: { ...task } };
  }

  async complete(id: string): Promise<Result<Task, CompleteError>> {
    const task = this.#tasks.get(id);
    if (task === undefined) {
      return { ok: false, error: "not_found" };
    }
    if (task.status === "done") {
      return { ok: false, error: "already_done" };
    }

    const completed: Task = {
      ...task,
      status: "done",
      completedAt: new Date().toISOString(),
    };
    this.#tasks.set(id, completed);
    return { ok: true, value: { ...completed } };
  }
}

async function createTask(
  text: string,
  repository: TaskRepository,
): Promise<Result<Task, CreateError>> {
  const parsed = parseTaskInput(text);
  if (!parsed.ok) {
    return parsed;
  }
  return repository.add(parsed.value);
}

function summarize(result: Result<Task, string>): string {
  if (!result.ok) {
    return `失败：${result.error}`;
  }
  return `${result.value.status}：${result.value.title}`;
}

async function main(): Promise<void> {
  const repository = new MemoryTaskRepository();

  console.log(summarize(await createTask(
    '{"id":"t-1","title":" 学习 TypeScript "}', repository,
  )));
  console.log(summarize(await repository.complete("t-1")));
  console.log(summarize(await createTask(
    '{"id":"t-1","title":"重复任务"}', repository,
  )));
  console.log(summarize(await createTask(
    '{"id":"t-2","title":42}', repository,
  )));
  console.log(summarize(await repository.complete("missing")));
  console.log(summarize(await repository.complete("t-1")));
}

void main().catch((error: unknown) => {
  console.error(error instanceof Error ? error.message : String(error));
  process.exitCode = 1;
});
```

预期输出：

```text
todo：学习 TypeScript
done：学习 TypeScript
失败：duplicate_id
失败：invalid_input
失败：not_found
失败：already_done
```

沿调用链阅读：

1. `JSON.parse` 只能证明输入是合法 JSON，把结果收敛到 `unknown`。
2. 检查字段和业务格式后，构造 `TaskInput`，无需双重断言。
3. `Result` 让输入错误和重复 ID 成为可见的返回分支。
4. `TaskRepository` 约束行为，调用方不依赖内部的 `Map`。
5. `Task` 联合让已完成状态必须带完成时间。
6. 返回对象副本，减少调用方意外修改仓库内部记录的机会；本例字段都是原始值。

内存实现的方法内没有 `await`，检查与写入在当前同步执行段完成。将它换为数据库实现后，要用唯一约束、事务或条件更新维护同样的语义，不能在“查询”和“写入”之间加入异步等待后仍假定没有竞态。

`TaskInput` 的结构类型本身不能证明标题非空；这个约束来自解析入口。若还有其他公开入口，也要验证或通过专门的构造函数统一建立不变量。

### 3.3 进一步练习

1. 添加 `cancelled` 状态和取消原因，让所有状态展示函数做穷尽检查。
2. 给解析函数输入 `null`、数组、缺字段、空标题和损坏 JSON，验证错误分类。
3. 给仓库增加只读查询接口；修改查询得到的对象后，检查内部记录是否保持不变。
4. 把内存仓库替换为文件实现，分别验证解析失败、文件不存在和保存失败。
5. 批量导入任务，明确最大并发数、重复 ID 的处理方式及部分失败策略。
6. 把一次类型断言替换为实际的运行时证据，并说明保证增加在哪里。

每步都区分三种证据：类型检查通过、构建产物可执行、业务反例得到正确结果。

### 3.4 常见问题自测

| 问题 | 回答要点 |
| --- | --- |
| TypeScript 会自动验证接口响应吗？ | 不会，类型通常已擦除，输入需要运行时解析 |
| `interface` 与 Rust `trait` 一样吗？ | 不一样；结构兼容、实现生成和运行时分发机制不同 |
| `type UserId = string` 能区分订单 ID 吗？ | 不能，需要额外的名义区分或包装 |
| `any` 和 `unknown` 有什么关键差别？ | 前者放弃检查，后者使用前要求证据 |
| `as`、`satisfies` 与解析函数有什么区别？ | 断言、静态兼容检查、运行时验证是不同层次 |
| `readonly` 等于不可变对象吗？ | 不等于，别名仍可修改，通常也只是浅层约束 |
| `Omit<User, "password">` 会删除密码吗？ | 不会，它不改运行时对象，必须实际构造输出 |
| 为什么数组下标可能是 `undefined`？ | 类型没有证明该位置存在，开启索引检查后显式暴露风险 |
| `never` 为什么能做穷尽检查？ | 所有可能性排除后不再有可用值；新增分支会破坏该条件 |
| `async` 会创建线程吗？ | 不会；它组织 Promise 和暂停/恢复逻辑 |
| `Promise.all` 失败会取消剩余请求吗？ | 不会，需要底层支持的取消机制 |
| 单线程为什么仍可能丢失更新？ | `await` 允许多个操作的读、写阶段交错 |
| `target` / `lib` 能给运行环境安装新 API 吗？ | 不能，语法转换、声明与实际 API 是独立的 |
| 类型检查成功为什么还要执行产物？ | 模块加载、真实输入、运行环境与业务行为仍可能出错 |

## REF

以官方资料和运行时文档为主。配置、原生 `.ts` 支持及工具链行为应对照实际安装版本，不把学习笔记中的例子当作自动更新的版本承诺。

- [TypeScript Handbook](https://www.typescriptlang.org/docs/handbook/intro.html)：系统学习入口。
- [TypeScript Playground](https://www.typescriptlang.org/play)：观察推导、错误和 JS 输出。
- [TSConfig Reference](https://www.typescriptlang.org/tsconfig/)：逐项查编译选项。
- [TypeScript Modules Reference](https://www.typescriptlang.org/docs/handbook/modules/reference.html)：模块解析与输出规则。
- [TypeScript Type Compatibility](https://www.typescriptlang.org/docs/handbook/type-compatibility.html)：结构兼容及其权衡。
- [TypeScript Utility Types](https://www.typescriptlang.org/docs/handbook/utility-types.html)：内置类型工具。
- [TypeScript Declaration Files](https://www.typescriptlang.org/docs/handbook/declaration-files/introduction.html)：库声明文件的编写。
- [TypeScript GitHub](https://github.com/microsoft/TypeScript)：实现、设计讨论与问题追踪。
- [MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)：补齐 JS 值与执行语义。
- [Node.js TypeScript](https://nodejs.org/api/typescript.html)：Node 直接运行 TS 的能力和限制。
- [Node.js Event Loop](https://nodejs.org/learn/asynchronous-work/event-loop-timers-and-nexttick)：调度机制。
- [Node.js Don't Block the Event Loop](https://nodejs.org/learn/asynchronous-work/dont-block-the-event-loop)：性能与阻塞问题。
