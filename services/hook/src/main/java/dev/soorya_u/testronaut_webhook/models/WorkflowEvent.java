package dev.soorya_u.testronaut_webhook.models;

import dev.soorya_u.testronaut_webhook.interfaces.IEvent;
import lombok.Data;

@Data
public class WorkflowEvent implements IEvent {
  private String action;
  private Workflow workflow;
  private WorkflowRun workflowRun;
  private Repository repository;
  private Sender sender;
  private Installation installation;

  @Data
  public static class Workflow {
    private String name;
    private String path;
    private Long id;
  }

  @Data
  public static class WorkflowRun {
    private Long id;
    private String name;
    private String headBranch;
    private String headSha;
    private String status;
    private String conclusion;
    private String htmlUrl;
  }
}
