package com.campusoverflow.bootstrap.demo;

import com.campusoverflow.identity.api.IdentityApi;
import com.campusoverflow.identity.application.AdminUserService;
import com.campusoverflow.identity.application.CourseService;
import com.campusoverflow.identity.application.CreateCourseCommand;
import com.campusoverflow.identity.application.CreateStaffCommand;
import com.campusoverflow.identity.application.RegisterUserCommand;
import com.campusoverflow.identity.application.UserRegistrationService;
import com.campusoverflow.identity.domain.CourseRole;
import com.campusoverflow.qa.application.command.AnswerCommandService;
import com.campusoverflow.qa.application.command.CommentService;
import com.campusoverflow.qa.application.command.PostCommentCommand;
import com.campusoverflow.qa.application.command.PostQuestionCommand;
import com.campusoverflow.qa.application.command.QuestionCommandService;
import com.campusoverflow.qa.application.command.VoteService;
import com.campusoverflow.qa.domain.TargetType;
import com.campusoverflow.reputation.application.BountyService;
import com.campusoverflow.reputation.api.ReputationApi;
import com.campusoverflow.shared.security.Actor;
import com.campusoverflow.shared.security.Role;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;

/**
 * 演示数据（仅 demo profile 生效，需与 dev 同时激活：`--spring.profiles.active=dev,demo`）：
 * 两门课、6 个账号、20 个问题，覆盖提问→回答→投票→认证→采纳→评论→悬赏全链路。
 * 课堂演示与验收时可直接登录查看效果；所有账号密码均为 {@value #PASSWORD}。
 */
@Component
@Profile("demo")
public class DemoDataSeeder implements ApplicationRunner {

    public static final String PASSWORD = "Campus2026";
    private static final Logger log = LoggerFactory.getLogger(DemoDataSeeder.class);

    private final IdentityApi identity;
    private final UserRegistrationService registration;
    private final AdminUserService admins;
    private final CourseService courses;
    private final QuestionCommandService questions;
    private final AnswerCommandService answers;
    private final VoteService votes;
    private final CommentService comments;
    private final BountyService bounties;
    private final ReputationApi reputation;

    /** 等待声誉账户投影的最长毫秒数；慢机器/冷启动可用配置调大，默认 10 秒。 */
    @Value("${co.demo.reputation-wait-ms:10000}")
    private long reputationWaitMs = 10_000L;

    public DemoDataSeeder(IdentityApi identity, UserRegistrationService registration, AdminUserService admins,
                          CourseService courses, QuestionCommandService questions, AnswerCommandService answers,
                          VoteService votes, CommentService comments, BountyService bounties, ReputationApi reputation) {
        this.identity = identity;
        this.registration = registration;
        this.admins = admins;
        this.courses = courses;
        this.questions = questions;
        this.answers = answers;
        this.votes = votes;
        this.comments = comments;
        this.bounties = bounties;
        this.reputation = reputation;
    }

