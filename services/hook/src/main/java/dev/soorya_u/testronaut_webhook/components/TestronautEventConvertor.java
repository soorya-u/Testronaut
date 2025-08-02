package dev.soorya_u.testronaut_webhook.components;

import org.springframework.core.convert.converter.Converter;
import org.springframework.stereotype.Component;

import dev.soorya_u.testronaut_webhook.enums.TestronautEvent;

@Component
public class TestronautEventConvertor implements Converter<String, TestronautEvent> {
  @Override
  public TestronautEvent convert(String source) {
    return TestronautEvent.fromValue(source);
  }
}
