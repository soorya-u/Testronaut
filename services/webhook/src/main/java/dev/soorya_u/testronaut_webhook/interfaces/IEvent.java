package dev.soorya_u.testronaut_webhook.interfaces;

import dev.soorya_u.testronaut_webhook.models.Installation;
import dev.soorya_u.testronaut_webhook.models.Repository;

public interface IEvent {
  Repository getRepository();

  Installation getInstallation();
}