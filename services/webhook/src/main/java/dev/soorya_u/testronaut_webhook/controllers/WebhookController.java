package dev.soorya_u.testronaut_webhook.controllers;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import dev.soorya_u.testronaut_webhook.models.WebhookEvent;
import dev.soorya_u.testronaut_webhook.services.PublisherService;

@RestController
@RequestMapping("/hook")
public class WebhookController {

  private final PublisherService svc;

  @Autowired
  public WebhookController(PublisherService svc) {
    this.svc = svc;
  }

  @PostMapping
  public ResponseEntity<String> handleWebhook(@RequestBody WebhookEvent event) {
    try {
      return ResponseEntity.status(HttpStatus.NO_CONTENT).body("Accepted");
    } catch (Exception e) {
      return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body("Something went wrong!");
    }
  }

}
