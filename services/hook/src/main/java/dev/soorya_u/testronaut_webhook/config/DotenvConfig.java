package dev.soorya_u.testronaut_webhook.config;

import java.util.HashMap;
import java.util.Map;

import org.springframework.context.ApplicationContextInitializer;
import org.springframework.context.ConfigurableApplicationContext;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.annotation.Order;
import org.springframework.core.env.ConfigurableEnvironment;
import org.springframework.core.env.MapPropertySource;
import org.springframework.core.env.MutablePropertySources;

import io.github.cdimascio.dotenv.Dotenv;
import lombok.extern.slf4j.Slf4j;

@Configuration
@Order(Integer.MIN_VALUE)
@Slf4j
public class DotenvConfig implements ApplicationContextInitializer<ConfigurableApplicationContext> {
  @Override
  public void initialize(ConfigurableApplicationContext ctx) {
    Dotenv dotenv = Dotenv.configure().ignoreIfMissing().load();

    ConfigurableEnvironment env = ctx.getEnvironment();
    MutablePropertySources src = env.getPropertySources();

    Map<String, Object> envMap = new HashMap<>();
    dotenv.entries().forEach(entry -> {
      envMap.put(entry.getKey(), entry.getValue());
      System.setProperty(entry.getKey(), entry.getValue());
    });

    src.addFirst(new MapPropertySource("dotenv", envMap));
  }
}
