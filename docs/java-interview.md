# Java 后端面试八股文（核心知识点整理）

Java 后端面试高频考点，涵盖基础、集合、多线程、JVM、Spring、MySQL、Redis 等核心模块。

## 一、Java 基础

### 1.1 == 和 equals 的区别

- **`==`**：比较基本类型时比**值**，比较引用类型时比**地址**。
- **`equals`**：Object 类中默认也是比地址，但 String、Integer 等重写了 `equals`，比的是**内容**。

```java
String a = new String("hello");
String b = new String("hello");
System.out.println(a == b);       // false（不同对象，地址不同）
System.out.println(a.equals(b));  // true （内容相同）
```

### 1.2 重写 equals 为什么必须重写 hashCode

HashMap / HashSet 底层先通过 `hashCode` 定位桶，再用 `equals` 比较。如果两个对象 `equals` 相等但 `hashCode` 不同，HashSet 会把它们当成不同元素，破坏 Set 的"不重复"约定。

```java
// 正确做法：equals 和 hashCode 一起重写
@Override
public boolean equals(Object o) {
    if (this == o) return true;
    if (!(o instanceof User)) return false;
    return id == ((User) o).id;
}

@Override
public int hashCode() {
    return Objects.hash(id);
}
```

### 1.3 String、StringBuilder、StringBuffer

| 类型 | 可变性 | 线程安全 | 性能 | 适用场景 |
|------|--------|----------|------|----------|
| String | 不可变 | 安全 | 拼接慢 | 少量字符串操作 |
| StringBuilder | 可变 | 不安全 | 快 | 单线程大量拼接 |
| StringBuffer | 可变 | 安全（synchronized） | 中等 | 多线程大量拼接 |

### 1.4 Java 面向对象三大特性

- **封装**：隐藏内部实现细节，只暴露接口。`private` 字段 + `public` getter/setter。
- **继承**：子类复用父类代码，`extends` 关键字。Java 单继承，多实现。
- **多态**：同一方法不同行为。重载（编译时多态）+ 重写（运行时多态）。

### 1.5 接口和抽象类的区别

| 对比项 | 接口（interface） | 抽象类（abstract class） |
|--------|------------------|------------------------|
| 实例化 | 不能 | 不能 |
| 构造方法 | 没有 | 有 |
| 多实现/继承 | 可多实现 | 只能单继承 |
| 方法体 | JDK8+ 可有 default 方法 | 可有普通方法 |
| 字段 | 只能 public static final | 无限制 |
| 设计层面 | "能做什么"的契约 | "是什么"的模板 |

---

## 二、集合

### 2.1 Java 集合框架总览

```
Collection                     Map
├── List                       ├── HashMap
│   ├── ArrayList              ├── LinkedHashMap
│   ├── LinkedList             ├── TreeMap
│   └── Vector（线程安全）     └── ConcurrentHashMap
├── Set
│   ├── HashSet
│   ├── LinkedHashSet
│   └── TreeSet
└── Queue
    ├── LinkedList
    └── PriorityQueue
```

### 2.2 ArrayList vs LinkedList

| 对比项 | ArrayList | LinkedList |
|--------|-----------|------------|
| 底层结构 | 动态数组 | 双向链表 |
| 随机访问 | O(1) | O(n) |
| 头/中部插入 | O(n)（需搬移） | O(1) |
| 内存占用 | 只存数据 | 每个节点多两个指针 |
| 适用场景 | 查多改少 | 频繁头/中部插入删除 |

### 2.3 HashMap 底层原理（JDK 1.8）

**数据结构**：数组 + 链表 + 红黑树

- **put 流程**：
  1. 对 key 求 `hashCode`，高位异或运算得到 hash 值
  2. `hash & (n-1)` 计算桶下标
  3. 桶为空 → 直接插入
  4. 桶非空 → `equals` 比较，相同覆盖，不同则追加
  5. 链表长度 **≥ 8** 且数组长度 **≥ 64** → 链表转红黑树
  6. 元素数量 > 容量 × 负载因子 → **扩容为原来 2 倍**

- **默认容量**：16，**负载因子**：0.75
- **为什么用红黑树**：链表查询 O(n)，红黑树 O(log n)，防止 hash 碰撞攻击导致链表退化。

### 2.4 ConcurrentHashMap 如何保证线程安全（JDK 1.8）

- **JDK 1.7**：分段锁（Segment），默认 16 段，并发度 16
- **JDK 1.8**：CAS + synchronized，锁粒度到**桶级别**
  - 桶为空 → CAS 插入
  - 桶非空 → synchronized 锁住桶的头节点
  - 扩容时多线程协同迁移数据

---

## 三、多线程

### 3.1 线程的生命周期

