FROM maven:3.9-eclipse-temurin-21 AS build
WORKDIR /workspace
COPY mvc/pom.xml mvc/pom.xml
RUN mvn -B -f mvc/pom.xml dependency:go-offline
COPY mvc/src mvc/src
COPY practice/question_bank practice/question_bank
RUN mvn -B -f mvc/pom.xml -DskipTests package

FROM eclipse-temurin:21-jre-jammy
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY --from=build /workspace/mvc/target/knowledge-academy-mvc-0.1.0-SNAPSHOT.jar /app/academy.jar
USER 10001:10001
EXPOSE 8080
HEALTHCHECK --interval=15s --timeout=5s --start-period=60s --retries=5 CMD ["curl","--fail","--silent","--output","/dev/null","http://127.0.0.1:8080/labs"]
ENTRYPOINT ["java","-jar","/app/academy.jar"]
