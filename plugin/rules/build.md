---
paths:
  - "**/Dockerfile"
  - "**/*.dockerfile"
  - ".github/workflows/**"
  - "**/*.csproj"
  - "**/*.sln"
  - "**/*.props"
---

# CI and build files

- Pin exact versions of base images, actions and packages; never use `latest` or floating tags.
