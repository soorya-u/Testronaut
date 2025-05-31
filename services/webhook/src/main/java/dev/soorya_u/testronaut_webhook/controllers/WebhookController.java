package dev.soorya_u.testronaut_webhook.controllers;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.fasterxml.jackson.databind.ObjectMapper;

import dev.soorya_u.testronaut_webhook.interfaces.IEvent;
import dev.soorya_u.testronaut_webhook.models.PullRequestEvent;
import dev.soorya_u.testronaut_webhook.models.PullRequestPayload;
import dev.soorya_u.testronaut_webhook.services.PublisherService;

@RestController
@RequestMapping("/hook")
public class WebhookController {

  private final PublisherService publisherService;
  private final ObjectMapper objectMapper = new ObjectMapper();
  private final Logger log = LoggerFactory.getLogger(WebhookController.class);

  @Autowired
  public WebhookController(PublisherService publisherService) {
    this.publisherService = publisherService;
  }

  @PostMapping
  public ResponseEntity<Void> handleWebhook(
      @RequestBody String eventPayload,
      @RequestHeader("X-GitHub-Event") String githubEvent) {
    try {

      if (githubEvent == null || githubEvent.isBlank()) {
        log.error("no event found");
        return ResponseEntity.badRequest().build();
      }

      log.debug("Event: {}", githubEvent);

      if (!"pull_request".equals(githubEvent) && !"workflow_run".equals(githubEvent)) {
        log.debug("not a required event: {}", githubEvent);
        return ResponseEntity.noContent().build();
      }

      IEvent event;

      try {
        event = parseEvent(githubEvent, eventPayload);
      } catch (IllegalArgumentException err) {
        log.error(err.getMessage());
        return ResponseEntity.noContent().build();
      } catch (Exception err) {
        log.error("unable to parse JSON object: {}", err);
        return ResponseEntity.internalServerError().build();
      }

      if (event instanceof PullRequestEvent prEvent) {

        Long installationId = prEvent.getInstallationId();
        String ownerName = prEvent.getOwnerName();
        String repoName = prEvent.getRepoName();
        int prNumber = prEvent.getNumber();

        if (installationId <= 0) {
          log.error("invalid installation id");
          return ResponseEntity.badRequest().build();
        }

        if (ownerName == null || ownerName.isBlank()) {
          log.error("invalid owner name");
          return ResponseEntity.badRequest().build();
        }

        if (repoName == null || repoName.isBlank()) {
          log.error("invalid repo name");
          return ResponseEntity.badRequest().build();
        }

        if (prNumber <= 0) {
          log.error("invalid pr number");
          return ResponseEntity.badRequest().build();
        }

        PullRequestPayload payload = new PullRequestPayload(
            installationId,
            ownerName,
            repoName,
            prNumber);

        // TODO: Check if pr event is merged or something else

        publisherService.pushEvent(payload);
        log.debug("pushed payload to queue");

      }

      return ResponseEntity.noContent().build();

    } catch (Exception e) {
      log.debug("something went wrong: {}", e);
      return ResponseEntity.internalServerError().build();
    }
  }

  private IEvent parseEvent(String eventType, String payload) throws IllegalArgumentException, Exception {
    return switch (eventType) {
      case "pull_request" -> objectMapper.readValue(payload, PullRequestEvent.class);
      case "workflow_run" -> objectMapper.readValue(payload, PullRequestEvent.class);
      default -> throw new IllegalArgumentException("Unsupported GitHub event type: " + eventType);
    };
  }

}
