package com.sprint.mopl.common.logging;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.slf4j.MDC;
import org.springframework.mock.web.MockHttpServletRequest;
import org.springframework.mock.web.MockHttpServletResponse;

class MdcLoggingInterceptorTest {

    private final MdcLoggingInterceptor interceptor = new MdcLoggingInterceptor();

    @AfterEach
    void tearDown() {
        MDC.clear();
    }

    @Test
    @DisplayName("preHandle은 요청 IP, 메서드, URI를 MDC에 저장하고 true를 반환한다")
    void preHandleSetsMdcValues() {
        MockHttpServletRequest request = new MockHttpServletRequest("GET", "/api/playlists");
        request.setRemoteAddr("127.0.0.1");
        MockHttpServletResponse response = new MockHttpServletResponse();

        boolean result = interceptor.preHandle(request, response, new Object());

        assertThat(result).isTrue();
        assertThat(MDC.get(MdcLoggingInterceptor.REQUEST_IP)).isEqualTo("127.0.0.1");
        assertThat(MDC.get(MdcLoggingInterceptor.REQUEST_METHOD)).isEqualTo("GET");
        assertThat(MDC.get(MdcLoggingInterceptor.REQUEST_URL)).isEqualTo("/api/playlists");
    }

    @Test
    @DisplayName("afterCompletion은 MDC 컨텍스트를 초기화한다")
    void afterCompletionClearsMdc() {
        MockHttpServletRequest request = new MockHttpServletRequest("POST", "/api/reviews");
        MockHttpServletResponse response = new MockHttpServletResponse();
        interceptor.preHandle(request, response, new Object());

        interceptor.afterCompletion(request, response, new Object(), null);

        assertThat(MDC.getCopyOfContextMap()).isNullOrEmpty();
    }
}
