package com.campusoverflow.identity.infrastructure.security;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatCode;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.data.redis.RedisConnectionFailureException;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.core.ValueOperations;

/**
 * 登录限流行为：Redis 可用时正常拦截；Redis 故障时按 fail-open 开关决定放行还是拒绝。
 *
 * <p>默认 fail-closed：Redis 故障视为已超限。原因是限流若在故障时无条件放行，
 * 攻击者只要打挂 Redis 就能获得无限次密码尝试。本地开发在 application-dev.yml 显式开启 fail-open。
 */
class RedisLoginThrottleTest {

    private static final int MAX_FAILURES = 5;

    private StringRedisTemplate redis;
    private ValueOperations<String, String> ops;

    @BeforeEach
    @SuppressWarnings("unchecked")
    void setUp() {
        redis = mock(StringRedisTemplate.class);
        ops = mock(ValueOperations.class);
    }

    private RedisLoginThrottle throttle(boolean failOpen) {
        return new RedisLoginThrottle(redis, MAX_FAILURES, failOpen);
    }

    @Test
    void blocksWhenFailuresReachThreshold() {
        when(redis.opsForValue()).thenReturn(ops);
        when(ops.get(anyString())).thenReturn(String.valueOf(MAX_FAILURES));

        assertThat(throttle(false).isBlocked("alice")).isTrue();
    }

    @Test
    void allowsWhenBelowThreshold() {
        when(redis.opsForValue()).thenReturn(ops);
        when(ops.get(anyString())).thenReturn("2");

        assertThat(throttle(false).isBlocked("alice")).isFalse();
    }

    @Test
    void allowsWhenNoRecordExists() {
        when(redis.opsForValue()).thenReturn(ops);
        when(ops.get(anyString())).thenReturn(null);

        assertThat(throttle(false).isBlocked("alice")).isFalse();
    }

    /** 生产默认策略：Redis 故障时拒绝登录，否则「打挂 Redis」等于关闭暴力破解防护。 */
    @Test
    void failsClosedByDefaultWhenRedisIsDown() {
        when(redis.opsForValue()).thenThrow(new RedisConnectionFailureException("connection refused"));

        assertThat(throttle(false).isBlocked("alice")).isTrue();
    }

    /** 本地开发策略：未装 Redis 时放行，否则整个应用无法登录。 */
    @Test
    void failsOpenWhenExplicitlyEnabled() {
        when(redis.opsForValue()).thenThrow(new RedisConnectionFailureException("connection refused"));

        assertThat(throttle(true).isBlocked("alice")).isFalse();
    }

    @Test
    void recordingFailureDoesNotPropagateRedisError() {
        when(redis.opsForValue()).thenThrow(new RedisConnectionFailureException("connection refused"));

        assertThatCode(() -> throttle(false).recordFailure("alice")).doesNotThrowAnyException();
    }

    @Test
    void resetDoesNotPropagateRedisError() {
        when(redis.delete(anyString())).thenThrow(new RedisConnectionFailureException("connection refused"));

        assertThatCode(() -> throttle(false).reset("alice")).doesNotThrowAnyException();
    }
}
