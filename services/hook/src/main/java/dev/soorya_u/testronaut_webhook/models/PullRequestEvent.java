package dev.soorya_u.testronaut_webhook.models;

import dev.soorya_u.testronaut_webhook.interfaces.IEvent;
import jakarta.validation.constraints.Min;
import lombok.Data;

@Data
public class PullRequestEvent implements IEvent {
  private String action;
  @Min(value = 1, message = "PR number must be greater than 0")
  private Integer prNumber;
  private Repository repository;
  private Installation installation;

  public Long getInstallationId() {
    return installation != null ? installation.getId() : null;
  }

  public String getOwnerName() {
    return repository != null && repository.getOwner() != null
        ? repository.getOwner().getLogin()
        : null;
  }

  public String getRepoName() {
    return repository != null ? repository.getName() : null;
  }

  public Integer getPrNumber() {
    return prNumber;
  }

}