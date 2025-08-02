package dev.soorya_u.testronaut_webhook.models;

import jakarta.validation.constraints.NotBlank;
import lombok.Data;

@Data
public class Repository {
  @NotBlank(message = "Repository name is required")
  private String name;
  private Owner owner;
}
