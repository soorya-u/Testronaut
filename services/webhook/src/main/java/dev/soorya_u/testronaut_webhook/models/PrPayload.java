package dev.soorya_u.testronaut_webhook.models;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import dev.soorya_u.testronaut_webhook.interfaces.IPayload;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class PrPayload implements IPayload {
  private int installationId;
  private String ownerName;
  private String repoName;
  private int prNumber;
}
