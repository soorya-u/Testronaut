package dev.soorya_u.testronaut_webhook.enums;

import lombok.Getter;

@Getter
public enum TestronautEvent {
  REGISTRATION("repository_registration");

  private final String value;

  TestronautEvent(String value) {
    this.value = value;
  }

  public static TestronautEvent fromValue(String value) {
    for (TestronautEvent event : values()) {
      if (event.getValue().equals(value)) {
        return event;
      }
    }
    throw new IllegalArgumentException("unknown Event Type: " + value);
  }
}
