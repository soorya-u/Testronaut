package dev.soorya_u.testronaut_webhook.resolvers;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

import jakarta.validation.ConstraintViolationException;

@RestControllerAdvice
public class GlobalExceptionHandler {

  @ExceptionHandler(ConstraintViolationException.class)
  public ResponseEntity<String> handleConstraintViolation(ConstraintViolationException ex) {
    if (ex.getMessage().contains("no authentication") || ex.getMessage().contains("no event found")) {
      return ResponseEntity.status(HttpStatus.UNAUTHORIZED).body("Missing or invalid headers");
    }

    return ResponseEntity.badRequest().body("Validation failed: " + ex.getMessage());
  }

  @ExceptionHandler(IllegalArgumentException.class)
  public ResponseEntity<String> handleIllegalArgumentException(IllegalArgumentException ex) {
    return ResponseEntity.badRequest().body("Validation failed: " + ex.getMessage());

  }

}