    @Override
    public void run(ApplicationArguments args) {
        if (identity.findByDisplayName("系统管理员").isPresent()) {
            log.info("演示数据已存在，跳过初始化");
            return;
        }
        Actor system = new Actor(0L, "system", Role.ADMIN); // 引导用虚拟主体，仅用于创建第一个管理员

        long adminId = admins.createStaff(system, new CreateStaffCommand("admin01", "系统管理员",
                "admin@campus.edu.cn", PASSWORD, Role.ADMIN, "信息中心"));
        Actor admin = new Actor(adminId, "系统管理员", Role.ADMIN);

        long teacherId = admins.createStaff(admin, new CreateStaffCommand("T2001", "王老师", "wang@campus.edu.cn",
                PASSWORD, Role.TEACHER, "计算机工程学院"));
        long taId = admins.createStaff(admin, new CreateStaffCommand("TA3001", "李助教", "li@campus.edu.cn",
                PASSWORD, Role.TA, "计算机工程学院"));
        Actor teacher = new Actor(teacherId, "王老师", Role.TEACHER);
        Actor ta = new Actor(taId, "李助教", Role.TA);

        long mingId = registration.register(new RegisterUserCommand("2023001", "小明", "ming@campus.edu.cn",
                PASSWORD, "计算机工程学院", "计科2301"));
        long hongId = registration.register(new RegisterUserCommand("2023002", "小红", "hong@campus.edu.cn",
                PASSWORD, "计算机工程学院", "计科2301"));
        long gangId = registration.register(new RegisterUserCommand("2023003", "小刚", "gang@campus.edu.cn",
                PASSWORD, "计算机工程学院", "计科2302"));
        Actor ming = new Actor(mingId, "小明", Role.STUDENT);
        Actor hong = new Actor(hongId, "小红", Role.STUDENT);
        Actor gang = new Actor(gangId, "小刚", Role.STUDENT);
        List.of(mingId, hongId, gangId).forEach(id -> admins.verify(admin, id));
        // 声誉账户由「用户注册」领域事件经发件箱异步投影，注册事务提交后才会出现；
        // 发悬赏前必须等到账户就绪，否则 open() 会抛 NotFoundException。
        awaitReputationAccounts(teacherId, taId, mingId, hongId, gangId);

        long courseId = courses.create(teacher, new CreateCourseCommand("CS2001", "数据结构", "2026-秋"));
        courses.join(ta, courseId);
        courses.assignRole(teacher, courseId, taId, CourseRole.TA);
        List.of(ming, hong, gang).forEach(s -> courses.join(s, courseId));

        long q1 = questions.post(ming, new PostQuestionCommand(courseId, "红黑树插入新节点后为什么必须旋转？",
                """
                课上讲到红黑树插入后要做变色和旋转，我理解变色是为了维持“红节点不能相邻”，
                但是为什么某些情况下仅靠变色不够、一定要旋转？有没有一个直观的解释方式？

                ```java
                void insertFixup(Node z) { /* ... */ }
                ```
                """, List.of("数据结构", "红黑树")));

        long a1 = answers.submit(hong, q1, """
                关键在于**黑高**这个不变量：变色只能在局部交换红黑属性，不能改变某条路径上的黑节点个数分布；
                当“父节点与叔节点”颜色不同（叔节点为黑）时，单纯变色会破坏黑高平衡，只能通过旋转把子树结构改成
                可以合法变色的形态。可以这样记：**叔红变色、叔黑旋转**。
                """);
        answers.submit(teacher, q1, """
                补充一个动手的办法：用 5、3、7、1、2 这个序列手工插入一遍，
                在每一步画出树并标注黑高，你会看到第 5 个元素插入时不旋转必然出现两个相邻红节点。
                """);

        votes.cast(gang, TargetType.ANSWER, a1, 1);
        votes.cast(ming, TargetType.ANSWER, a1, 1);
        votes.cast(gang, TargetType.QUESTION, q1, 1);
        answers.endorse(teacher, a1);
        answers.accept(ming, q1, a1);
        comments.post(gang, new PostCommentCommand(TargetType.ANSWER, a1, null, "@小红 “叔红变色、叔黑旋转”这个口诀太好记了，谢谢！"));

        long q2 = questions.post(gang, new PostQuestionCommand(courseId,
                "Spring Boot 中 @Transactional 为什么在同类方法调用时会失效？",
                """
                我在 Service 里写了 `public void a() { b(); }`，其中 `b()` 上标了 `@Transactional`，
                但是抛异常后数据并没有回滚。换成从另一个 Bean 调用 `b()` 就正常了，这是为什么？
                """, List.of("java", "spring-boot", "事务")));
        bounties.open(teacher, q2, 50, 7);

        questions.post(hong, new PostQuestionCommand(courseId, "MySQL 的 ngram 全文索引是如何支持中文检索的？",
                """
                默认的全文索引按空格分词，对中文几乎无效。课程项目里用到了 `WITH PARSER ngram`，
                想知道它的分词粒度 `ngram_token_size` 如何影响检索效果和索引体积？
                """, List.of("mysql", "全文检索")));

        // ---------- 第二门课：让演示数据覆盖两个课程的筛选场景 ----------
        long course2 = courses.create(teacher, new CreateCourseCommand("CS2002", "操作系统", "2026-秋"));
        List.of(ming, hong, gang).forEach(s -> courses.join(s, course2));

        // ---------- 补足到 20 个问题（答辩要求 ≥20 个问题、≥5 个标签） ----------
        long q4 = ask(ming, course2, "进程和线程到底差在哪？为什么线程切换更便宜？",
                """
                课本上说进程是资源分配单位、线程是调度单位，但我想知道更本质的差别：
                线程切换便宜是因为不用换页表吗？如果两个线程属于不同进程，切换代价是不是就和不换页表的进程切换差不多了？
                """, "操作系统", "进程");

        long q5 = ask(hong, course2, "死锁的四个必要条件里，哪一个最容易在代码里被打破？",
                """
                互斥、占有并等待、不可剥夺、循环等待。实际工程里最常动的是哪一条？
                我们项目里用 `synchronized` 嵌套调用时曾经卡死过，想听听定位思路。
                """, "操作系统", "并发");

        long q6 = ask(gang, course2, "页式虚拟内存的缺页中断处理流程是怎样的？",
                """
                缺页后 OS 具体做了哪几步？为什么要先检查地址合法性，再决定是换入还是报段错误？
                以及“写时复制”（COW）在 fork 之后是怎么触发的？
                """, "操作系统", "内存");

        ask(ming, course2, "LRU 页面置换为什么在实际系统里很少真正实现？",
                """
                纯 LRU 需要每次访问都维护链表，代价太高。实际用的是 Clock / 二次机会算法，
                它和 LRU 的差距有多大？为什么这样可以接受？
                """, "操作系统", "缓存");

        ask(hong, courseId, "为什么说 HashMap 的树化阈值是 8？",
                """
                JDK 8 把链表转红黑树的阈值定在 8，注释里说是泊松分布推导出来的。
                想确认这个 8 和“退化到 O(log n)”之间是什么关系，为什么不是 6 或 10？
                """, "java", "集合");

        ask(gang, courseId, "ConcurrentHashMap 的 size() 为什么不保证精确？",
                """
                文档说 `size()` 是估计值。它是怎么统计的？为什么不能像 `synchronized` 那样加锁拿一个准确值？
                业务里如果要精确计数应该怎么做？
                """, "java", "并发");

        long q9 = ask(ming, courseId, "索引列上用了函数，为什么就用不到索引了？",
                """
                我把 `WHERE created_at > ...` 改成 `WHERE DATE(created_at) = ...` 之后，执行计划从 range 变成了全表扫。
                是优化器无法在函数结果上使用 B+ 树吗？有没有既保留函数语义又能走索引的写法？
                """, "mysql", "索引");

        ask(hong, courseId, "为什么 InnoDB 用 B+ 树而不是 B 树？",
                """
                两者都是多路平衡树。B+ 树的非叶子节点只存键、不存数据，所以扇出更大、树更矮；
                另外叶子节点串成链表便于范围扫描。这两个理由哪个更关键？
                """, "mysql", "数据结构");

        ask(gang, courseId, "Spring 事务传播级别 REQUIRES_NEW 在什么场景下会踩坑？",
                """
                外层事务里调用一个 `REQUIRES_NEW` 的方法，它会挂起外层事务、开一个新连接。
                如果连接池很小、并发又高，是不是容易出现连接耗尽或者死锁？
                """, "spring-boot", "事务");

        ask(ming, courseId, "Redis 缓存和数据库双写时，先删缓存还是先更新库？",
                """
                Cache-Aside 的经典问题：先删缓存再更新库，中间有并发读会把旧值写回缓存；
                先更新库再删缓存，删失败就长期不一致。工程上一般怎么选，为什么？
                """, "redis", "缓存");

        ask(hong, courseId, "JVM 堆为什么要分新生代和老年代？",
                """
                分代假说认为大多数对象很快死亡。基于这个假设，新生代用复制算法、老年代用标记整理，
                各取所长。想确认：对象什么时候晋升到老年代，晋升年龄和 Survivor 比例怎么影响 GC 停顿？
                """, "jvm", "内存");

        ask(gang, courseId, "TCP 三次握手为什么不能是两次？",
                """
                两次握手的问题是服务端无法确认客户端还“活着”，而且历史重复的 SYN 会被当成新连接。
                但为什么四次也不行（或者说没必要）？
                """, "网络", "tcp");

        ask(ming, courseId, "HTTP 的 Keep-Alive 和 TCP 的长连接是一回事吗？",
                """
                我看到响应头里有 `Connection: keep-alive`，也听说 TCP 本身就有连接复用。
                它们分别在哪一层起作用？为什么 HTTP/2 之后这个头部就基本不用了？
                """, "网络", "http");

        ask(hong, courseId, "快速排序最坏情况退化到 O(n²)，工程上怎么规避？",
                """
                对已排序数组取首元素做基准就会退化。三数取中、随机化基准、内省排序（introsort）
                各自的效果和代价是什么？JDK 的 `Arrays.sort` 用的是哪种？
                """, "算法", "复杂度");

        ask(gang, courseId, "布隆过滤器为什么会误判，却不能漏判？",
                """
                多个哈希函数把元素映射到位数组的若干位。位都为 1 只能说明“可能存在”，
                所以有假阳性；而元素确实存在时所有位必然为 1，所以不会假阴性。这个推理对吗？
                """, "算法", "缓存");

        ask(ming, courseId, "数据库读写分离后，主从延迟导致读到旧数据怎么办？",
                """
                刚写完立刻读，从库还没同步，页面就显示旧状态。
                除了“强制读主”，还有哪些做法（会话粘滞、GTID 等待、版本号校验）？
                各自适合什么场景？
                """, "mysql", "一致性");

        ask(hong, courseId, "@Async 方法里抛异常为什么日志里看不到？",
                """
                `@Async` 返回 `void` 时异常会被吞掉，只有返回 `Future` 才能通过 `get()` 抛出来。
                这是为什么？生产上应该怎么统一兜底？
                """, "spring-boot", "并发");

        // 三条回答挂在新增问题上，保证排行榜与声誉页有非零数据
        answers.submit(hong, q4, """
                线程切换便宜主要是因为不用切换地址空间：页表、TLB 都不用换。
                跨进程的两个线程切换，本质上已经退化成一次进程切换了。
                """);
        answers.submit(gang, q5, """
                最容易打破的是“占有并等待”：申请锁之前先释放已持有的锁，或者用 `tryLock` 带超时。
                我们当时的卡死就是嵌套加锁顺序不一致。
                """);
        answers.submit(gang, q9, """
                优化器在函数结果上没法用 B+ 树的有序性。可以改成等价的区间条件，
                比如把 `DATE(created_at) = '2026-12-09'` 写成 `created_at >= '2026-12-09' AND created_at < '2026-12-10'`。
                """);
        long a6 = answers.submit(hong, q6, """
                缺页后先查地址是否落在进程的合法 VMA 内，不合法就 SIGSEGV；
                合法但页不在内存，才去空闲页框或置换算法里找一个牺牲页，把内容读进来并更新页表。
                """);
        votes.cast(ming, TargetType.ANSWER, a6, 1);

        log.info("演示数据初始化完成：管理员 admin01 / 教师 T2001 / 助教 TA3001 / 学生 2023001-2023003，密码 {}", PASSWORD);
    }