```
NEW → RUNNABLE → BLOCKED/WAITING/TIMED_WAITING → TERMINATED
```

- **NEW**：new Thread()，还没 start
- **RUNNABLE**：就绪 + 运行（Java 统一为 Runnable）
- **BLOCKED**：等待 synchronized 锁
- **WAITING**：wait/join（无限等待）
- **TIMED_WAITING**：sleep(timeout)/wait(timeout)
- **TERMINATED**：run 执行完毕

### 3.2 synchronized 原理

- **对象头 Mark Word** 记录锁状态：无锁 → 偏向锁 → 轻量级锁 → 重量级锁（锁升级）
- **方法级**：ACC_SYNCHRONIZED 标志
- **代码块级**：monitorenter / monitorexit 指令
- **JDK 1.6 后大量优化**：锁粗化、锁消除、偏向锁、自旋锁

```java
// 对象锁
public synchronized void method() { }

// 类锁
public static synchronized void staticMethod() { }

// 代码块锁
synchronized (obj) {
    // 临界区
}
```

### 3.3 volatile 关键字

- **可见性**：修改立即刷新到主内存，读直接从主内存读
- **禁止指令重排**：内存屏障
- **不保证原子性**：`i++` 这类复合操作不行
- 适用场景：状态标志位、DCL 单例中双重检查

### 3.4 ThreadLocal

每个线程维护自己的变量副本，互不干扰。底层是 `ThreadLocalMap`，key 是 ThreadLocal 的弱引用。

```java
ThreadLocal<SimpleDateFormat> threadLocal = ThreadLocal.withInitial(
    () -> new SimpleDateFormat("yyyy-MM-dd")
);
// 用完后记得 remove()，防止内存泄漏
threadLocal.remove();
```

### 3.5 线程池（重要）

**七大参数**：

```java
public ThreadPoolExecutor(int corePoolSize,      // 核心线程数
                          int maximumPoolSize,   // 最大线程数
                          long keepAliveTime,    // 空闲存活时间
                          TimeUnit unit,
                          BlockingQueue<Runnable> workQueue, // 工作队列
                          ThreadFactory threadFactory,
                          RejectedExecutionHandler handler)  // 拒绝策略
```

**工作流程**：核心线程 → 工作队列 → 最大线程 → 拒绝策略

**四种拒绝策略**：
- `AbortPolicy`（默认）：抛异常
- `CallerRunsPolicy`：调用者线程执行
- `DiscardPolicy`：静默丢弃
- `DiscardOldestPolicy`：丢弃最旧任务

**常用线程池**（不推荐直接使用，建议手动 `new ThreadPoolExecutor`）：
- `newFixedThreadPool(n)` — 固定大小，无界队列，可能 OOM
- `newCachedThreadPool()` — 弹性，最大线程无限，可能 OOM
- `newSingleThreadExecutor()` — 单线程

---

## 四、JVM

### 4.1 JVM 内存结构

```
JVM 运行时数据区
├── 线程私有
│   ├── 程序计数器（PC Register）
│   ├── 虚拟机栈（JVM Stack / 栈帧）
│   └── 本地方法栈（Native Stack）
└── 线程共享
    ├── 堆（Heap）— 对象实例
    └── 方法区（元空间 Metaspace）— 类信息、常量、静态变量
```

### 4.2 堆内存分代

```
堆 = 新生代(1/3) + 老年代(2/3)
新生代 = Eden(8) + Survivor0(1) + Survivor1(1)
```

- **对象优先在 Eden 分配**
- Minor GC 时存活对象 → Survivor（标记年龄+1）
- 年龄到 **15**（默认） → 晋升老年代
- 大对象直接进老年代（-XX:PretenureSizeThreshold）

### 4.3 垃圾回收算法

| 算法 | 描述 | 优缺点 |
|------|------|--------|
| 标记-清除 | 标记垃圾 → 清除 | 产生碎片 |
| 标记-整理 | 标记垃圾 → 存活对象前移 | 无碎片，耗时长 |
| 复制 | 存活对象复制到新空间 | 无碎片，浪费一半空间 |
| 分代收集 | 新生代用复制，老年代用标记-整理 | 主流方案 |

### 4.4 常见垃圾收集器

- **Serial / Serial Old**：单线程，适合客户端
- **Parallel Scavenge / Parallel Old**：多线程，吞吐量优先，**JDK 8 默认**
- **ParNew + CMS**：低延迟，CMS 标记-清除（有碎片）
- **G1**：Region 划分，可预测停顿，**JDK 9+ 默认**，JDK 14 移除 CMS
- **ZGC / Shenandoah**：超低延迟（<10ms），大堆场景

### 4.5 类加载过程

