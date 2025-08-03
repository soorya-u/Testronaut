package dev.soorya_u.testronaut_webhook.models;

import java.net.URL;

import com.fasterxml.jackson.annotation.JsonAlias;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

@Data
public class Repository {
  @NotBlank(message = "Repository name is required")
  private String name;
  private Owner owner;
  @NotNull(message = "Repository url is required")
  @JsonAlias(value = "html_url")
  private URL htmlUrl;

  public String getHostname() {
    return htmlUrl.getHost();
  }
}
