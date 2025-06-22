package dev.soorya_u.testronaut_webhook.config;

import org.springframework.amqp.core.Queue;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class RabbitMQConfig {

  @Value("${testronaut.rabbitmq.pr_queue.name}")
  private String prQueue;

  @Value("${testronaut.rabbitmq.actions_queue.name}")
  private String actionsQueue;

  @Bean
  public Queue prQueue() {
    return new Queue(prQueue);
  }

  @Bean
  public Queue actionsQueue() {
    return new Queue(actionsQueue);
  }
}