```
加载 → 连接（验证 → 准备 → 解析）→ 初始化 → 使用 → 卸载
```

**双亲委派模型**：
```
Bootstrap ClassLoader（启动类加载器，加载 rt.jar）
  └── Extension ClassLoader（扩展类加载器，jre/lib/ext）
        └── Application ClassLoader（应用类加载器，classpath）
              └── 自定义 ClassLoader
```

- 向上委派查找，向下委派加载
- 目的：防止核心类被篡改，保证类的唯一性

---

## 五、Spring 框架

### 5.1 IoC（控制反转）和 DI（依赖注入）

- **IoC**：把对象创建和管理的控制权交给 Spring 容器，不再自己 new
- **DI**：IoC 的实现方式，通过构造器/Setter/字段注入依赖
- Bean 生命周期：实例化 → 属性填充 → Aware 回调 → BeanPostProcessor 前置处理 → init-method → BeanPostProcessor 后置处理 → 使用 → destroy-method

### 5.2 Spring Bean 作用域

| 作用域 | 描述 |
|--------|------|
| singleton | 默认，整个容器只有一个实例 |
| prototype | 每次获取都创建新实例 |
| request | 每个 HTTP 请求一个实例 |
| session | 每个 HTTP Session 一个实例 |

### 5.3 AOP（面向切面编程）

在不修改原代码的情况下给方法增强功能（日志、事务、权限）。

```java
@Aspect
@Component
public class LogAspect {
    @Around("@annotation(com.example.Log)")
    public Object log(ProceedingJoinPoint pjp) throws Throwable {
        System.out.println("开始执行：" + pjp.getSignature());
        Object result = pjp.proceed();
        System.out.println("执行结束：" + pjp.getSignature());
        return result;
    }
}
```

- 底层：**JDK 动态代理**（接口）或 **CGLIB 代理**（类）

### 5.4 Spring 事务

```java
@Transactional(rollbackFor = Exception.class,
               propagation = Propagation.REQUIRED,
               isolation = Isolation.READ_COMMITTED)
```

**传播行为**：
- **REQUIRED**（默认）：有事务就加入，没有就新建
- **REQUIRES_NEW**：总是新建事务，挂起当前
- **NESTED**：嵌套事务，支持 savepoint 回滚

**隔离级别**：

| 级别 | 脏读 | 不可重复读 | 幻读 |
|------|------|-----------|------|
| READ_UNCOMMITTED | ✓ | ✓ | ✓ |
| READ_COMMITTED | ✗ | ✓ | ✓ |
| REPEATABLE_READ | ✗ | ✗ | ✓ |
| SERIALIZABLE | ✗ | ✗ | ✗ |

### 5.5 Spring Boot 自动配置原理

`@SpringBootApplication` 包含：
1. `@SpringBootConfiguration`：标识配置类
2. `@EnableAutoConfiguration`：通过 `@Import(AutoConfigurationImportSelector)` 加载 `META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports` 中的配置类
3. `@ComponentScan`：扫描当前包及子包的组件

`@Conditional` 注解按条件加载 Bean（如 `@ConditionalOnClass`、`@ConditionalOnMissingBean`）。

---

## 六、MySQL

### 6.1 索引

**B+Tree 索引**（InnoDB 默认）：

- **聚簇索引**：叶子节点存**完整行数据**，主键索引就是聚簇索引
- **二级索引**：叶子节点存**主键值**，需要**回表**查完整数据
- **覆盖索引**：查询列都在索引中 → 不回表

```sql
-- 如果 (name, age) 是联合索引，以下查询不回表：
SELECT name, age FROM user WHERE name = '张三';
```

### 6.2 最左前缀原则

联合索引 `(a, b, c)` → 索引生效：`a`、`a,b`、`a,b,c`，跳过 a 则索引失效。

```sql
-- 走索引
SELECT * FROM t WHERE a = 1 AND b = 2;
SELECT * FROM t WHERE a = 1 AND c = 3;  -- 走了 a，c 不走

-- 不走索引
SELECT * FROM t WHERE b = 2;            -- 跳过 a，全失效
SELECT * FROM t WHERE a = 1 OR b = 2;   -- OR 分开索引
```

### 6.3 事务 ACID 和 MVCC

- **A**（原子性）：undo log
- **C**（一致性）：由其他三者保证
- **I**（隔离性）：MVCC + 锁
- **D**（持久性）：redo log

**MVCC**（多版本并发控制）：
- `trx_id`、`roll_pointer`、`ReadView`
- 快照读（普通 SELECT）不加锁
- 当前读（SELECT ... FOR UPDATE）加锁

### 6.4 SQL 优化思路

