package dev.soorya_u.testronaut_webhook.services;

import org.springframework.amqp.AmqpException;
import org.springframework.amqp.rabbit.core.RabbitTemplate;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;

import dev.soorya_u.testronaut_webhook.enums.QueueType;
import dev.soorya_u.testronaut_webhook.interfaces.IPayload;
import dev.soorya_u.testronaut_webhook.models.CrawlerPayload;
import dev.soorya_u.testronaut_webhook.models.PullRequestPayload;

@Service
public class PublisherService {
  private final RabbitTemplate rabbitTemplate;
  private final String prQueueName;
  private final String actionsQueueName;
  private final String crawlerQueueName;
  private final ObjectMapper objectMapper;

  @Autowired
  public PublisherService(RabbitTemplate rabbitTemplate,
      @Value("${testronaut.rabbitmq.pr_queue.name}") String prQueueName,
      @Value("${testronaut.rabbitmq.actions_queue.name}") String actionsQueueName,
      @Value("${testronaut.rabbitmq.crawler_queue.name}") String crawlerQueueName) {
    this.rabbitTemplate = rabbitTemplate;
    this.prQueueName = prQueueName;
    this.actionsQueueName = actionsQueueName;
    this.crawlerQueueName = crawlerQueueName;
    this.objectMapper = new ObjectMapper();
  }

  private void enqueue(IPayload payload, QueueType queueType) throws JsonProcessingException, AmqpException {

    String payloadJson = objectMapper.writeValueAsString(payload);

    switch (queueType) {
      case QueueType.ACTIONS_QUEUE -> rabbitTemplate.convertAndSend(actionsQueueName, payloadJson);
      case QueueType.PR_QUEUE -> rabbitTemplate.convertAndSend(prQueueName, payloadJson);
      case QueueType.CRAWLER_QUEUE -> rabbitTemplate.convertAndSend(crawlerQueueName, payloadJson);
    }

  }

  public void pushEvent(PullRequestPayload payload) {
    try {
      enqueue(payload, QueueType.PR_QUEUE);
    } catch (AmqpException | JsonProcessingException err) {
      // LogError and throw Custom Error
    }
  }

  public void pushRepositoryRegistration(CrawlerPayload payload) {
    try {
      enqueue(payload, QueueType.CRAWLER_QUEUE);
    } catch (AmqpException | JsonProcessingException e) {
    }
  }

}
