# spring-javaformat 基线

本文件描述 `spring-javaformat` 工具的集成要求与验证方式。
**仅适用于使用 Maven 或 Gradle 的 Java/Spring 项目**。

来源：[spring-io/spring-javaformat](https://github.com/spring-io/spring-javaformat)

## 集成要求

### Maven 项目

`pom.xml` 必须包含以下插件：

```xml
<plugin>
  <groupId>io.spring.javaformat</groupId>
  <artifactId>spring-javaformat-maven-plugin</artifactId>
  <version>0.0.43</version>
  <executions>
    <execution>
      <phase>validate</phase>
      <goals>
        <goal>validate</goal>
      </goals>
    </execution>
  </executions>
</plugin>
```

### Gradle 项目

`build.gradle` 或 `build.gradle.kts` 必须包含：

```kotlin
plugins {
    id("io.spring.javaformat") version "0.0.43"
}
```

## 验证命令

| 操作 | Maven | Gradle |
|---|---|---|
| 仅检查（CI 用） | `./mvnw spring-javaformat:validate` | `./gradlew checkFormat` |
| 自动格式化 | `./mvnw spring-javaformat:apply` | `./gradlew format` |

**CI 闸门要求：** `validate` 命令退出码必须为 `0`。

## 证据记录要求

每次 `wuxi-sdd-verify` 时，必须将以下内容写入 `evidence/manifest.yaml`：

```yaml
- id: EVID-FORMAT-001
  type: format
  command: "./mvnw spring-javaformat:validate"
  exit_code: 0
  timestamp: "<执行时间>"
  artifact: "evidence/format-check.txt"
  covers: ["NFR-FORMAT-001"]
```

命令的标准输出必须保存到 `evidence/format-check.txt`。

## 常见问题

| 问题 | 处理方式 |
|---|---|
| 版本不匹配 | 在 `pom.xml` 中锁定版本，不使用 LATEST |
| 遗留代码大量违规 | 先执行 `apply` 一次性格式化，单独提交，不混入功能改动 |
| 本地无 Maven Wrapper | 使用 `mvn` 替代 `./mvnw`，记录在 `verify-log.md` 或 `tasks.md` |

## 覆盖规则

若团队已有其他格式化工具（如 Spotless），在 `.sdd/constitution.md` 中声明覆盖，
提供等效的验证命令作为格式化闸门依据，本文件要求不再强制适用。