1. **EXPLAIN** 查看执行计划（重点关注 type、rows、Extra）
2. type 从好到差：`system > const > eq_ref > ref > range > index > ALL`
3. 避免 `SELECT *`，只查需要的列（利用覆盖索引）
4. WHERE 中避免对索引列使用函数：`WHERE date(create_time) = '2025-01-01'` 索引失效
5. 隐式类型转换导致索引失效：`WHERE phone = 13800138000` 但 phone 是 varchar
6. LIKE `'%keyword'` 左侧模糊不走索引
7. 大表分页优化：用**延迟关联**或**游标**替代 `OFFSET`

---

## 七、Redis

### 7.1 五种基本数据类型

| 类型 | 底层结构 | 常见命令 | 使用场景 |
|------|---------|---------|---------|
| String | SDS/Int | SET/GET/INCR | 缓存、计数、分布式锁 |
| Hash | 哈希表/压缩列表 | HSET/HGET | 对象存储 |
| List | 快速链表 | LPUSH/RPOP | 消息队列、时间线 |
| Set | 哈希表/整数集合 | SADD/SINTER | 标签、共同好友 |
| ZSet | 跳表+哈希表 | ZADD/ZRANGE | 排行榜 |

### 7.2 缓存常见问题

| 问题 | 原因 | 解决方案 |
|------|------|---------|
| 缓存穿透 | 查不存在的 key，直接打到 DB | 布隆过滤器 + 空值缓存 |
| 缓存击穿 | 热点 key 过期，大量请求打 DB | 互斥锁 / 逻辑过期 |
| 缓存雪崩 | 大量 key 同时过期 | 过期时间加随机值 + 多级缓存 |

### 7.3 持久化

- **RDB**：快照，fork 子进程写 dump.rdb。恢复快，可能丢最后一批数据
- **AOF**：追加写每一条命令。数据更安全，但文件大恢复慢
- 建议：**RDB + AOF 混合持久化**（Redis 4.0+）

### 7.4 分布式锁

```java
// 加锁
String lockKey = "order:" + orderId;
boolean locked = redisTemplate.opsForValue()
    .setIfAbsent(lockKey, clientId, 30, TimeUnit.SECONDS);

// 解锁（Lua 脚本保证原子性）
String script = "if redis.call('get', KEYS[1]) == ARGV[1] then " +
                "return redis.call('del', KEYS[1]) else return 0 end";
redisTemplate.execute(new DefaultRedisScript<>(script, Long.class),
    Collections.singletonList(lockKey), clientId);
```

**Redisson** 提供看门狗自动续期，简化分布式锁使用。

---

## 八、计算机网络 & 操作系统

### 8.1 HTTP 常见状态码

| 状态码 | 含义 |
|--------|------|
| 200 | OK |
| 301 | 永久重定向 |
| 302 | 临时重定向 |
| 400 | 请求参数错误 |
| 401 | 未认证 |
| 403 | 无权限 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |
| 502 | 网关错误 |
| 503 | 服务不可用 |

### 8.2 TCP 三次握手 / 四次挥手

**三次握手**：
```
客户端 → SYN=1, seq=x          → 服务端
客户端 ← SYN=1, ACK=1, seq=y, ack=x+1 ← 服务端
客户端 → ACK=1, seq=x+1, ack=y+1     → 服务端
```

**四次挥手**：
```
客户端 → FIN=1, seq=u          → 服务端
客户端 ← ACK=1, seq=v, ack=u+1 ← 服务端
客户端 ← FIN=1, ACK=1, seq=w, ack=u+1 ← 服务端
客户端 → ACK=1, seq=u+1, ack=w+1     → 服务端
```

- **为什么三次**：防止过期连接请求导致服务端资源浪费
- **为什么四次**：TCP 全双工，双方独立关闭
- **TIME_WAIT**：主动关闭方等待 2MSL，确保最后的 ACK 能被对方收到

---

## 九、系统设计常见题

### 9.1 如何设计一个秒杀系统

1. **前端**：按钮置灰、验证码、限流
2. **网关**：IP 级别限流
3. **应用层**：Redis 预减库存 → 消息队列异步下单 → DB 最终扣减
4. **防超卖**：Redis `decr` + Lua 脚本原子操作，DB update 时 `where stock > 0`
5. **削峰**：消息队列缓冲
6. **容灾**：限流 + 熔断 + 降级

### 9.2 如何保证接口幂等性

- **token 机制**：先获取 token，请求带 token，服务端校验后删除
- **数据库唯一索引**：利用唯一约束防止重复
- **状态机**：如订单"待支付 → 已支付"，不允许逆向
- **乐观锁**：`UPDATE ... SET version = version + 1 WHERE version = ?`

---

持续更新中，欢迎 Star ⭐ 和 PR 补充更多面试题！
