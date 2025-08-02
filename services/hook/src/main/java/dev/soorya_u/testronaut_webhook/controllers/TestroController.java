package dev.soorya_u.testronaut_webhook.controllers;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import dev.soorya_u.testronaut_webhook.enums.TestronautEvent;
import dev.soorya_u.testronaut_webhook.models.CrawlerEvent;
import dev.soorya_u.testronaut_webhook.models.CrawlerPayload;
import dev.soorya_u.testronaut_webhook.services.PublisherService;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;

@RestController
@Validated
@RequestMapping("/testro/hook")
public class TestroController {

  private final PublisherService publisherService;
  private final Logger log = LoggerFactory.getLogger(TestroController.class);

  @Autowired
  public TestroController(PublisherService publisherService) {
    this.publisherService = publisherService;
  }

  @PostMapping
  public ResponseEntity<Void> handleWebhook(
      @RequestBody CrawlerEvent crawlerEvent,
      @RequestHeader("X-Testronaut-Event") @NotNull(message = "no event found") TestronautEvent testronautEvent,
      @RequestHeader("X-Testronaut-Secret") @NotBlank(message = "no authentication") String testronautSecret) {

    try {

      Long installationId = crawlerEvent.getInstallationId();
      String ownerName = crawlerEvent.getOwnerName();
      String repoName = crawlerEvent.getRepoName();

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

      CrawlerPayload payload = new CrawlerPayload(
          installationId,
          ownerName,
          repoName);

      publisherService.pushRepositoryRegistration(payload);
      log.debug("pushed payload to queue");

      return ResponseEntity.noContent().build();

    } catch (Exception e) {
      log.debug("something went wrong: {}", e);
      return ResponseEntity.internalServerError().build();
    }
  }

}