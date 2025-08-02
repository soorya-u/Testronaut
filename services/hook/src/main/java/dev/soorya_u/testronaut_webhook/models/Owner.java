package dev.soorya_u.testronaut_webhook.models;

import jakarta.validation.constraints.NotBlank;
import lombok.Data;

@Data
public class Owner {
   @NotBlank(message = "Owner name is required")
  private String login;
}
