package com.sprint.mopl.common.logging;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

import ch.qos.logback.classic.Level;
import ch.qos.logback.classic.spi.LoggingEvent;
import ch.qos.logback.core.pattern.color.ANSIConstants;

class LogLevelHighlightConverterTest {

    private final LogLevelHighlightConverter converter = new LogLevelHighlightConverter();

    @ParameterizedTest
    @CsvSource({
        "ERROR, 1;31",
        "WARN, 1;33",
        "INFO, 1;32",
        "DEBUG, 1;34",
        "TRACE, 34",
        "ALL, 39"
    })
    @DisplayName("로그 레벨에 맞는 ANSI 색상 코드를 반환한다")
    void returnsExpectedAnsiColorCode(String levelName, String expectedCode) {
        LoggingEvent event = new LoggingEvent();
        event.setLevel(Level.toLevel(levelName));

        String actual = converter.getForegroundColorCode(event);

        assertThat(actual).isEqualTo(expectedCode);
        assertThat(ANSIConstants.DEFAULT_FG).isEqualTo("39");
    }
}
