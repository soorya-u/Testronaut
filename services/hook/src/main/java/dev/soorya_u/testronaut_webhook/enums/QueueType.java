package dev.soorya_u.testronaut_webhook.enums;

import lombok.Getter;
import lombok.RequiredArgsConstructor;

@Getter
@RequiredArgsConstructor
public enum QueueType {
  PR_QUEUE("pr_queue"),
  ACTIONS_QUEUE("actions_queue"),
  CRAWLER_QUEUE("crawler_queue");

  private final String value;

}
