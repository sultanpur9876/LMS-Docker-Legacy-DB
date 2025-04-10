
# 🚀 Rubico-Learn-Rebuild

A Dockerized Django project scaffold built for scalable development and smooth production deployment. This project uses Docker, Docker Compose, and supports separate configurations for development and production environments.

## Prerequisites

Before you begin, ensure you have met the following requirements:
- Docker installed on your local machine 

## Docker Setup

1. Clone the repository to your local machine:

   ```bash
   git clone https://git.rubico.tech/RubicoTech/saahiljoshua-rubicolearnrebuild-python.git
   cd your-repo ```

2. 🔧 Start the development server
    ```bash
        make build
    ```
    Or, if the containers are already built

    ```bash
        make up
    ```
## 📦 Makefile Commands
    | Command          | Description                     |
    |------------------|---------------------------------|
    | `make build`     | Build and run containers        |
    | `make up`        | Run containers without rebuilding |
    | `make down`      | Stop and remove containers      |
    | `make show-logs` | View container logs             |

## Configuration

You can customize the project's settings in the `settings.py` file as usual.

## Deployment

For deploying your Django project using Docker in a production environment, consider using orchestration tools like Docker Compose or Kubernetes. Create a production-ready Dockerfile and Docker Compose configuration for your project.
