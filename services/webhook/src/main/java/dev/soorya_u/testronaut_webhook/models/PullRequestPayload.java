package dev.soorya_u.testronaut_webhook.models;

import dev.soorya_u.testronaut_webhook.interfaces.IPayload;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

@NoArgsConstructor
@Data
@AllArgsConstructor
public class PullRequestPayload implements IPayload {
  private Long installationId;
  private String ownerName;
  private String repositoryName;
  private int prNumber;
}
