package dev.soorya_u.testronaut_webhook.controllers;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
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

  @Autowired
  public WebhookController(PublisherService publisherService) {
    this.publisherService = publisherService;
  }

  @PostMapping
  @ResponseStatus(HttpStatus.NO_CONTENT)
  public ResponseEntity<String> handleWebhook(
      @RequestBody String eventPayload,
      @RequestHeader("X-GitHub-Event") String githubEvent) {
    try {

      if (githubEvent == null || githubEvent.isBlank())
        return ResponseEntity.status(HttpStatus.BAD_REQUEST).body("no event found");

      if (!"pull_request".equals(githubEvent) || !"workflow_run".equals(githubEvent))
        return ResponseEntity.status(HttpStatus.NO_CONTENT).body("");

      IEvent event = null;

      try {
        event = parseEvent(githubEvent, eventPayload);
      } catch(IllegalArgumentException err) {
        // log invalid event 
      } catch(Exception err) {
        // log parsing error
      }

      if (event instanceof PullRequestEvent) {

        PullRequestEvent prEvent = (PullRequestEvent) event;

        Long installationId = prEvent.getInstallationId();
        String ownerName = prEvent.getOwnerName();
        String repoName = prEvent.getRepoName();
        int prNumber = prEvent.getNumber();

        if (installationId <= 0)
          return ResponseEntity.status(HttpStatus.BAD_REQUEST).body("invalid installation id");

        if (ownerName == null || ownerName.isBlank())
          return ResponseEntity.status(HttpStatus.BAD_REQUEST).body("invalid owner name");

        if (repoName == null || repoName.isBlank())
          return ResponseEntity.status(HttpStatus.BAD_REQUEST).body("invalid repo name");

        if (prNumber <= 0)
          return ResponseEntity.status(HttpStatus.BAD_REQUEST).body("invalid pr number");

        PullRequestPayload payload = new PullRequestPayload(
            installationId,
            ownerName,
            repoName,
            prNumber);

        // TODO: Check if pr event is merged or something else

        publisherService.pushEvent(payload);

      }

      return ResponseEntity.status(HttpStatus.NO_CONTENT).body("");

    } catch (Exception e) {
      return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body("Something went wrong!");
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
