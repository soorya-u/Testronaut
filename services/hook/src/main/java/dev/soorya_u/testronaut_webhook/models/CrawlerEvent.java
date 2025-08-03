package dev.soorya_u.testronaut_webhook.models;

import dev.soorya_u.testronaut_webhook.interfaces.IEvent;
import lombok.Data;

@Data
public class CrawlerEvent implements IEvent {

  private Repository repository;
  private Installation installation;

  public Long getInstallationId() {
    return installation != null ? installation.getId() : null;
  }

  public String getHostname() {
    return repository != null ? repository.getHostname() : null;
  }

  public String getOwnerName() {
    return repository != null && repository.getOwner() != null
        ? repository.getOwner().getLogin()
        : null;
  }

  public String getRepoName() {
    return repository != null ? repository.getName() : null;
  }

}