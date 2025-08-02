package dev.soorya_u.testronaut_webhook.models;

import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

@Data
public class Installation {
  @NotNull(message = "Installation ID is required")
  @Min(value = 1, message = "Installation ID must be greater than 0")
  private Long id;
}
