package dev.soorya_u.testronaut_webhook.models;

import lombok.Data;

@Data
public class Repository {
  private String name;
  private Owner owner;
}
