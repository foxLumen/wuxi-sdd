# Spring 代码风格基线

本文件是 SDD 宪章的默认 Java/Spring 代码风格基线。
**仅适用于 Java/Spring 项目**。非 Java 项目忽略本文件。

来源：[Spring Framework 官方代码风格](https://github.com/spring-projects/spring-framework/wiki/Code-Style)

## 格式规则

| 规则 | 要求 |
|---|---|
| 缩进 | 1 个 Tab（不使用空格缩进） |
| 行宽 | 最大 120 字符 |
| 开大括号 | 与语句同行，不换行 |
| 空行 | 类成员之间保留一个空行 |
| 尾空白 | 禁止行尾空白 |
| 文件结尾 | 必须以换行符结尾 |

## Import 规则

- 不使用通配符导入（禁止 `import java.util.*`）。
- 导入顺序：`java.*` → `javax.*` → 第三方库 → 项目内部包，每组之间空一行。
- 未使用的 import 必须删除。

## 命名规则

| 元素 | 规则 |
|---|---|
| 类名 | UpperCamelCase |
| 方法名 | lowerCamelCase |
| 常量 | UPPER_SNAKE_CASE |
| 局部变量 | lowerCamelCase |
| 包名 | 全小写，不使用下划线 |

## 注释规则

- 公共 API（public/protected 方法和类）必须有 Javadoc。
- Javadoc 第一句为完整描述性句子，以句号结尾。
- 不得写自解释的冗余注释（如 `// 获取名称` 配合 `getName()`）。

## Spring 特定规则

- 注解放在独立行，不与方法声明同行（`@Override` 除外）。
- `@Autowired` 构造器注入优先于字段注入。
- Bean 方法必须加 `@Bean` 注解，不得省略。

## 可验证性

以下命令可在 CI 中验证本基线（结合 `spring-javaformat`）：

```bash
# 检查（不修改文件）
./mvnw spring-javaformat:validate

# 自动格式化
./mvnw spring-javaformat:apply
```

验证退出码必须为 `0` 才能通过闸门。

## 覆盖规则

若团队使用 Google Java Style 或其他规范，在 `.sdd/constitution.md` 中声明覆盖，
并提供对应的验证命令，取代上述命令作为闸门依据。
