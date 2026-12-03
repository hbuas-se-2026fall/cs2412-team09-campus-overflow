package com.campusoverflow.identity.infrastructure.security;

import com.campusoverflow.identity.application.LoginThrottle;
import java.time.Duration;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Component;

/**
 * 基于 Redis 固定窗口计数的登录限流：同一账号 1 分钟内失败 N 次即锁定到窗口结束。
 *
 * <p><b>Redis 不可用时的行为由 {@code co.security.login-throttle.fail-open} 决定</b>，
 * 默认 {@code false}（fail-closed，视为已超限、拒绝登录）：
 *
 * <ul>
 *   <li><b>fail-closed（默认，生产）</b>：Redis 故障时拒绝登录。宁可短暂不可用，
 *       也不能让攻击者通过"打挂 Redis"获得无限次密码尝试——否则限流形同虚设。</li>
 *   <li><b>fail-open（仅本地开发）</b>：Redis 故障时放行。用于本机未装 Redis 的场景，
 *       在 {@code application-dev.yml} 中显式开启。</li>
 * </ul>
 *
 * <p>降级只打一条告警，避免 Redis 长时间不可用时刷爆日志。
 */
@Component
public class RedisLoginThrottle implements LoginThrottle {

    private static final Logger log = LoggerFactory.getLogger(RedisLoginThrottle.class);
    private static final Duration WINDOW = Duration.ofMinutes(1);

    private final StringRedisTemplate redis;
    private final int maxFailures;
    private final boolean failOpen;
    private volatile boolean degraded;

    public RedisLoginThrottle(
            StringRedisTemplate redis,
            @Value("${co.security.login-max-failures:5}") int maxFailures,
            @Value("${co.security.login-throttle.fail-open:false}") boolean failOpen) {
        this.redis = redis;
        this.maxFailures = maxFailures;
        this.failOpen = failOpen;
    }

    @Override
    public boolean isBlocked(String username) {
        try {
            String v = redis.opsForValue().get(key(username));
            return v != null && Integer.parseInt(v) >= maxFailures;
        } catch (RuntimeException e) {
            degrade("isBlocked", e);
            // fail-closed 时视为已超限：拒绝比放行安全，避免「打挂 Redis 换无限次尝试」
            return !failOpen;
        }
    }

    @Override
    public void recordFailure(String username) {
        try {
            Long count = redis.opsForValue().increment(key(username));
            if (count != null && count == 1L) {
                redis.expire(key(username), WINDOW);
            }
        } catch (RuntimeException e) {
            degrade("recordFailure", e);
        }
    }

    @Override
    public void reset(String username) {
        try {
            redis.delete(key(username));
        } catch (RuntimeException e) {
            degrade("reset", e);
        }
    }

    private void degrade(String op, RuntimeException e) {
        if (!degraded) {
            degraded = true;
            log.warn("登录限流降级：Redis 不可用（{}），当前策略 fail-open={}。原因：{}",
                    op, failOpen, e.getMessage());
        }
    }

    private static String key(String username) {
        return "id:login-fail:" + username;
    }
}