    /**
     * 等待异步投影出来的声誉账户就绪：发件箱中继每 500 ms 轮询一次，默认最多等 10 秒
     * （可用 {@code co.demo.reputation-wait-ms} 覆盖，慢机器/冷启动时不必改代码）。
     *
     * <p>超时直接抛 {@link IllegalStateException} 让启动失败：若只告警后继续，后面
     * {@code bounties.open()} 会抛「声誉账户不存在」，日志把真实原因（中继没跑或投影失败）
     * 掩盖成「账户不存在」，排查方向全错。demo profile 启动失败比演示中途炸掉更容易发现。
     */
    private void awaitReputationAccounts(long... userIds) {
        List<Long> ids = new ArrayList<>();
        for (long id : userIds) {
            ids.add(id);
        }
        long deadline = System.currentTimeMillis() + reputationWaitMs;
        while (System.currentTimeMillis() < deadline) {
            Map<Long, Integer> ready = reputation.reputations(ids);
            if (ready.size() == ids.size()) {
                log.info("声誉账户已就绪：{}", ids);
                return;
            }
            try {
                Thread.sleep(500L);
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
                throw new IllegalStateException("等待声誉账户就绪时线程被中断", e);
            }
        }
        List<Long> missing = new ArrayList<>(ids);
        missing.removeAll(reputation.reputations(ids).keySet());
        log.error("等待声誉账户就绪超时（{} ms）：{} 未投影", reputationWaitMs, missing);
        throw new IllegalStateException("发件箱中继未在 " + reputationWaitMs
                + " ms 内投影出声誉账户，请检查 outbox relay 是否启用；未就绪用户：" + missing);
    }

    /** 提问的简写封装：演示数据只关心标题、正文与标签。 */
    private long ask(Actor actor, long courseId, String title, String body, String... tags) {
        return questions.post(actor, new PostQuestionCommand(courseId, title, body, List.of(tags)));
    }
}
